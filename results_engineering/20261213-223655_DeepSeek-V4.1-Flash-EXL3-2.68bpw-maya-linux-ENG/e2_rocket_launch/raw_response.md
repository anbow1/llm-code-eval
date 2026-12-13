```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const g0 = 9.81;
const R = 6_371_000;
const m0 = 550_000;
const dryMass = 220_000;
const burnTime = 200;
const padTop = 1.0;

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  logarithmicDepthBuffer: false,
  powerPreference: 'high-performance',
});
const pixelRatio = Math.min(window.devicePixelRatio || 1, 2);
renderer.setPixelRatio(pixelRatio);
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.92;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.position = 'fixed';
renderer.domElement.style.inset = '0';
renderer.domElement.style.width = '100%';
renderer.domElement.style.height = '100%';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const fog = new THREE.FogExp2(0xb8cfdf, 0.000055);
scene.fog = fog;

const camera = new THREE.PerspectiveCamera(
  48,
  window.innerWidth / window.innerHeight,
  0.35,
  6_000_000
);
camera.position.set(54, 5.5, 96);

const sunDirection = new THREE.Vector3(0.38, 0.72, 0.58).normalize();
const sun = new THREE.DirectionalLight(0xfff2df, 3.1);
sun.position.copy(sunDirection).multiplyScalar(1800);
sun.target.position.set(0, 0, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 4200;
sun.shadow.camera.left = -520;
sun.shadow.camera.right = 520;
sun.shadow.camera.top = 520;
sun.shadow.camera.bottom = -520;
sun.shadow.bias = -0.00035;
sun.shadow.normalBias = 0.6;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x48622e, 0.55);
scene.add(hemi);

const fill = new THREE.DirectionalLight(0x8eb7ff, 0.35);
fill.position.set(-800, 420, -600);
scene.add(fill);

function makeCanvasTexture(width: number, height: number, draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas is not available');
  draw(ctx, width, height);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  return tex;
}

const concreteTexture = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#8d8b84';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 6000; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const a = Math.random() * 0.12;
    const v = Math.random() < 0.5 ? 30 : 230;
    ctx.fillStyle = `rgba(${v},${v},${v},${a})`;
    ctx.fillRect(x, y, 1 + Math.random() * 3, 1 + Math.random() * 3);
  }
  for (let i = 0; i < 26; i++) {
    ctx.strokeStyle = `rgba(55,55,50,${0.08 + Math.random() * 0.12})`;
    ctx.lineWidth = 1 + Math.random() * 2;
    ctx.beginPath();
    let x = Math.random() * w;
    let y = Math.random() * h;
    ctx.moveTo(x, y);
    const segs = 4 + Math.floor(Math.random() * 8);
    for (let j = 0; j < segs; j++) {
      x += (Math.random() - 0.5) * 34;
      y += (Math.random() - 0.5) * 34;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(45,45,42,0.25)';
  ctx.lineWidth = 3;
  for (let x = 0; x <= w; x += w / 4) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
  for (let y = 0; y <= h; y += h / 4) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
    ctx.stroke();
  }
});
concreteTexture.wrapS = THREE.RepeatWrapping;
concreteTexture.wrapT = THREE.RepeatWrapping;
concreteTexture.repeat.set(2.2, 2.2);

const grassTexture = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#3e5722';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 12000; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const green = 55 + Math.random() * 95;
    const red = 30 + Math.random() * 65;
    const blue = 16 + Math.random() * 38;
    ctx.fillStyle = `rgba(${red},${green},${blue},${0.16 + Math.random() * 0.35})`;
    const s = 1 + Math.random() * 3;
    ctx.fillRect(x, y, s, s * (0.4 + Math.random() * 1.2));
  }
  for (let i = 0; i < 500; i++) {
    ctx.strokeStyle = `rgba(${45 + Math.random() * 55},${70 + Math.random() * 80},${20 + Math.random() * 35},${0.15 + Math.random() * 0.25})`;
    ctx.lineWidth = 1;
    const x = Math.random() * w;
    const y = Math.random() * h;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + (Math.random() - 0.5) * 10, y - 4 - Math.random() * 8);
    ctx.stroke();
  }
});
grassTexture.wrapS = THREE.RepeatWrapping;
grassTexture.wrapT = THREE.RepeatWrapping;
grassTexture.repeat.set(48, 48);

const concreteMat = new THREE.MeshStandardMaterial({
  map: concreteTexture,
  color: 0xd1cfc7,
  roughness: 0.88,
  metalness: 0.04,
});
const darkConcreteMat = new THREE.MeshStandardMaterial({
  color: 0x242321,
  roughness: 0.96,
  metalness: 0.02,
});
const metalMat = new THREE.MeshStandardMaterial({
  color: 0x8c9399,
  roughness: 0.42,
  metalness: 0.65,
});
const darkMetalMat = new THREE.MeshStandardMaterial({
  color: 0x3b3f43,
  roughness: 0.45,
  metalness: 0.72,
});
const whiteMat = new THREE.MeshStandardMaterial({
  color: 0xf3f2ec,
  roughness: 0.36,
  metalness: 0.12,
});
const interstageMat = new THREE.MeshStandardMaterial({
  color: 0x8a8c8f,
  roughness: 0.52,
  metalness: 0.28,
});
const engineMat = new THREE.MeshStandardMaterial({
  color: 0x2c2e31,
  roughness: 0.34,
  metalness: 0.86,
  side: THREE.DoubleSide,
});
const flameTrenchMat = new THREE.MeshStandardMaterial({
  color: 0x151413,
  roughness: 1.0,
  metalness: 0.0,
});
const roadMat = new THREE.MeshStandardMaterial({
  color: 0x262728,
  roughness: 0.95,
  metalness: 0.02,
});
const sandMat = new THREE.MeshStandardMaterial({
  color: 0xbfae86,
  roughness: 0.92,
  metalness: 0.01,
});
const buildingMat = new THREE.MeshStandardMaterial({
  color: 0xd7d5cc,
  roughness: 0.78,
  metalness: 0.03,
});
const roofMat = new THREE.MeshStandardMaterial({
  color: 0x7c7a72,
  roughness: 0.85,
  metalness: 0.05,
});

const farGroundGeometry = new THREE.PlaneGeometry(3_000_000, 3_000_000, 180, 180);
farGroundGeometry.rotateX(-Math.PI / 2);
const farPos = farGroundGeometry.getAttribute('position') as THREE.BufferAttribute;
for (let i = 0; i < farPos.count; i++) {
  const x = farPos.getX(i);
  const z = farPos.getZ(i);
  const drop = (x * x + z * z) / (2 * R);
  farPos.setY(i, -drop);
}
farPos.needsUpdate = true;
farGroundGeometry.computeVertexNormals();

const farGroundMat = new THREE.ShaderMaterial({
  uniforms: {
    uSunDir: { value: sunDirection.clone() },
    uAltitude: { value: 0 },
  },
  vertexShader: `
    varying vec3 vWorldPosition;
    varying vec3 vWorldNormal;
    void main() {
      vec4 world = modelMatrix * vec4(position, 1.0);
      vWorldPosition = world.xyz;
      vWorldNormal = normalize(mat3(modelMatrix) * normal);
      gl_Position = projectionMatrix * viewMatrix * world;
    }
  `,
  fragmentShader: `
    uniform vec3 uSunDir;
    uniform float uAltitude;
    varying vec3 vWorldPosition;
    varying vec3 vWorldNormal;

    float hash(vec2 p) {
      p = fract(p * vec2(123.34, 456.21));
      p += dot(p, p + 45.32);
      return fract(p.x * p.y);
    }

    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      f = f * f * (3.0 - 2.0 * f);
      float a = hash(i);
      float b = hash(i + vec2(1.0, 0.0));
      float c = hash(i + vec2(0.0, 1.0));
      float d = hash(i + vec2(1.0, 1.0));
      return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
    }

    void main() {
      vec3 p = vWorldPosition;
      float coast = -1600.0
        + sin(p.x * 0.000022) * 1250.0
        + sin(p.x * 0.000061) * 320.0
        + sin(p.z * 0.000015) * 260.0;

      float beach = exp(-abs(p.z - coast) / 240.0);
      float landMask = smoothstep(coast - 130.0, coast + 130.0, p.z);

      float n1 = noise(p.xz * 0.00032);
      float n2 = noise(p.xz * 0.0014);
      float n3 = noise(p.xz * 0.007);

      vec3 oceanDeep = vec3(0.018, 0.105, 0.165);
      vec3 oceanShallow = vec3(0.035, 0.245, 0.315);
      vec3 ocean = mix(oceanDeep, oceanShallow, 0.35 + 0.65 * n2);

      vec3 scrubDark = vec3(0.075, 0.155, 0.045);
      vec3 scrubGreen = vec3(0.185, 0.285, 0.075);
      vec3 scrubBrown = vec3(0.205, 0.225, 0.095);
      vec3 land = mix(scrubDark, scrubGreen, n1);
      land = mix(land, scrubBrown, smoothstep(0.55, 0.95, n3) * 0.45);

      vec3 base = mix(ocean, land, landMask);
      base = mix(base, vec3(0.66, 0.58, 0.42), beach * 0.55);

      vec3 normal = normalize(vWorldNormal);
      float sunLight = max(dot(normal, normalize(uSunDir)), 0.0);
      float oceanSpecular = landMask < 0.5 ? pow(max(dot(normal, normalize(uSunDir)), 0.0), 26.0) * 0.45 : 0.0;
      vec3 lit = base * (0.30 + 0.92 * sunLight);
      lit += vec3(1.0, 0.92, 0.76) * oceanSpecular;

      float distanceToCamera = distance(vWorldPosition, cameraPosition);
      float haze = 1.0 - exp(-distanceToCamera * 0.0000022);
      vec3 hazeColor = mix(vec3(0.67, 0.79, 0.88), vec3(0.035, 0.06, 0.10), smoothstep(0.0, 1.0, clamp(uAltitude / 100000.0, 0.0, 1.0)));
      vec3 color = mix(lit, hazeColor, clamp(haze * 0.92, 0.0, 1.0));
      gl_FragColor = vec4(color, 1.0);
    }
  `,
  side: THREE.DoubleSide,
});
const farGround = new THREE.Mesh(farGroundGeometry, farGroundMat);
farGround.receiveShadow = false;
farGround.frustumCulled = false;
scene.add(farGround);

const localLandGeometry = new THREE.PlaneGeometry(8000, 8000, 48, 48);
localLandGeometry.rotateX(-Math.PI / 2);
const localLandMat = new THREE.MeshStandardMaterial({
  map: grassTexture,
  color: 0xcdd8b4,
  roughness: 0.96,
  metalness: 0.0,
});
const localLand = new THREE.Mesh(localLandGeometry, localLandMat);
localLand.position.set(0, 0.06, 2800);
localLand.receiveShadow = true;
scene.add(localLand);

const localOceanGeometry = new THREE.PlaneGeometry(38_000, 38_000, 1, 1);
localOceanGeometry.rotateX(-Math.PI / 2);
const localOceanMat = new THREE.MeshStandardMaterial({
  color: 0x0d4056,
  roughness: 0.24,
  metalness: 0.05,
});
const localOcean = new THREE.Mesh(localOceanGeometry, localOceanMat);
localOcean.position.set(0, 0.015, -19000);
localOcean.receiveShadow = true;
scene.add(localOcean);

const beach = new THREE.Mesh(new THREE.PlaneGeometry(8000, 260), sandMat);
beach.rotation.x = -Math.PI / 2;
beach.position.set(0, 0.08, -1470);
beach.receiveShadow = true;
scene.add(beach);

function addRoad(x: number, z: number, width: number, depth: number): void {
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(width, depth), roadMat);
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.set(x, 0.1, z);
  mesh.receiveShadow = true;
  scene.add(mesh);
}

addRoad(38, 2450, 22, 5200);
addRoad(0, 1550, 6400, 18);
addRoad(-1800, 700, 16, 2100);
addRoad(2050, 900, 16, 1800);

const buildingGroup = new THREE.Group();
scene.add(buildingGroup);

function addBuilding(x: number, z: number, w: number, h: number, d: number): void {
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), buildingMat);
  body.position.set(x, h * 0.5 + 0.1, z);
  body.castShadow = true;
  body.receiveShadow = true;
  buildingGroup.add(body);

  const roof = new THREE.Mesh(new THREE.BoxGeometry(w * 1.04, Math.max(0.7, h * 0.08), d * 1.04), roofMat);
  roof.position.set(x, h + 0.1 + Math.max(0.7, h * 0.08) * 0.5, z);
  roof.castShadow = true;
  roof.receiveShadow = true;
  buildingGroup.add(roof);
}

for (let i = 0; i < 26; i++) {
  const angle = Math.random() * Math.PI * 2;
  const dist = 420 + Math.random() * 2100;
  const x = Math.cos(angle) * dist;
  const z = Math.sin(angle) * dist + 700;
  if (z < -900) continue;
  const w = 28 + Math.random() * 110;
  const d = 24 + Math.random() * 90;
  const h = 4 + Math.random() * 18;
  addBuilding(x, z, w, h, d);
}

addBuilding(170, 320, 95, 18, 55);
addBuilding(-220, 390, 72, 12, 48);
addBuilding(360, 740, 130, 20, 72);

const scrubGeometry = new THREE.IcosahedronGeometry(2.2, 0);
const scrubMat = new THREE.MeshStandardMaterial({
  color: 0x3b5224,
  roughness: 0.98,
  metalness: 0.0,
});
const scrubCount = 620;
const scrubMesh = new THREE.InstancedMesh(scrubGeometry, scrubMat, scrubCount);
scrubMesh.castShadow = true;
scrubMesh.receiveShadow = true;
const scrubDummy = new THREE.Object3D();
for (let i = 0; i < scrubCount; i++) {
  let x = 0;
  let z = 0;
  for (let tries = 0; tries < 12; tries++) {
    x = (Math.random() - 0.5) * 5200;
    z = (Math.random() - 0.5) * 4200 + 2500;
    if (Math.hypot(x, z) > 150 && z > -1150) break;
  }
  if (z < -1100) z = -1000 + Math.random() * 400;
  const s = 0.35 + Math.random() * 2.8;
  scrubDummy.position.set(x, 0.5 + s * 0.7, z);
  scrubDummy.scale.set(s * (0.8 + Math.random() * 0.5), s * (0.35 + Math.random() * 0.55), s * (0.8 + Math.random() * 0.5));
  scrubDummy.rotation.y = Math.random() * Math.PI * 2;
  scrubDummy.updateMatrix();
  scrubMesh.setMatrixAt(i, scrubDummy.matrix);
}
scrubMesh.instanceMatrix.needsUpdate = true;
scene.add(scrubMesh);

const padSlabWidth = (92 - 18) * 0.5;
const padSlabLeft = new THREE.Mesh(new THREE.BoxGeometry(padSlabWidth, 1.0, 92), concreteMat);
padSlabLeft.position.set(-(18 * 0.5 + padSlabWidth * 0.5), 0.5, 0);
padSlabLeft.castShadow = true;
padSlabLeft.receiveShadow = true;
scene.add(padSlabLeft);

const padSlabRight = padSlabLeft.clone();
padSlabRight.position.x = 18 * 0.5 + padSlabWidth * 0.5;
scene.add(padSlabRight);

const padFront = new THREE.Mesh(new THREE.BoxGeometry(18, 1.0, 12), concreteMat);
padFront.position.set(0, 0.5, 40);
padFront.castShadow = true;
padFront.receiveShadow = true;
scene.add(padFront);

const padBack = new THREE.Mesh(new THREE.BoxGeometry(18, 1.0, 12), concreteMat);
padBack.position.set(0, 0.5, -40);
padBack.castShadow = true;
padBack.receiveShadow = true;
scene.add(padBack);

const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(18, 0.18, 92), flameTrenchMat);
trenchFloor.position.set(0, 0.09, 0);
trenchFloor.receiveShadow = true;
scene.add(trenchFloor);

const trenchGlow = new THREE.PointLight(0xff7a22, 0, 85, 2);
trenchGlow.position.set(0, 1.3, 0);
scene.add(trenchGlow);

const clampMat = new THREE.MeshStandardMaterial({
  color: 0x4f5357,
  roughness: 0.45,
  metalness: 0.72,
});
for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
  const clamp = new THREE.Mesh(new THREE.BoxGeometry(1.0, 1.8, 1.6), clampMat);
  clamp.position.set(Math.cos(a) * 3.2, 1.1, Math.sin(a) * 3.2);
  clamp.rotation.y = -a;
  clamp.castShadow = true;
  scene.add(clamp);
}

function addBeam(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius: number, material: THREE.Material): void {
  const dir = new THREE.Vector3().subVectors(b, a);
  const length = dir.length();
  if (length < 0.001) return;
  const midpoint = new THREE.Vector3().addVectors(a, b).multiplyScalar(0.5);
  const geometry = new THREE.CylinderGeometry(radius, radius, length, 6, 1, false);
  const beam = new THREE.Mesh(geometry, material);
  beam.position.copy(midpoint);
  beam.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
  beam.castShadow = true;
  beam.receiveShadow = true;
  parent.add(beam);
}

function createLatticeTower(width: number, height: number, levels: number, baseY: number, material: THREE.Material, radius: number): THREE.Group {
  const group = new THREE.Group();
  const half = width * 0.5;
  const corners = [
    new THREE.Vector3(-half, 0, -half),
    new THREE.Vector3(half, 0, -half),
    new THREE.Vector3(half, 0, half),
    new THREE.Vector3(-half, 0, half),
  ];
  for (const c of corners) {
    addBeam(
      group,
      new THREE.Vector3(c.x, baseY, c.z),
      new THREE.Vector3(c.x, baseY + height, c.z),
      radius,
      material
    );
  }
  const step = height / levels;
  for (let i = 1; i <= levels; i++) {
    const y0 = baseY + (i - 1) * step;
    const y1 = baseY + i * step;
    for (let j = 0; j < 4; j++) {
      const a = corners[j];
      const b = corners[(j + 1) % 4];
      addBeam(group, new THREE.Vector3(a.x, y1, a.z), new THREE.Vector3(b.x, y1, b.z), radius * 0.48, material);
      addBeam(group, new THREE.Vector3(a.x, y0, a.z), new THREE.Vector3(b.x, y1, b.z), radius * 0.36, material);
      addBeam(group, new THREE.Vector3(b.x, y0, b.z), new THREE.Vector3(a.x, y1, a.z), radius * 0.36, material);
    }
  }
  return group;
}

const tower = createLatticeTower(8.5, 88, 18, 1.0, metalMat, 0.23);
tower.position.set(11.5, 0, 0);
scene.add(tower);

const towerTopDeck = new THREE.Mesh(new THREE.BoxGeometry(9.5, 1.0, 9.5), darkMetalMat);
towerTopDeck.position.set(11.5, 89.4, 0);
towerTopDeck.castShadow = true;
towerTopDeck.receiveShadow = true;
scene.add(towerTopDeck);

addBeam(scene, new THREE.Vector3(11.5, 53, 0), new THREE.Vector3(4.0, 53, 0), 0.32, metalMat);
addBeam(scene, new THREE.Vector3(11.5, 30, 0), new THREE.Vector3(4.0, 30, 0), 0.28, metalMat);

const mastPositions = [
  new THREE.Vector3(66, 0, 58),
  new THREE.Vector3(-66, 0, 58),
  new THREE.Vector3(66, 0, -58),
  new THREE.Vector3(-66, 0, -58),
];
const redLightMat = new THREE.MeshStandardMaterial({
  color: 0xff1d12,
  emissive: 0xff1208,
  emissiveIntensity: 4.2,
  roughness: 0.35,
  metalness: 0.05,
});
for (const p of mastPositions) {
  const mast = createLatticeTower(3.6, 112, 22, 0.7, darkMetalMat, 0.12);
  mast.position.copy(p);
  scene.add(mast);
  const lightBall = new THREE.Mesh(new THREE.SphereGeometry(0.65, 12, 8), redLightMat);
  lightBall.position.set(p.x, 113.2, p.z);
  scene.add(lightBall);
}

const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, padTop, 0);
scene.add(rocketGroup);

const engineSkirt = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 4.0, 48, 1, false), interstageMat);
engineSkirt.position.y = 3.8;
engineSkirt.castShadow = true;
engineSkirt.receiveShadow = true;
rocketGroup.add(engineSkirt);

const firstStage = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 38.0, 64, 1, false), whiteMat);
firstStage.position.y = 24.8;
firstStage.castShadow = true;
firstStage.receiveShadow = true;
rocketGroup.add(firstStage);

const interstage = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 5.0, 56, 1, false), interstageMat);
interstage.position.y = 46.3;
interstage.castShadow = true;
interstage.receiveShadow = true;
rocketGroup.add(interstage);

const secondStage = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 12.0, 56, 1, false), whiteMat);
secondStage.position.y = 54.8;
secondStage.castShadow = true;
secondStage.receiveShadow = true;
rocketGroup.add(secondStage);

const fairingPoints: THREE.Vector2[] = [
  new THREE.Vector2(1.85, 0.0),
  new THREE.Vector2(1.85, 1.8),
  new THREE.Vector2(1.72, 3.2),
  new THREE.Vector2(1.48, 4.8),
  new THREE.Vector2(1.15, 6.3),
  new THREE.Vector2(0.76, 7.7),
  new THREE.Vector2(0.38, 8.7),
  new THREE.Vector2(0.08, 9.2),
];
const fairingGeo = new THREE.LatheGeometry(fairingPoints, 64);
const fairing = new THREE.Mesh(fairingGeo, whiteMat);
fairing.position.y = 60.8;
fairing.castShadow = true;
fairing.receiveShadow = true;
rocketGroup.add(fairing);

const nozzleGeometry = new THREE.CylinderGeometry(0.26, 0.54, 1.8, 16, 1, true);
const nozzlePositions: THREE.Vector3[] = [new THREE.Vector3(0, 0.9, 0)];
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2;
  nozzlePositions.push(new THREE.Vector3(Math.cos(a) * 1.08, 0.9, Math.sin(a) * 1.08));
}
for (const p of nozzlePositions) {
  const nozzle = new THREE.Mesh(nozzleGeometry, engineMat);
  nozzle.position.copy(p);
  nozzle.castShadow = true;
  nozzle.receiveShadow = true;
  rocketGroup.add(nozzle);
}

const gridFinMat = new THREE.MeshStandardMaterial({ color: 0x343638, roughness: 0.4, metalness: 0.7 });
for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
  const fin = new THREE.Mesh(new THREE.BoxGeometry(0.18, 2.8, 1.7), gridFinMat);
  fin.position.set(Math.cos(a) * 2.05, 45.1, Math.sin(a) * 2.05);
  fin.rotation.y = -a;
  fin.castShadow = true;
  rocketGroup.add(fin);
}

const decalTexture = makeCanvasTexture(512, 1024, (ctx, w, h) => {
  ctx.clearRect(0, 0, w, h);

  ctx.save();
  ctx.translate(w * 0.5, h * 0.34);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = 'rgba(27,27,29,0.92)';
  ctx.font = 'bold 104px sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('SPACEX', 0, 0);
  ctx.restore();

  ctx.save();
  ctx.translate(w * 0.5, h * 0.72);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = 'rgba(27,27,29,0.82)';
  ctx.font = 'bold 42px sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('FALCON 9', 0, 0);
  ctx.restore();

  const fx = w * 0.29;
  const fy = h * 0.08;
  const fw = w * 0.42;
  const fh = fw * 0.52;
  ctx.fillStyle = '#f7f7f4';
  ctx.fillRect(fx, fy, fw, fh);
  const stripeH = fh / 7;
  for (let i = 1; i < 7; i += 2) {
    ctx.fillStyle = '#c8242c';
    ctx.fillRect(fx, fy + i * stripeH, fw, stripeH);
  }
  ctx.fillStyle = '#1d3d7a';
  ctx.fillRect(fx, fy, fw * 0.42, stripeH * 4);
  ctx.fillStyle = '#f4f4f0';
  for (let row = 0; row < 4; row++) {
    for (let col = 0; col < 5; col++) {
      const sx = fx + fw * 0.08 + col * fw * 0.06;
      const sy = fy + stripeH * 0.6 + row * stripeH * 0.82;
      ctx.fillRect(sx, sy, fw * 0.025, stripeH * 0.22);
    }
  }
});

function makeCylinderDecal(radius: number, height: number, halfAngle: number, yCenter: number, texture: THREE.Texture): THREE.Mesh {
  const segments = 28;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= segments; i++) {
    const u = i / segments;
    const angle = -halfAngle + u * halfAngle * 2;
    const x = Math.sin(angle) * radius;
    const z = Math.cos(angle) * radius;
    positions.push(x, -height * 0.5, z);
    uvs.push(u, 0);
    positions.push(x, height * 0.5, z);
    uvs.push(u, 1);
  }
  for (let i = 0; i < segments; i++) {
    const a = i * 2;
    const b = a + 1;
    const c = a + 2;
    const d = a + 3;
    indices.push(a, b, c, b, d, c);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({
    map: texture,
    transparent: true,
    alphaTest: 0.12,
    roughness: 0.42,
    metalness: 0.08,
    side: THREE.DoubleSide,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.y = yCenter;
  mesh.castShadow = false;
  return mesh;
}

const decalFront = makeCylinderDecal(1.855, 22, 0.55, 25, decalTexture);
rocketGroup.add(decalFront);
const decalBack = makeCylinderDecal(1.855, 22, 0.55, 25, decalTexture);
decalBack.rotation.y = Math.PI;
rocketGroup.add(decalBack);

const flameUniforms = {
  uTime: { value: 0 },
  uAltitude: { value: 0 },
  uFlicker: { value: 1 },
};
const flameMaterial = new THREE.ShaderMaterial({
  uniforms: flameUniforms,
  vertexShader: `
    varying vec2 vUv;
    varying vec3 vViewPosition;
    void main() {
      vUv = uv;
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      vViewPosition = -mv.xyz;
      gl_Position = projectionMatrix * mv;
    }
  `,
  fragmentShader: `
    uniform float uTime;
    uniform float uAltitude;
    uniform float uFlicker;
    varying vec2 vUv;
    varying vec3 vViewPosition;

    float hash(vec2 p) {
      p = fract(p * vec2(123.34, 456.21));
      p += dot(p, p + 45.32);
      return fract(p.x * p.y);
    }

    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      f = f * f * (3.0 - 2.0 * f);
      float a = hash(i);
      float b = hash(i + vec2(1.0, 0.0));
      float c = hash(i + vec2(0.0, 1.0));
      float d = hash(i + vec2(1.0, 1.0));
      return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
    }

    void main() {
      float along = 1.0 - clamp(vUv.y, 0.0, 1.0);
      float radial = abs(vUv.x - 0.5) * 2.0;
      float edge = smoothstep(1.0, 0.12, radial);
      float bodyFade = smoothstep(0.0, 0.06, along) * smoothstep(1.0, 0.72, along);
      float n = noise(vec2(vUv.x * 5.0, along * 15.0 - uTime * 7.0));
      float flick = 0.78 + 0.22 * sin(uTime * 53.0 + along * 12.0 + n * 5.0);
      float mach = pow(max(0.0, sin(along * 46.0 - uTime * 12.0 - n * 3.0)), 10.0);
      mach *= smoothstep(0.82, 0.15, along);

      vec3 coreColor = vec3(1.0, 0.97, 0.82);
      vec3 midColor = vec3(1.0, 0.54, 0.10);
      vec3 outerColor = vec3(0.72, 0.11, 0.015);
      vec3 color = mix(coreColor, midColor, smoothstep(0.03, 0.28, along));
      color = mix(color, outerColor, smoothstep(0.32, 0.88, along));
      color += coreColor * mach * 1.7;
      color *= flick * uFlicker;
      color *= 1.0 + smoothstep(0.5, 1.0, uAltitude / 80000.0) * 0.35;

      float alpha = edge * bodyFade * (0.95 - along * 0.45);
      gl_FragColor = vec4(color * 1.4, alpha);
    }
  `,
  transparent: true,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const plumeGeometry = new THREE.CylinderGeometry(0.72, 1.55, 1, 40, 1, true);
plumeGeometry.translate(0, -0.5, 0);
const flameMesh = new THREE.Mesh(plumeGeometry, flameMaterial);
flameMesh.position.y = 0;
flameMesh.renderOrder = 20;
rocketGroup.add(flameMesh);

const flameCoreMaterial = new THREE.MeshBasicMaterial({
  color: 0xfff3c9,
  transparent: true,
  opacity: 0.95,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const flameCore = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.8, 1, 24, 1, true), flameCoreMaterial);
flameCore.geometry.translate(0, -0.5, 0);
flameCore.position.y = 0.02;
flameCore.scale.set(1.05, 13, 1.05);
flameCore.renderOrder = 21;
rocketGroup.add(flameCore);

const flameLight = new THREE.PointLight(0xffb15c, 0, 520, 2);
flameLight.position.set(0, -2.5, 0);
rocketGroup.add(flameLight);

const flameCoreLight = new THREE.PointLight(0xffffff, 0, 260, 2);
flameCoreLight.position.set(0, -1.0, 0);
rocketGroup.add(flameCoreLight);

const smokeMax = 520;
interface SmokeParticle {
  active: boolean;
  position: THREE.Vector3;
  velocity: THREE.Vector3;
  age: number;
  life: number;
  baseSize: number;
  color: THREE.Color;
}

const smokeParticles: SmokeParticle[] = [];
for (let i = 0; i < smokeMax; i++) {
  smokeParticles.push({
    active: false,
    position: new THREE.Vector3(),
    velocity: new THREE.Vector3(),
    age: 0,
    life: 1,
    baseSize: 1,
    color: new THREE.Color(1, 1, 1),
  });
}

const smokePositions = new Float32Array(smokeMax * 3);
const smokeSizes = new Float32Array(smokeMax);
const smokeOpacities = new Float32Array(smokeMax);
const smokeColors = new Float32Array(smokeMax * 3);
const smokeGeometry = new THREE.BufferGeometry();
smokeGeometry.setAttribute('position', new THREE.BufferAttribute(smokePositions, 3));
smokeGeometry.setAttribute('aSize', new THREE.BufferAttribute(smokeSizes, 1));
smokeGeometry.setAttribute('aOpacity', new THREE.BufferAttribute(smokeOpacities, 1));
smokeGeometry.setAttribute('aColor', new THREE.BufferAttribute(smokeColors, 3));

const smokeMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uPixelRatio: { value: pixelRatio },
  },
  vertexShader: `
    attribute float aSize;
    attribute float aOpacity;
    attribute vec3 aColor;
    uniform float uPixelRatio;
    varying float vOpacity;
    varying vec3 vColor;
    void main() {
      vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = aSize * uPixelRatio * (300.0 / max(-mvPosition.z, 1.0));
      gl_Position = projectionMatrix * mvPosition;
      vOpacity = aOpacity;
      vColor = aColor;
    }
  `,
  fragmentShader: `
    varying float vOpacity;
    varying vec3 vColor;
    void main() {
      vec2 p = gl_PointCoord - vec2(0.5);
      float d = length(p);
      float soft = smoothstep(0.51, 0.06, d);
      if (soft <= 0.006) discard;
      gl_FragColor = vec4(vColor, soft * vOpacity);
    }
  `,
  transparent: true,
  depthWrite: false,
  blending: THREE.NormalBlending,
});
const smokePoints = new THREE.Points(smokeGeometry, smokeMaterial);
smokePoints.frustumCulled = false;
smokePoints.renderOrder = 12;
scene.add(smokePoints);

let smokeSpawnAccumulator = 0;

function spawnSmokeParticle(): void {
  let index = -1;
  for (let i = 0; i < smokeParticles.length; i++) {
    if (!smokeParticles[i].active) {
      index = i;
      break;
    }
  }
  if (index < 0) return;
  const p = smokeParticles[index];
  const side = Math.random() < 0.5 ? -1 : 1;
  const fromTrenchEnd = Math.random() < 0.62;
  let x = 0;
  let z = 0;
  let vx = 0;
  let vz = 0;
  if (fromTrenchEnd) {
    x = (Math.random() - 0.5) * 14;
    z = side * (35 + Math.random() * 7);
    vx = (Math.random() - 0.5) * 4;
    vz = side * (7 + Math.random() * 17);
  } else {
    x = side * (10 + Math.random() * 5);
    z = (Math.random() - 0.5) * 36;
    vx = side * (5 + Math.random() * 14);
    vz = (Math.random() - 0.5) * 4;
  }
  p.active = true;
  p.position.set(x, 1.3 + Math.random() * 1.8, z);
  p.velocity.set(vx, 1.2 + Math.random() * 4.5, vz);
  p.age = 0;
  p.life = 9 + Math.random() * 22;
  p.baseSize = 13 + Math.random() * 42;
  const c = 0.79 + Math.random() * 0.18;
  p.color.setRGB(c, c * (0.97 + Math.random() * 0.03), Math.min(1, c * 1.04));
}

function updateSmoke(dt: number): void {
  if (dt > 0) {
    for (let i = 0; i < smokeParticles.length; i++) {
      const p = smokeParticles[i];
      if (!p.active) {
        smokeOpacities[i] = 0;
        smokeSizes[i] = 0;
        continue;
      }
      p.age += dt;
      if (p.age >= p.life) {
        p.active = false;
        smokeOpacities[i] = 0;
        smokeSizes[i] = 0;
        continue;
      }
      const lifeN = p.age / p.life;
      p.velocity.y += (2.4 + 9.0 * lifeN) * dt;
      p.velocity.x += Math.sin(p.age * 0.45 + i) * 1.1 * dt;
      p.velocity.z += Math.cos(p.age * 0.37 + i * 1.7) * 0.8 * dt;
      const drag = Math.exp(-0.22 * dt);
      p.velocity.x *= drag;
      p.velocity.z *= drag;
      p.position.addScaledVector(p.velocity, dt);
      if (p.position.y < 1.1) {
        p.position.y = 1.1;
        if (p.velocity.y < 0) p.velocity.y *= -0.15;
      }
      const grow = 0.65 + lifeN * 2.7;
      const size = p.baseSize * grow;
      const fadeIn = Math.min(1, p.age / 1.2);
      const fadeOut = Math.min(1, (p.life - p.age) / Math.max(2.2, p.life * 0.22));
      const opacity = 0.62 * fadeIn * fadeOut * (1.0 - lifeN * 0.45);
      smokePositions[i * 3] = p.position.x;
      smokePositions[i * 3 + 1] = p.position.y;
      smokePositions[i * 3 + 2] = p.position.z;
      smokeSizes[i] = size;
      smokeOpacities[i] = opacity;
      smokeColors[i * 3] = p.color.r;
      smokeColors[i * 3 + 1] = p.color.g;
      smokeColors[i * 3 + 2] = p.color.b;
    }
    (smokeGeometry.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
    (smokeGeometry.getAttribute('aSize') as THREE.BufferAttribute).needsUpdate = true;
    (smokeGeometry.getAttribute('aOpacity') as THREE.BufferAttribute).needsUpdate = true;
    (smokeGeometry.getAttribute('aColor') as THREE.BufferAttribute).needsUpdate = true;
  }
}

const skyUniforms = {
  uAltitude: { value: 0 },
  uSunDir: { value: sunDirection.clone() },
  uTime: { value: 0 },
};
const skyMaterial = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  vertexShader: `
    varying vec3 vDirection;
    void main() {
      vDirection = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uAltitude;
    uniform vec3 uSunDir;
    uniform float uTime;
    varying vec3 vDirection;

    void main() {
      vec3 dir = normalize(vDirection);
      float y = clamp(dir.y, -1.0, 1.0);
      float altitudeN = clamp(uAltitude / 100000.0, 0.0, 1.0);

      vec3 zenithGround = vec3(0.085, 0.285, 0.64);
      vec3 horizonGround = vec3(0.70, 0.82, 0.90);
      vec3 zenithSpace = vec3(0.001, 0.002, 0.008);
      vec3 horizonSpace = vec3(0.018, 0.035, 0.075);

      vec3 zenith = mix(zenithGround, zenithSpace, smoothstep(0.08, 0.85, altitudeN));
      vec3 horizon = mix(horizonGround, horizonSpace, smoothstep(0.03, 0.68, altitudeN));

      float grad = pow(clamp(y, 0.0, 1.0), 0.56);
      vec3 color = mix(horizon, zenith, grad);

      float haze = exp(-abs(y) * 13.0) * (1.0 - altitudeN * 0.82);
      color += vec3(0.16, 0.21, 0.25) * haze;

      float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
      color += vec3(1.0, 0.82, 0.52) * pow(sunDot, 2400.0) * 14.0;
      color += vec3(1.0, 0.58, 0.22) * pow(sunDot, 38.0) * 0.28;
      color += vec3(1.0, 0.35, 0.10) * pow(sunDot, 7.0) * 0.055;

      if (y < 0.0) {
        float below = clamp(-y * 4.8, 0.0, 1.0);
        color = mix(color, vec3(0.028, 0.055, 0.080), below);
      }

      gl_FragColor = vec4(color, 1.0);
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: true,
  toneMapped: false,
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(4_000_000, 48, 32), skyMaterial);
sky.frustumCulled = false;
sky.renderOrder = -1000;
scene.add(sky);

const starCount = 2600;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const u = Math.random() * 2 - 1;
  const theta = Math.random() * Math.PI * 2;
  const r = Math.sqrt(1 - u * u);
  const x = r * Math.cos(theta) * 3_650_000;
  const y = u * 3_650_000;
  const z = r * Math.sin(theta) * 3_650_000;
  starPositions[i * 3] = x;
  starPositions[i * 3 + 1] = y;
  starPositions[i * 3 + 2] = z;
}
const starGeometry = new THREE.BufferGeometry();
starGeometry.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starMaterial = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 2.1,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
});
const stars = new THREE.Points(starGeometry, starMaterial);
stars.frustumCulled = false;
stars.renderOrder = -900;
scene.add(stars);

