```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

const G0 = 9.81;
const EARTH_RADIUS = 6_371_000;
const M0 = 550_000;
const DRY_MASS = 220_000;
const BURN_TIME = 200;
const MAX_SUBSTEP = 0.02;
const PAD_TOP = 2;

interface TrailPoint {
  x: number;
  y: number;
  z: number;
}

interface SmokeParticle {
  sprite: THREE.Sprite;
  mat: THREE.SpriteMaterial;
  vel: THREE.Vector3;
  life: number;
  maxLife: number;
  size: number;
  growth: number;
  baseOpacity: number;
  active: boolean;
}

let simTime = 0;
let alt = 0;
let vel = 0;
let vx = 0;
let rocketX = 0;
let pitch = 0;
let acc = 0;
let viewerSpeed: number | null = null;
let elapsed = 0;
let ready = false;
let camBlend = 0;
let smokeAccumulator = 0;

const trail: TrailPoint[] = [];

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function massAt(t: number): number {
  if (t >= BURN_TIME) return DRY_MASS;
  return M0 + (DRY_MASS - M0) * (t / BURN_TIME);
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t >= 150) return 0.5;
  const x = (t - 10) / 140;
  return 0.5 * x * x * (3 - 2 * x);
}

function thrustAt(t: number, m: number): number {
  if (t >= BURN_TIME) return 0;
  const nominal = 1.3 * M0 * G0;
  const limit = 3 * m * G0;
  return Math.min(nominal, limit);
}

function accelerations(t: number, h: number, m: number, p: number): { ax: number; ay: number } {
  const g = G0 * Math.pow(EARTH_RADIUS / (EARTH_RADIUS + h), 2);
  const T = thrustAt(t, m);
  return {
    ax: (T * Math.sin(p)) / m,
    ay: (T * Math.cos(p)) / m - g,
  };
}

function getSpeed(): number {
  if (viewerSpeed !== null) return viewerSpeed;
  return simTime < 10 ? 1 : 10;
}

function makeCanvas(w: number, h: number): { canvas: HTMLCanvasElement; ctx: CanvasRenderingContext2D } {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D context unavailable');
  return { canvas, ctx };
}

function createConcreteTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(512, 512);
  ctx.fillStyle = '#9a9a96';
  ctx.fillRect(0, 0, 512, 512);

  for (let i = 0; i < 18000; i++) {
    const v = Math.floor(120 + Math.random() * 80);
    const a = 0.06 + Math.random() * 0.12;
    const s = 0.5 + Math.random() * 2;
    ctx.fillStyle = `rgba(${v},${v},${Math.max(0, v - 4)},${a})`;
    ctx.fillRect(Math.random() * 512, Math.random() * 512, s, s);
  }

  ctx.strokeStyle = 'rgba(50,50,48,0.25)';
  ctx.lineWidth = 1;
  for (let i = 0; i < 18; i++) {
    ctx.beginPath();
    let x = Math.random() * 512;
    let y = Math.random() * 512;
    ctx.moveTo(x, y);
    for (let j = 0; j < 5; j++) {
      x += (Math.random() - 0.5) * 42;
      y += (Math.random() - 0.5) * 42;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(4, 4);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function createGroundTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(1024, 1024);
  ctx.fillStyle = '#4b5d2c';
  ctx.fillRect(0, 0, 1024, 1024);

  for (let i = 0; i < 30000; i++) {
    const r = Math.floor(50 + Math.random() * 45);
    const g = Math.floor(65 + Math.random() * 55);
    const b = Math.floor(28 + Math.random() * 30);
    const a = 0.08 + Math.random() * 0.18;
    const s = 1 + Math.random() * 3;
    ctx.fillStyle = `rgba(${r},${g},${b},${a})`;
    ctx.fillRect(Math.random() * 1024, Math.random() * 1024, s, s);
  }

  for (let i = 0; i < 320; i++) {
    const x = Math.random() * 1024;
    const y = Math.random() * 1024;
    const rx = 8 + Math.random() * 34;
    const ry = 5 + Math.random() * 22;
    ctx.fillStyle = `rgba(${30 + Math.random() * 30},${45 + Math.random() * 35},${18 + Math.random() * 20},0.22)`;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.strokeStyle = '#5b5b55';
  ctx.lineWidth = 10;
  ctx.beginPath();
  ctx.moveTo(0, 512);
  ctx.lineTo(1024, 512);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(512, 0);
  ctx.lineTo(512, 1024);
  ctx.stroke();

  ctx.strokeStyle = 'rgba(235,235,225,0.22)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(0, 512);
  ctx.lineTo(1024, 512);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(512, 0);
  ctx.lineTo(512, 1024);
  ctx.stroke();

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function createRocketTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(1024, 512);
  ctx.fillStyle = '#f7f7f7';
  ctx.fillRect(0, 0, 1024, 512);

  ctx.strokeStyle = 'rgba(0,0,0,0.07)';
  ctx.lineWidth = 2;
  for (let x = 0; x < 1024; x += 128) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 512);
    ctx.stroke();
  }

  const fx = 80;
  const fy = 120;
  const fw = 210;
  const fh = 115;
  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#b22234' : '#ffffff';
    ctx.fillRect(fx, fy + (i * fh) / 13, fw, fh / 13 + 1);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(fx, fy, fw * 0.42, (fh * 7) / 13);
  ctx.fillStyle = '#ffffff';
  for (let i = 0; i < 9; i++) {
    for (let j = 0; j < 5; j++) {
      ctx.beginPath();
      ctx.arc(fx + 8 + i * 8.5, fy + 7 + j * 9, 1.4, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  ctx.fillStyle = '#111111';
  ctx.font = 'bold 92px Arial, sans-serif';
  ctx.fillText('FALCON 9', 340, 210);
  ctx.font = 'bold 42px Arial, sans-serif';
  ctx.fillText('USA', 350, 270);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function createSoftCircleTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(128, 128);
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.22, 'rgba(255,255,255,0.88)');
  g.addColorStop(0.55, 'rgba(255,255,255,0.28)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function beamBetween(
  group: THREE.Group,
  a: THREE.Vector3,
  b: THREE.Vector3,
  thickness: number,
  mat: THREE.Material,
): void {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  if (len < 0.001) return;
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(thickness, thickness, len, 5), mat);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  group.add(mesh);
}

function createLattice(height: number, width: number, levels: number, mat: THREE.Material): THREE.Group {
  const group = new THREE.Group();
  const half = width / 2;

  const addBox = (w: number, h: number, d: number, x: number, y: number, z: number): void => {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  };

  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) {
      addBox(0.7, height, 0.7, sx * half, height / 2, sz * half);
    }
  }

  for (let i = 0; i <= levels; i++) {
    const y = (i / levels) * height;
    addBox(width, 0.35, 0.35, 0, y, -half);
    addBox(width, 0.35, 0.35, 0, y, half);
    addBox(0.35, 0.35, width, -half, y, 0);
    addBox(0.35, 0.35, width, half, y, 0);
  }

  for (let i = 0; i < levels; i++) {
    const y0 = (i / levels) * height;
    const y1 = ((i + 1) / levels) * height;

    beamBetween(group, new THREE.Vector3(-half, y0, -half), new THREE.Vector3(half, y1, -half), 0.18, mat);
    beamBetween(group, new THREE.Vector3(half, y0, -half), new THREE.Vector3(-half, y1, -half), 0.18, mat);
    beamBetween(group, new THREE.Vector3(-half, y0, half), new THREE.Vector3(half, y1, half), 0.18, mat);
    beamBetween(group, new THREE.Vector3(half, y0, half), new THREE.Vector3(-half, y1, half), 0.18, mat);
    beamBetween(group, new THREE.Vector3(-half, y0, -half), new THREE.Vector3(-half, y1, half), 0.18, mat);
    beamBetween(group, new THREE.Vector3(-half, y0, half), new THREE.Vector3(-half, y1, -half), 0.18, mat);
    beamBetween(group, new THREE.Vector3(half, y0, -half), new THREE.Vector3(half, y1, half), 0.18, mat);
    beamBetween(group, new THREE.Vector3(half, y0, half), new THREE.Vector3(half, y1, -half), 0.18, mat);
  }

  return group;
}

function enableShadows(obj: THREE.Object3D): void {
  obj.traverse((o) => {
    if (o instanceof THREE.Mesh) {
      o.castShadow = true;
      o.receiveShadow = true;
    }
  });
}

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.5, 3_000_000);
const initialCam = new THREE.Vector3(55, 6, 85);
camera.position.copy(initialCam);

const sunDir = new THREE.Vector3(0.45, 0.55, -0.7).normalize();
const sun = new THREE.DirectionalLight(0xfff2dd, 2.8);
sun.position.copy(sunDir).multiplyScalar(600);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -260;
sun.shadow.camera.right = 260;
sun.shadow.camera.top = 260;
sun.shadow.camera.bottom = -260;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 1500;
sun.shadow.bias = -0.0005;
sun.shadow.normalBias = 0.02;
scene.add(sun);
sun.target.position.set(0, 0, 0);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a3a, 0.9);
scene.add(hemi);

const fog = new THREE.Fog(0xbcd6e8, 1500, 25000);
scene.fog = fog;
const HAZE_COLOR = new THREE.Color(0xbcd6e8);
const SPACE_COLOR = new THREE.Color(0x01030a);

const skyMat = new THREE.ShaderMaterial({
  uniforms: {
    uAltitude: { value: 0 },
    uSunDir: { value: sunDir.clone() },
  },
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
    varying vec3 vDir;

    void main() {
      float h = clamp(vDir.y, -1.0, 1.0);
      vec3 zenith = vec3(0.06, 0.25, 0.72);
      vec3 horizon = vec3(0.66, 0.79, 0.90);
      float grad = pow(clamp(h, 0.0, 1.0), 0.45);
      vec3 col = mix(horizon, zenith, grad);

      float sd = max(dot(normalize(vDir), normalize(uSunDir)), 0.0);
      col += vec3(1.0, 0.82, 0.55) * pow(sd, 1200.0) * 8.0;
      col += vec3(1.0, 0.75, 0.45) * pow(sd, 12.0) * 0.18;
      col = mix(col, vec3(0.78, 0.86, 0.94), exp(-abs(h) * 8.0) * 0.35);

      float fade = smoothstep(12000.0, 100000.0, uAltitude);
      col = mix(col, vec3(0.0), fade);
      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  fog: false,
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(1_000_000, 32, 16), skyMat);
sky.frustumCulled = false;
sky.renderOrder = -1000;
scene.add(sky);

const starCount = 4000;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const u = Math.random() * 2 - 1;
  const theta = Math.random() * Math.PI * 2;
  const s = Math.sqrt(1 - u * u);
  const r = 900_000;
  starPositions[i * 3] = r * s * Math.cos(theta);
  starPositions[i * 3 + 1] = r * u;
  starPositions[i * 3 + 2] = r * s * Math.sin(theta);
}
const starsGeo = new THREE.BufferGeometry();
starsGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starsMat = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 2.0,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  depthTest: true,
  fog: false,
  blending: THREE.AdditiveBlending,
});
const stars = new THREE.Points(starsGeo, starsMat);
stars.frustumCulled = false;
stars.renderOrder = -900;
stars.visible = false;
scene.add(stars);

const earthGeo = new THREE.SphereGeometry(EARTH_RADIUS, 256, 128);
const earthPos = earthGeo.getAttribute('position') as THREE.BufferAttribute;
const earthColors = new Float32Array(earthPos.count * 3);
const earthColor = new THREE.Color();
for (let i = 0; i < earthPos.count; i++) {
  const x = earthPos.getX(i);
  const z = earthPos.getZ(i);
  const n = Math.sin(x * 0.0011) * Math.cos(z * 0.0013) + Math.sin((x + z) * 0.0007) * 0.5;

  if (z < -2600) {
    const deep = Math.min(1, Math.max(0, (-z - 2600) / 30000));
    earthColor.setRGB(0.015 + n * 0.006, 0.08 + deep * 0.03 + n * 0.01, 0.20 + deep * 0.08 + n * 0.015);
  } else if (z < -2200) {
    earthColor.setRGB(0.55 + n * 0.03, 0.48 + n * 0.02, 0.32 + n * 0.02);
  } else {
    const g = 0.18 + n * 0.045;
    earthColor.setRGB(0.10 + n * 0.025, g, 0.055 + n * 0.018);
  }
  earthColors[i * 3] = earthColor.r;
  earthColors[i * 3 + 1] = earthColor.g;
  earthColors[i * 3 + 2] = earthColor.b;
}
earthGeo.setAttribute('color', new THREE.BufferAttribute(earthColors, 3));
const earthMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });
const earth = new THREE.Mesh(earthGeo, earthMat);
earth.position.y = -EARTH_RADIUS;
earth.receiveShadow = false;
scene.add(earth);

const groundTex = createGroundTexture();
const groundMat = new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1.0, metalness: 0.0 });
const ground = new THREE.Mesh(new THREE.PlaneGeometry(60000, 32500), groundMat);
ground.rotation.x = -Math.PI / 2;
ground.position.set(0, 0.05, 13750);
ground.receiveShadow = true;
scene.add(ground);

const beachMat = new THREE.MeshStandardMaterial({ color: 0xc9b98a, roughness: 1.0 });
const beach = new THREE.Mesh(new THREE.PlaneGeometry(60000, 220), beachMat);
beach.rotation.x = -Math.PI / 2;
beach.position.set(0, 0.08, -2450);
beach.receiveShadow = true;
scene.add(beach);

const roadMat = new THREE.MeshStandardMaterial({ color: 0x3b3b3b, roughness: 0.95 });
function addRoad(w: number, d: number, x: number, z: number): void {
  const road = new THREE.Mesh(new THREE.PlaneGeometry(w, d), roadMat);
  road.rotation.x = -Math.PI / 2;
  road.position.set(x, 0.12, z);
  road.receiveShadow = true;
  scene.add(road);
}
addRoad(24000, 18, 0, 600);
addRoad(18, 24000, 600, 0);
addRoad(12000, 14, -1500, 1800);

const buildingMats = [
  new THREE.MeshStandardMaterial({ color: 0xd8d8d2, roughness: 0.9 }),
  new THREE.MeshStandardMaterial({ color: 0xb8b8b0, roughness: 0.95 }),
  new THREE.MeshStandardMaterial({ color: 0x8f9494, roughness: 0.9 }),
  new THREE.MeshStandardMaterial({ color: 0xcfc8b8, roughness: 0.95 }),
];
for (let i = 0; i < 26; i++) {
  const w = 20 + Math.random() * 60;
  const d = 20 + Math.random() * 60;
  const h = 6 + Math.random() * 18;
  const x = (Math.random() - 0.5) * 5000;
  const z = 500 + Math.random() * 5000;
  if (Math.abs(x) < 150 && Math.abs(z) < 150) continue;
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), buildingMats[i % buildingMats.length]);
  b.position.set(x, h / 2, z);
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
}

const concreteTex = createConcreteTexture();
const concreteMat = new THREE.MeshStandardMaterial({
  map: concreteTex,
  color: 0xcccccc,
  roughness: 0.9,
  metalness: 0.0,
});
const darkMat = new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.9, metalness: 0.2 });
const metalMat = new THREE.MeshStandardMaterial({ color: 0x8a8f96, roughness: 0.55, metalness: 0.65 });

const padGroup = new THREE.Group();
scene.add(padGroup);
const padLeft = new THREE.Mesh(new THREE.BoxGeometry(64, 2, 140), concreteMat);
padLeft.position.set(-38, 1, 0);
padGroup.add(padLeft);
const padRight = new THREE.Mesh(new THREE.BoxGeometry(64, 2, 140), concreteMat);
padRight.position.set(38, 1, 0);
padGroup.add(padRight);
const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(12, 0.2, 140), darkMat);
trenchFloor.position.set(0, 0.1, 0);
padGroup.add(trenchFloor);
const trenchWallL = new THREE.Mesh(new THREE.BoxGeometry(0.5, 2, 140), darkMat);
trenchWallL.position.set(-6.25, 1, 0);
padGroup.add(trenchWallL);
const trenchWallR = new THREE.Mesh(new THREE.BoxGeometry(0.5, 2, 140), darkMat);
trenchWallR.position.set(6.25, 1, 0);
padGroup.add(trenchWallR);
enableShadows(padGroup);

const tower = createLattice(110, 12, 11, metalMat);
tower.position.set(-25, 0, 0);
scene.add(tower);
for (const y of [20, 40, 60]) {
  const arm = new THREE.Mesh(new THREE.BoxGeometry(18, 1.2, 1.2), metalMat);
  arm.position.set(-10, y, 0);
  arm.castShadow = true;
  arm.receiveShadow = true;
  scene.add(arm);
  const umbilical = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), darkMat);
  umbilical.position.set(-1, y, 0);
  umbilical.castShadow = true;
  scene.add(umbilical);
}

const mastPositions = [
  new THREE.Vector3(180, 0, 120),
  new THREE.Vector3(-180, 0, 120),
  new THREE.Vector3(0, 0, 220),
];
for (const pos of mastPositions) {
  const mast = createLattice(160, 8, 16, metalMat);
  mast.position.copy(pos);
  scene.add(mast);
  const spike = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 10, 6), metalMat);
  spike.position.set(pos.x, 165, pos.z);
  spike.castShadow = true;
  scene.add(spike);
  const beacon = new THREE.Mesh(
    new THREE.SphereGeometry(0.8, 8, 8),
    new THREE.MeshBasicMaterial({ color: 0xff2a2a }),
  );
  beacon.position.set(pos.x, 171, pos.z);
  scene.add(beacon);
}

const softTexture = createSoftCircleTexture();

const rocket = new THREE.Group();
scene.add(rocket);

const rocketTex = createRocketTexture();
const bodyMat = new THREE.MeshStandardMaterial({
  map: rocketTex,
  color: 0xffffff,
  roughness: 0.55,
  metalness: 0.05,
});
const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf2f2f2, roughness: 0.5, metalness: 0.05 });
const nozzleMat = new THREE.MeshStandardMaterial({ color: 0x3a3a3a, roughness: 0.4, metalness: 0.8 });

const engineSection = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 5, 32), darkMat);
engineSection.position.y = 2.5;
rocket.add(engineSection);

const nozzleGeo = new THREE.CylinderGeometry(0.18, 0.38, 2.2, 12, 1, true);
for (let i = 0; i < 9; i++) {
  const angle = (i / 8) * Math.PI * 2;
  const radius = i === 0 ? 0 : 1.1;
  const nozzle = new THREE.Mesh(nozzleGeo, nozzleMat);
  nozzle.position.set(Math.cos(angle) * radius, 1.1, Math.sin(angle) * radius);
  rocket.add(nozzle);
}

const body = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 50, 32, 1, false), bodyMat);
body.position.y = 30;
rocket.add(body);

const interstage = new THREE.Mesh(new THREE.CylinderGeometry(1.87, 1.87, 4, 32), darkMat);
interstage.position.y = 57;
rocket.add(interstage);

const upper = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 5, 32), whiteMat);
upper.position.y = 61.5;
rocket.add(upper);

const fairing = new THREE.Mesh(new THREE.ConeGeometry(1.85, 6, 32), whiteMat);
fairing.position.y = 67;
rocket.add(fairing);

const raceway = new THREE.Mesh(new THREE.BoxGeometry(0.25, 45, 0.25), darkMat);
raceway.position.set(1.95, 30, 0);
rocket.add(raceway);

for (let i = 0; i < 4; i++) {
  const angle = (i / 4) * Math.PI * 2;
  const fin = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 0.9), darkMat);
  fin.position.set(Math.cos(angle) * 2.0, 58, Math.sin(angle) * 2.0);
  fin.rotation.y = -angle;
  rocket.add(fin);
}

enableShadows(rocket);

const plumeGroup = new THREE.Group();
rocket.add(plumeGroup);

const coreMat = new THREE.MeshBasicMaterial({
  color: 0xfff6d0,
  transparent: true,
  opacity: 0.95,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
  fog: false,
});
const midMat = new THREE.MeshBasicMaterial({
  color: 0xffc24d,
  transparent: true,
  opacity: 0.75,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
  fog: false,
});
const outerMat = new THREE.MeshBasicMaterial({
  color: 0xff7a1a,
  transparent: true,
  opacity: 0.55,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
  fog: false,
});

const outerPlume = new THREE.Mesh(new THREE.ConeGeometry(1, 1, 16, 1, true), outerMat);
outerPlume.scale.set(2.6, 38, 2.6);
outerPlume.position.y = -19;
plumeGroup.add(outerPlume);

const midPlume = new THREE.Mesh(new THREE.ConeGeometry(1, 1, 16, 1, true), midMat);
midPlume.scale.set(1.8, 31, 1.8);
midPlume.position.y = -15.5;
plumeGroup.add(midPlume);

const corePlume = new THREE.Mesh(new THREE.ConeGeometry(1, 1, 16, 1, true), coreMat);
corePlume.scale.set(1.2, 25, 1.2);
corePlume.position.y = -12.5;
plumeGroup.add(corePlume);

const glowMat = new THREE.SpriteMaterial({
  map: softTexture,
  color: 0xffd27a,
  transparent: true,
  opacity: 0.9,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  toneMapped: false,
});
const glow = new THREE.Sprite(glowMat);
glow.scale.set(18, 18, 1);
glow.position.y = -2;
plumeGroup.add(glow);

const diamondMat = new THREE.MeshBasicMaterial({
  color: 0xfff2b0,
  transparent: true,
  opacity: 0.85,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  toneMapped: false,
  fog: false,
});
for (let i = 0; i < 4; i++) {
  const diamond = new THREE.Mesh(new THREE.OctahedronGeometry(0.7, 0), diamondMat);
  diamond.position.y = -6 - i * 7;
  diamond.scale.set(1, 1.8, 1);
  plumeGroup.add(diamond);
}

const plumeLight = new THREE.PointLight(0xff9a3c, 0, 600, 2);
plumeLight.position.set(0, -2, 0);
rocket.add(plumeLight);

const smokeParticles: SmokeParticle[] = [];
for (let i = 0; i < 260; i++) {
  const mat = new THREE.SpriteMaterial({
    map: softTexture,
    color: 0xffffff,
    transparent: true,
    opacity: 0,
    depthWrite: false,
  });
  const sprite = new THREE.Sprite(mat);
  sprite.visible = false;
  scene.add(sprite);
  smokeParticles.push({
    sprite,
    mat,
    vel: new THREE.Vector3(),
    life: 0,
    maxLife: 1,
    size: 1,
    growth: 1,
    baseOpacity: 0.5,
    active: false,
  });
}

const MAX_TRAIL = 20000;
const trailPositions = new Float32Array(MAX_TRAIL * 6);
const trailGeo = new THREE.BufferGeometry();
const trailPosAttr = new THREE.BufferAttribute(trailPositions, 3);
trailPosAttr.setUsage(THREE.DynamicDrawUsage);
trailGeo.setAttribute('position', trailPosAttr);

const trailIndices = new Uint16Array((MAX_TRAIL - 1) * 6);
for (let i = 0; i < MAX_TRAIL - 1; i++) {
  const a = i * 2;
  const b = a + 1;
  const c = a + 2;
  const d = a + 3;
  const o = i * 6;
  trailIndices[o] = a;
  trailIndices[o + 1] = b;
  trailIndices[o + 2] = c;
  trailIndices[o + 3] = b;
  trailIndices[o + 4] = d;
  trailIndices[o + 5] = c;
}
trailGeo.setIndex(new THREE.BufferAttribute(trailIndices, 1));
trailGeo.setDrawRange(0, 0);

const trailMat = new THREE.MeshBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.68,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
  fog: false,
});
const trailMesh = new THREE.Mesh(trailGeo, trailMat);
trailMesh.frustumCulled = false;
trailMesh.renderOrder = 4;
trailMesh.visible = false;
scene.add(trailMesh);

const composer = new EffectComposer(renderer);
composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
composer.setSize(window.innerWidth, window.innerHeight);
const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.85, 0.45, 0.82);
composer.addPass(bloomPass);

const style = document.createElement('style');
style.textContent = `
  html, body { margin: 0; height: 100%; overflow: hidden; background: #000; }
  canvas { display: block; }
  #hud {
    position: fixed; left: 12px; top: 12px; padding: 10px 12px;
    background: rgba(0,0,0,0.45); color: #fff;
    font: 12px/1.4 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    border: 1px solid rgba(255,255,255,0.18); border-radius: 8px;
    pointer-events: none; user-select: none; text-shadow: 0 1px 2px #000;
  }
  #hud .row { display: flex; justify-content: space-between; gap: 18px; }
  #hud .buttons { display: flex; gap: 6px; margin-top: 8px; pointer-events: auto; }
  #hud button {
    pointer-events: auto; background: rgba(255,255,255,0.12); color: #fff;
    border: 1px solid rgba(255,255,255,0.25); border-radius: 5px;
    padding: 3px 8px; font: inherit; cursor: pointer;
  }
  #hud button.active {
    background: rgba(255,190,80,0.85); color: #111; border-color: #ffd27a;
  }