const trail: { x: number; y: number; z: number }[] = [];
const trailTimes: number[] = [];

const trailMax = 12000;
const trailPositions = new Float32Array(trailMax * 3);
const trailGeometry = new THREE.BufferGeometry();
trailGeometry.setAttribute('position', new THREE.BufferAttribute(trailPositions, 3));
trailGeometry.setDrawRange(0, 0);
const trailMaterial = new THREE.LineBasicMaterial({
  color: 0xf3f7fb,
  transparent: true,
  opacity: 0.58,
  depthWrite: false,
  blending: THREE.NormalBlending,
});
const trailLine = new THREE.Line(trailGeometry, trailMaterial);
trailLine.frustumCulled = false;
trailLine.renderOrder = 8;
scene.add(trailLine);

interface RocketState {
  t: number;
  alt: number;
  vel: number;
  acc: number;
  pitch: number;
  speed: number;
}

interface RocketSimulator {
  reset: () => void;
  step: (dt: number) => void;
  state: () => RocketState;
  trail: { x: number; y: number; z: number }[];
  paused: boolean;
}

const sim = {
  t: 0,
  alt: 0,
  vel: 0,
  vx: 0,
  posX: 0,
  posZ: 0,
  acc: 0,
  pitch: 0,
  paused: false,
  chosenSpeed: null as number | null,
};

function massAt(t: number): number {
  if (t <= 0) return m0;
  if (t >= burnTime) return dryMass;
  return m0 + (dryMass - m0) * (t / burnTime);
}

function thrustAt(t: number, mass: number): number {
  if (t >= burnTime) return 0;
  const nominal = 1.3 * m0 * g0;
  const limit = 3 * mass * g0;
  return Math.min(nominal, limit);
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  const x = Math.min(1, (t - 10) / 140);
  const smooth = x * x * (3 - 2 * x);
  return 0.5 * smooth;
}

function gravityAt(alt: number): number {
  const h = Math.max(0, alt);
  const ratio = R / (R + h);
  return g0 * ratio * ratio;
}

function currentSpeed(): number {
  return Math.hypot(sim.vel, sim.vx);
}

function getPlaybackSpeed(): number {
  if (sim.chosenSpeed !== null) return sim.chosenSpeed;
  return sim.t < 10 ? 1 : 10;
}

function resetVisualState(): void {
  smokeSpawnAccumulator = 0;
  for (let i = 0; i < smokeParticles.length; i++) {
    smokeParticles[i].active = false;
    smokeOpacities[i] = 0;
    smokeSizes[i] = 0;
  }
  (smokeGeometry.getAttribute('aOpacity') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeometry.getAttribute('aSize') as THREE.BufferAttribute).needsUpdate = true;
  trailTimes.length = 0;
  trailGeometry.setDrawRange(0, 0);
  camera.position.set(54, 5.5, 96);
}