`;
document.head.appendChild(style);

const hud = document.createElement('div');
hud.id = 'hud';

const row1 = document.createElement('div');
row1.className = 'row';
const timeEl = document.createElement('span');
timeEl.textContent = 'T+ 00:00.0';
const speedEl = document.createElement('span');
speedEl.textContent = 'x1';
row1.appendChild(timeEl);
row1.appendChild(speedEl);

const row2 = document.createElement('div');
row2.className = 'row';
const altEl = document.createElement('span');
altEl.textContent = 'ALT 0.00 km';
const velEl = document.createElement('span');
velEl.textContent = 'VEL 0 m/s';
row2.appendChild(altEl);
row2.appendChild(velEl);

const buttonsRow = document.createElement('div');
buttonsRow.className = 'buttons';
const speedButtons: HTMLButtonElement[] = [];
for (const s of [1, 10, 30]) {
  const b = document.createElement('button');
  b.textContent = `x${s}`;
  b.dataset.speed = String(s);
  b.addEventListener('click', () => setViewerSpeed(s));
  speedButtons.push(b);
  buttonsRow.appendChild(b);
}

hud.appendChild(row1);
hud.appendChild(row2);
hud.appendChild(buttonsRow);
document.body.appendChild(hud);

function formatTime(t: number): string {
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  return String(m).padStart(2, '0') + ':' + s.toFixed(1).padStart(4, '0');
}

function setViewerSpeed(s: number): void {
  viewerSpeed = s;
  updateSpeedButtons();
  updateHud();
}

function updateSpeedButtons(): void {
  for (const b of speedButtons) {
    const active = viewerSpeed !== null && Number(b.dataset.speed) === viewerSpeed;
    b.classList.toggle('active', active);
  }
}

function updateHud(): void {
  const speed = getSpeed();
  timeEl.textContent = 'T+ ' + formatTime(simTime);
  altEl.textContent = 'ALT ' + (alt / 1000).toFixed(2) + ' km';
  velEl.textContent = 'VEL ' + Math.round(Math.hypot(vel, vx)) + ' m/s';
  speedEl.textContent = 'x' + speed;
  for (const b of speedButtons) {
    const active = viewerSpeed !== null && Number(b.dataset.speed) === viewerSpeed;
    b.classList.toggle('active', active);
  }
}

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === '1') setViewerSpeed(1);
  else if (e.key === '2') setViewerSpeed(10);
  else if (e.key === '3') setViewerSpeed(30);
});

function resetSmoke(): void {
  smokeAccumulator = 0;
  for (const p of smokeParticles) {
    p.active = false;
    p.sprite.visible = false;
  }
}

function spawnSmoke(): void {
  const p = smokeParticles.find((q) => !q.active);
  if (!p) return;
  const side = Math.random() < 0.5 ? -1 : 1;
  p.active = true;
  p.sprite.visible = true;
  p.sprite.position.set((Math.random() - 0.5) * 18, 2 + Math.random() * 4, side * (55 + Math.random() * 15));
  p.vel.set((Math.random() - 0.5) * 10, 1.5 + Math.random() * 3, side * (10 + Math.random() * 18));
  p.maxLife = 7 + Math.random() * 9;
  p.life = p.maxLife;
  p.size = 12 + Math.random() * 22;
  p.growth = 4 + Math.random() * 8;
  p.baseOpacity = 0.35 + Math.random() * 0.25;
  p.mat.opacity = 0;
  p.sprite.scale.set(p.size, p.size, 1);
}

function updateSmoke(dt: number): void {
  const sdt = Math.min(dt, 0.05);
  const burning = simTime < BURN_TIME;

  if (burning && simTime < 80) {
    const rate = simTime < 15 ? 55 : 25;
    smokeAccumulator += sdt * rate;
    let guard = 0;
    while (smokeAccumulator >= 1 && guard < 20) {
      spawnSmoke();
      smokeAccumulator -= 1;
      guard++;
    }
  } else {
    smokeAccumulator = 0;
  }

  for (const p of smokeParticles) {
    if (!p.active) continue;
    p.life -= sdt;
    if (p.life <= 0) {
      p.active = false;
      p.sprite.visible = false;
      continue;
    }

    p.vel.y += 2.2 * sdt;
    p.vel.x *= 1 - 0.35 * sdt;
    p.vel.z *= 1 - 0.35 * sdt;
    p.sprite.position.addScaledVector(p.vel, sdt);
    if (p.sprite.position.y < 2) p.sprite.position.y = 2;

    p.size += p.growth * sdt;
    p.sprite.scale.set(p.size, p.size, 1);

    const age = p.maxLife - p.life;
    const fadeIn = Math.min(1, age * 3.0);
    const fadeOut = Math.min(1, p.life * 0.9);
    p.mat.opacity = p.baseOpacity * fadeIn * fadeOut;
  }
}

const chaseOffset = new THREE.Vector3(55, 30, 70);

function updateCamera(dt: number): void {
  const targetBlend = alt > 115 ? 1 : 0;
  camBlend += (targetBlend - camBlend) * (1 - Math.exp(-dt * 2.2));

  const base = new THREE.Vector3(rocketX, alt + PAD_TOP, 0);
  const chasePos = base.clone().add(chaseOffset);
  const desired = initialCam.clone().lerp(chasePos, camBlend);
  desired.y = Math.max(2, desired.y);
  camera.position.copy(desired);

  const look = base.clone().add(new THREE.Vector3(0, 35, 0));
  camera.lookAt(look);
}

function updateTrail(): void {
  const pts = trail;
  if (pts.length < 2) {
    trailMesh.visible = false;
    return;
  }

  const stride = Math.max(1, Math.ceil(pts.length / MAX_TRAIL));
  let vi = 0;

  for (let i = 0; i < pts.length && vi < MAX_TRAIL; i += stride) {
    const p = pts[i];
    const age = (pts.length - 1 - i) * 0.06;
    const px = p.x + age * 0.35;
    const py = p.y;
    const pz = p.z + age * 0.12;

    const iPrev = Math.max(0, i - stride);
    const iNext = Math.min(pts.length - 1, i + stride);
    const a = pts[iPrev];
    const b = pts[iNext];
    const tx = b.x - a.x;
    const ty = b.y - a.y;
    const tz = b.z - a.z;

    const vx0 = camera.position.x - px;
    const vy0 = camera.position.y - py;
    const vz0 = camera.position.z - pz;

    let sx = ty * vz0 - tz * vy0;
    let sy = tz * vx0 - tx * vz0;
    let sz = tx * vy0 - ty * vx0;
    const sl = Math.hypot(sx, sy, sz);

    if (sl < 0.0001) {
      sx = 1.6;
      sy = 0;
      sz = 0;
    } else {
      const w = 1.6 / sl;
      sx *= w;
      sy *= w;
      sz *= w;
    }

    const idx = vi * 6;
    trailPositions[idx] = px - sx;
    trailPositions[idx + 1] = py - sy;
    trailPositions[idx + 2] = pz - sz;
    trailPositions[idx + 3] = px + sx;
    trailPositions[idx + 4] = py + sy;
    trailPositions[idx + 5] = pz + sz;
    vi++;
  }

  trailPosAttr.needsUpdate = true;
  trailGeo.setDrawRange(0, Math.max(0, (vi - 1) * 6));
  trailMesh.visible = vi >= 2;
}

function updateVisuals(dt: number, time: number): void {
  const baseY = alt + PAD_TOP;
  rocket.position.set(rocketX, baseY, 0);
  rocket.rotation.z = -pitch;

  const burning = simTime < BURN_TIME;
  plumeGroup.visible = burning;

  if (burning) {
    const lengthScale = 1 + Math.min(alt / 18000, 5.5);
    const widthScale = 1 + Math.min(alt / 35000, 2.8);
    const flick = 0.82 + 0.12 * Math.sin(time * 43.0) + 0.06 * Math.sin(time * 97.0 + 1.3);

    plumeGroup.scale.set(widthScale, lengthScale, widthScale);
    coreMat.opacity = 0.85 + 0.15 * flick;
    midMat.opacity = 0.62 + 0.16 * flick;
    outerMat.opacity = 0.42 + 0.16 * flick;
    glowMat.opacity = 0.7 + 0.25 * flick;
    plumeLight.intensity = 16000 * flick * (1 + Math.min(alt / 50000, 1));
  } else {
    plumeLight.intensity = 0;
  }

  updateCamera(dt);

  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  skyMat.uniforms.uAltitude.value = alt;

  const starOpacity = smoothstep(65000, 100000, alt);
  starsMat.opacity = starOpacity;
  stars.visible = starOpacity > 0.01;

  const fogFade = smoothstep(20000, 100000, alt);
  fog.color.copy(HAZE_COLOR).lerp(SPACE_COLOR, fogFade);
  fog.near = 1500 + fogFade * 20000;
  fog.far = 25000 + fogFade * 600000;

  updateSmoke(dt);
  updateTrail();
  updateHud();
}

function resetSim(): void {
  simTime = 0;
  alt = 0;
  vel = 0;
  vx = 0;
  rocketX = 0;
  pitch = 0;
  acc = accelerations(0, 0, M0, 0).ay;
  viewerSpeed = null;

  trail.length = 0;
  camBlend = 0;
  camera.position.copy(initialCam);

  rocket.position.set(0, PAD_TOP, 0);
  rocket.rotation.z = 0;
  plumeGroup.visible = true;
  plumeGroup.scale.set(1, 1, 1);
  plumeLight.intensity = 0;

  trailMesh.visible = false;
  resetSmoke();
  updateSpeedButtons();
  updateHud();
}

function stepSim(dt: number): void {
  if (dt <= 0) {
    trail.push({ x: rocketX, y: alt + PAD_TOP, z: 0 });
    return;
  }

  const n = Math.ceil(dt / MAX_SUBSTEP);
  const h = dt / n;

  for (let i = 0; i < n; i++) {
    const m = massAt(simTime);
    const p = pitchAt(simTime);
    const a = accelerations(simTime, alt, m, p);

    vel += a.ay * h;
    vx += a.ax * h;
    alt += vel * h;
    rocketX += vx * h;

    if (alt < 0) {
      alt = 0;
      if (vel < 0) vel = 0;
    }

    simTime += h;
  }

  pitch = pitchAt(simTime);
  acc = accelerations(simTime, alt, massAt(simTime), pitch).ay;
  trail.push({ x: rocketX, y: alt + PAD_TOP, z: 0 });
}

const rocketApi = {
  reset: resetSim,
  step: stepSim,
  state: () => ({
    t: simTime,
    alt,
    vel,
    acc,
    pitch,
    speed: getSpeed(),
  }),
  trail,
  paused: false,
};

const clock = new THREE.Clock();

function animate(): void {
  const dt = Math.min(clock.getDelta(), 0.1);
  elapsed += dt;

  const speed = getSpeed();
  if (!rocketApi.paused) {
    rocketApi.step(Math.min(dt, 1 / 30) * speed);
  }

  updateVisuals(dt, elapsed);
  composer.render();

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
}

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  bloomPass.resolution.set(w, h);
}

window.addEventListener('resize', onResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__rocket = rocketApi;
(window as any).__ready = false;

resetSim();
renderer.setAnimationLoop(animate);
```