const rocketSimulator: RocketSimulator = {
  reset: () => {
    sim.t = 0;
    sim.alt = 0;
    sim.vel = 0;
    sim.vx = 0;
    sim.posX = 0;
    sim.posZ = 0;
    sim.acc = (thrustAt(0, m0) * Math.cos(0)) / m0 - gravityAt(0);
    sim.pitch = 0;
    sim.chosenSpeed = null;
    trail.length = 0;
    resetVisualState();
    rocketGroup.position.set(0, padTop, 0);
    rocketGroup.rotation.z = 0;
    rocketGroup.updateMatrixWorld(true);
  },
  step: (dt: number) => {
    if (dt > 0) {
      let remaining = dt;
      while (remaining > 0.0000001) {
        const h = Math.min(0.02, remaining);
        remaining -= h;
        sim.t += h;
        const mass = massAt(sim.t);
        const thrust = thrustAt(sim.t, mass);
        const pitch = pitchAt(sim.t);
        sim.pitch = pitch;
        const g = gravityAt(sim.alt);
        const verticalAcc = (thrust * Math.cos(pitch)) / mass - g;
        const horizontalAcc = (thrust * Math.sin(pitch)) / mass;
        sim.acc = verticalAcc;
        sim.vel += verticalAcc * h;
        sim.vx += horizontalAcc * h;
        sim.posX += sim.vx * h;
        sim.alt += sim.vel * h;
        if (sim.alt < 0) {
          sim.alt = 0;
          if (sim.vel < 0) sim.vel = 0;
        }
      }
    }
    trail.push({ x: sim.posX, y: padTop + sim.alt, z: sim.posZ });
    trailTimes.push(sim.t);
  },
  state: (): RocketState => {
    return {
      t: sim.t,
      alt: sim.alt,
      vel: sim.vel,
      acc: sim.acc,
      pitch: sim.pitch,
      speed: getPlaybackSpeed(),
    };
  },
  trail,
  paused: sim.paused,
};

const win = window as any;
win.__rocket = rocketSimulator;

const overlay = document.createElement('div');
overlay.style.position = 'fixed';
overlay.style.left = '14px';
overlay.style.top = '14px';
overlay.style.zIndex = '10';
overlay.style.padding = '10px 13px';
overlay.style.borderRadius = '9px';
overlay.style.background = 'rgba(5,10,17,0.58)';
overlay.style.border = '1px solid rgba(180,220,255,0.22)';
overlay.style.color = '#e9f4ff';
overlay.style.font = '12px/1.55 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
overlay.style.letterSpacing = '0.02em';
overlay.style.whiteSpace = 'pre';
overlay.style.pointerEvents = 'none';
overlay.style.textShadow = '0 1px 2px rgba(0,0,0,0.8)';
document.body.appendChild(overlay);

const buttonWrap = document.createElement('div');
buttonWrap.style.position = 'fixed';
buttonWrap.style.left = '14px';
buttonWrap.style.bottom = '14px';
buttonWrap.style.zIndex = '11';
buttonWrap.style.display = 'flex';
buttonWrap.style.gap = '7px';
buttonWrap.style.pointerEvents = 'auto';
document.body.appendChild(buttonWrap);

function makeSpeedButton(label: string, value: number): HTMLButtonElement {
  const button = document.createElement('button');
  button.textContent = label;
  button.style.padding = '7px 11px';
  button.style.borderRadius = '7px';
  button.style.border = '1px solid rgba(180,220,255,0.28)';
  button.style.background = 'rgba(5,10,17,0.64)';
  button.style.color = '#e9f4ff';
  button.style.font = '12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
  button.style.cursor = 'pointer';
  button.style.pointerEvents = 'auto';
  button.addEventListener('click', () => {
    sim.chosenSpeed = value;
  });
  buttonWrap.appendChild(button);
  return button;
}

makeSpeedButton('x1', 1);
makeSpeedButton('x10', 10);
makeSpeedButton('x30', 30);

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === '1') sim.chosenSpeed = 1;
  if (event.key === '2') sim.chosenSpeed = 10;
  if (event.key === '3') sim.chosenSpeed = 30;
  if (event.key === 'p' || event.key === 'P') {
    sim.paused = !sim.paused;
    rocketSimulator.paused = sim.paused;
  }
});

const composer = new EffectComposer(renderer);
const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.72, 0.55, 0.78);
composer.addPass(bloomPass);
const outputPass = new OutputPass();
composer.addPass(outputPass);

window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  (smokeMaterial.uniforms.uPixelRatio as THREE.IUniform).value = Math.min(window.devicePixelRatio || 1, 2);
});

const clock = new THREE.Clock();
const cameraLook = new THREE.Vector3(0, 32, 0);
const rocketCenterLocal = new THREE.Vector3(0, 35, 0);
const rocketCenterWorld = new THREE.Vector3();
const chaseOffset = new THREE.Vector3(55, 12, 70);
const tempCameraTarget = new THREE.Vector3();
const tempLookTarget = new THREE.Vector3();
const trailWind = new THREE.Vector3(0.45, 0.08, 0.18);

let elapsed = 0;
let firstFrame = true;

function updateTrailMesh(): void {
  const count = Math.min(trail.length, trailMax);
  const start = Math.max(0, trail.length - count);
  for (let i = 0; i < count; i++) {
    const srcIndex = start + i;
    const point = trail[srcIndex];
    const age = Math.max(0, sim.t - trailTimes[srcIndex]);
    const driftX = trailWind.x * age;
    const driftY = trailWind.y * age;
    const driftZ = trailWind.z * age;
    trailPositions[i * 3] = point.x + driftX;
    trailPositions[i * 3 + 1] = point.y + driftY;
    trailPositions[i * 3 + 2] = point.z + driftZ;
  }
  (trailGeometry.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
  trailGeometry.setDrawRange(0, count);
}

function updateEnvironment(st: RocketState): void {
  const altN = THREE.MathUtils.clamp(st.alt / 100000, 0, 1);
  fog.density = THREE.MathUtils.lerp(0.000055, 0.0000018, altN);
  fog.color.setRGB(
    THREE.MathUtils.lerp(0.72, 0.035, altN),
    THREE.MathUtils.lerp(0.82, 0.055, altN),
    THREE.MathUtils.lerp(0.88, 0.10, altN)
  );

  sky.position.copy(camera.position);
  skyUniforms.uAltitude.value = st.alt;
  skyUniforms.uTime.value = elapsed;
  skyUniforms.uSunDir.value.copy(sunDirection);

  stars.position.copy(camera.position);
  const starOpacity = THREE.MathUtils.smoothstep(st.alt, 65000, 100000);
  starMaterial.opacity = starOpacity;
  starMaterial.size = THREE.MathUtils.lerp(1.2, 2.4, starOpacity);

  farGroundMat.uniforms.uAltitude.value = st.alt;
  farGroundMat.uniforms.uSunDir.value.copy(sunDirection);
}

function updateRocketVisuals(st: RocketState, visualDt: number): void {
  rocketGroup.position.set(sim.posX, padTop + st.alt, sim.posZ);
  rocketGroup.rotation.z = -st.pitch;
  rocketGroup.updateMatrixWorld(true);

  rocketCenterWorld.copy(rocketCenterLocal).applyMatrix4(rocketGroup.matrixWorld);

  const burning = st.t < burnTime;
  flameMesh.visible = burning;
  flameCore.visible = burning;

  if (burning) {
    const altN = THREE.MathUtils.clamp(st.alt / 90000, 0, 1);
    const length = THREE.MathUtils.lerp(24, 235, altN);
    const width = THREE.MathUtils.lerp(1.0, 10.5, altN);
    flameMesh.scale.set(width, length, width);
    flameCore.scale.set(width * 0.82, Math.min(length * 0.58, 120), width * 0.82);

    const flicker = 0.88 + 0.11 * Math.sin(elapsed * 47.0) + 0.07 * Math.sin(elapsed * 93.0 + 1.7);
    flameUniforms.uTime.value = elapsed;
    flameUniforms.uAltitude.value = st.alt;
    flameUniforms.uFlicker.value = flicker;

    flameLight.intensity = 52000 * flicker;
    flameCoreLight.intensity = 23000 * flicker;
    trenchGlow.intensity = st.alt < 180 ? 4200 * flicker : 0;
  } else {
    flameLight.intensity = 0;
    flameCoreLight.intensity = 0;
    trenchGlow.intensity = 0;
  }

  if (visualDt > 0) {
    if (st.t > 0 && st.t < 28) {
      smokeSpawnAccumulator += visualDt * 18;
      let toSpawn = Math.floor(smokeSpawnAccumulator);
      if (toSpawn > 10) toSpawn = 10;
      smokeSpawnAccumulator -= toSpawn;
      for (let i = 0; i < toSpawn; i++) spawnSmokeParticle();
    }
    updateSmoke(visualDt);
  }
}

function updateCamera(st: RocketState, realDt: number): void {
  rocketCenterWorld.copy(rocketCenterLocal).applyMatrix4(rocketGroup.matrixWorld);

  const chaseAmount = THREE.MathUtils.smoothstep(st.alt, 55, 170);
  const lowTarget = new THREE.Vector3(54, 5.5, 96);
  const chaseTarget = rocketCenterWorld.clone().add(chaseOffset);
  tempCameraTarget.copy(lowTarget).lerp(chaseTarget, chaseAmount);

  const followRate = THREE.MathUtils.lerp(2.2, 30.0, chaseAmount);
  const k = 1 - Math.exp(-followRate * Math.max(0.001, realDt));
  camera.position.lerp(tempCameraTarget, k);

  tempLookTarget.copy(rocketCenterWorld);
  const lookRate = THREE.MathUtils.lerp(3.5, 18.0, chaseAmount);
  const lk = 1 - Math.exp(-lookRate * Math.max(0.001, realDt));
  cameraLook.lerp(tempLookTarget, lk);
  camera.lookAt(cameraLook);
}

function formatT(t: number): string {
  const minutes = Math.floor(t / 60);
  const seconds = t - minutes * 60;
  return `${minutes.toString().padStart(2, '0')}:${seconds.toFixed(1).padStart(4, '0')}`;
}

function updateOverlay(st: RocketState): void {
  const totalSpeed = currentSpeed();
  const altKm = st.alt / 1000;
  overlay.textContent =
    `SPEED  x${st.speed}\n` +
    `T+     ${formatT(st.t)}\n` +
    `ALT    ${altKm.toFixed(altKm < 10 ? 2 : 1)} km\n` +
    `VEL    ${totalSpeed.toFixed(1)} m/s\n` +
    `PITCH  ${(st.pitch * 180 / Math.PI).toFixed(1)}°`;
}

renderer.setAnimationLoop(() => {
  const realDt = Math.min(clock.getDelta(), 1 / 30);
  elapsed += realDt;

  const preState = rocketSimulator.state();
  const playbackSpeed = preState.speed;
  if (!rocketSimulator.paused) {
    rocketSimulator.step(realDt * playbackSpeed);
  }

  const st = rocketSimulator.state();
  const visualDt = rocketSimulator.paused ? 0 : realDt * playbackSpeed;

  updateRocketVisuals(st, visualDt);
  updateEnvironment(st);
  updateTrailMesh();
  updateCamera(st, realDt);
  updateOverlay(st);

  composer.render();

  if (firstFrame) {
    firstFrame = false;
    win.__ready = true;
  }
});

win.__scene = scene;
win.__camera = camera;
win.__renderer = renderer;

rocketSimulator.reset();
win.__rocket = rocketSimulator;
```