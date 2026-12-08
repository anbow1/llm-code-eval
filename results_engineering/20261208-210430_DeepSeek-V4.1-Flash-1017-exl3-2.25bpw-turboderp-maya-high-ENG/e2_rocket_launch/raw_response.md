```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

const G0 = 9.81;
const EARTH_R = 6_371_000;
const M0 = 550_000;
const DRY_MASS = 220_000;
const BURN_TIME = 200;
const BASE_THRUST = 1.3 * M0 * G0;
const PAD_TOP = 1.0;
const TOWER_HEIGHT = 85;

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

class RocketSim {
  public trail: TrailPoint[] = [];
  public paused = false;
  public x = 0;
  public alt = 0;
  public onReset?: () => void;

  private t = 0;
  private vx = 0;
  private vy = 0;
  private speedChoice: number | null = null;

  public reset(): void {
    this.t = 0;
    this.alt = 0;
    this.x = 0;
    this.vx = 0;
    this.vy = 0;
    this.trail.length = 0;
    this.speedChoice = null;
    this.onReset?.();
  }

  public setSpeed(speed: number): void {
    if (speed > 0) {
      this.speedChoice = speed;
    }
  }

  public step(dt: number): void {
    const total = Math.max(0, dt);
    let remaining = total;

    while (remaining > 1e-9) {
      const h = Math.min(remaining, 0.02);
      this.integrate(h);
      remaining -= h;
    }

    this.trail.push({ x: this.x, y: PAD_TOP + this.alt, z: 0 });
  }

  public state(): RocketState {
    return {
      t: this.t,
      alt: this.alt,
      vel: Math.hypot(this.vx, this.vy),
      acc: this.netVerticalAcceleration(),
      pitch: this.pitchAt(this.t),
      speed: this.currentSpeed(),
    };
  }

  private integrate(h: number): void {
    const mass = this.massAt(this.t);
    const thrust = this.thrustAt(this.t, mass);
    const pitch = this.pitchAt(this.t);
    const g = this.gravityAt(this.alt);

    const ay = (thrust * Math.cos(pitch)) / mass - g;
    const ax = (thrust * Math.sin(pitch)) / mass;

    this.vx += ax * h;
    this.vy += ay * h;

    this.x += this.vx * h;
    this.alt += this.vy * h;

    if (this.alt < 0) {
      this.alt = 0;
      this.vy = Math.max(this.vy, 0);
    }

    this.t += h;
  }

  private massAt(t: number): number {
    if (t >= BURN_TIME) {
      return DRY_MASS;
    }
    return M0 + (DRY_MASS - M0) * (t / BURN_TIME);
  }

  private thrustAt(t: number, mass: number): number {
    if (t >= BURN_TIME) {
      return 0;
    }
    return Math.min(BASE_THRUST, 3 * mass * G0);
  }

  private pitchAt(t: number): number {
    if (t <= 10) {
      return 0;
    }
    const s = Math.min(1, Math.max(0, (t - 10) / 140));
    return 0.5 * s * s * (3 - 2 * s);
  }

  private gravityAt(h: number): number {
    const altitude = Math.max(0, h);
    const ratio = EARTH_R / (EARTH_R + altitude);
    return G0 * ratio * ratio;
  }

  private netVerticalAcceleration(): number {
    const mass = this.massAt(this.t);
    const thrust = this.thrustAt(this.t, mass);
    const pitch = this.pitchAt(this.t);
    return (thrust * Math.cos(pitch)) / mass - this.gravityAt(this.alt);
  }

  private currentSpeed(): number {
    if (this.speedChoice !== null) {
      return this.speedChoice;
    }
    return this.t < 10 ? 1 : 10;
  }
}

const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);

const fog = new THREE.FogExp2(0xc7dceb, 0.00012);
scene.fog = fog;

const camera = new THREE.PerspectiveCamera(
  60,
  window.innerWidth / window.innerHeight,
  0.1,
  50_000_000
);

camera.position.set(30, 4, 60);
camera.lookAt(0, PAD_TOP + 35, 0);

const composer = new EffectComposer(renderer);
const renderPass = new RenderPass(scene, camera);
const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  1.1,
  0.75,
  0.6
);
composer.addPass(renderPass);
composer.addPass(bloomPass);

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

function createCanvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
  repeatX: number,
  repeatY: number
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  if (!ctx) {
    throw new Error('2D canvas context unavailable');
  }
  draw(ctx, width, height);

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(repeatX, repeatY);
  texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  return texture;
}

function drawGround(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.fillStyle = '#465d34';
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 9000; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = 0.4 + Math.random() * 2.8;
    const shade = Math.random();
    if (shade < 0.35) {
      ctx.fillStyle = 'rgba(37,58,28,0.45)';
    } else if (shade < 0.7) {
      ctx.fillStyle = 'rgba(92,112,58,0.35)';
    } else {
      ctx.fillStyle = 'rgba(126,112,72,0.23)';
    }
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  for (let i = 0; i < 260; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = 3 + Math.random() * 14;
    ctx.fillStyle = Math.random() < 0.5 ? 'rgba(57,76,40,0.2)' : 'rgba(121,105,68,0.16)';
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawConcrete(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.fillStyle = '#a9aaa4';
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 6500; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = 0.4 + Math.random() * 2.4;
    const v = 130 + Math.floor(Math.random() * 70);
    ctx.fillStyle = `rgba(${v},${v},${v - 6},0.28)`;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.strokeStyle = 'rgba(62,62,60,0.45)';
  ctx.lineWidth = 1.2;
  for (let i = 0; i < 18; i++) {
    ctx.beginPath();
    let x = Math.random() * w;
    let y = Math.random() * h;
    ctx.moveTo(x, y);
    for (let j = 0; j < 5; j++) {
      x += (Math.random() - 0.5) * 80;
      y += (Math.random() - 0.5) * 50;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }

  for (let i = 0; i < 110; i++) {
    ctx.fillStyle = Math.random() < 0.5 ? 'rgba(75,75,72,0.16)' : 'rgba(190,190,182,0.2)';
    ctx.fillRect(Math.random() * w, Math.random() * h, 2 + Math.random() * 10, 2 + Math.random() * 10);
  }
}

function drawOcean(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  const grad = ctx.createLinearGradient(0, 0, 0, h);
  grad.addColorStop(0, '#286b8d');
  grad.addColorStop(0.5, '#1b557c');
  grad.addColorStop(1, '#123d5e');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, w, h);

  ctx.strokeStyle = 'rgba(190,220,235,0.24)';
  for (let i = 0; i < 700; i++) {
    ctx.lineWidth = 0.6 + Math.random() * 1.4;
    const y = Math.random() * h;
    const x = Math.random() * w;
    const len = 12 + Math.random() * 80;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.quadraticCurveTo(x + len * 0.5, y - 3 - Math.random() * 5, x + len, y);
    ctx.stroke();
  }
}

function drawEarth(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.fillStyle = '#173f62';
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 42; i++) {
    const cx = Math.random() * w;
    const cy = h * (0.18 + Math.random() * 0.68);
    const radius = 18 + Math.random() * 150;
    ctx.fillStyle = Math.random() < 0.65
      ? `rgba(${45 + Math.floor(Math.random() * 45)},${70 + Math.floor(Math.random() * 60)},${32 + Math.floor(Math.random() * 35)},0.9)`
      : `rgba(${120 + Math.floor(Math.random() * 35)},${100 + Math.floor(Math.random() * 40)},${55 + Math.floor(Math.random() * 30)},0.8)`;
    ctx.beginPath();
    ctx.ellipse(cx, cy, radius, radius * (0.25 + Math.random() * 0.75), Math.random(), 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.fillStyle = 'rgba(225,235,245,0.28)';
  for (let i = 0; i < 35; i++) {
    ctx.beginPath();
    ctx.arc(Math.random() * w, Math.random() * h, 20 + Math.random() * 120, 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawBodyMarkings(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.fillStyle = '#f4f4ef';
  ctx.fillRect(0, 0, w, h);

  const fx = 120;
  const fy = 110;
  const fw = 230;
  const fh = 130;

  ctx.fillStyle = '#b22234';
  ctx.fillRect(fx, fy, fw, fh);

  ctx.fillStyle = '#ffffff';
  for (let i = 1; i < 7; i += 2) {
    ctx.fillRect(fx, fy + i * (fh / 7), fw, fh / 7);
  }

  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(fx, fy, fw * 0.42, fh * 0.54);

  ctx.fillStyle = '#ffffff';
  for (let row = 0; row < 5; row++) {
    for (let col = 0; col < 6; col++) {
      const sx = fx + 12 + col * 17;
      const sy = fy + 10 + row * 13;
      ctx.beginPath();
      ctx.arc(sx, sy, 3.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  ctx.fillStyle = '#1b1b1b';
  ctx.font = 'bold 90px Arial, sans-serif';
  ctx.fillText('SPACEX', 70, 420);

  ctx.font = 'bold 50px Arial, sans-serif';
  ctx.fillText('FALCON 9', 70, 500);

  ctx.font = 'bold 36px Arial, sans-serif';
  ctx.fillText('USA', 70, 560);

  ctx.strokeStyle = 'rgba(0,0,0,0.35)';
  ctx.lineWidth = 5;
  ctx.strokeRect(52, 80, 500, 520);
}

const groundTexture = createCanvasTexture(512, 512, drawGround, 12, 6);
const concreteTexture = createCanvasTexture(512, 512, drawConcrete, 4, 4);
const oceanTexture = createCanvasTexture(512, 512, drawOcean, 12, 6);
const earthTexture = createCanvasTexture(1024, 512, drawEarth, 1, 1);
const bodyTexture = createCanvasTexture(1024, 1024, drawBodyMarkings, 1, 1);

function createCurvedSurface(
  width: number,
  depth: number,
  centerX: number,
  centerZ: number,
  baseY: number,
  material: THREE.Material,
  segX: number,
  segZ: number
): THREE.Mesh {
  const geometry = new THREE.PlaneGeometry(width, depth, segX, segZ);
  geometry.rotateX(-Math.PI / 2);

  const positions = geometry.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < positions.count; i++) {
    const xLocal = positions.getX(i);
    const zLocal = positions.getZ(i);
    const x = xLocal + centerX;
    const z = zLocal + centerZ;
    const y = baseY - (x * x + z * z) / (2 * EARTH_R);
    positions.setX(i, x);
    positions.setZ(i, z);
    positions.setY(i, y);
  }
  positions.needsUpdate = true;
  geometry.computeVertexNormals();

  const mesh = new THREE.Mesh(geometry, material);
  mesh.receiveShadow = true;
  return mesh;
}

const groundMaterial = new THREE.MeshStandardMaterial({
  map: groundTexture,
  roughness: 0.96,
  metalness: 0.0,
});

const oceanMaterial = new THREE.MeshStandardMaterial({
  map: oceanTexture,
  roughness: 0.18,
  metalness: 0.22,
  color: 0x9fc6d8,
});

const beachMaterial = new THREE.MeshStandardMaterial({
  color: 0xb9a77e,
  roughness: 0.95,
  metalness: 0.0,
});

const concreteMaterial = new THREE.MeshStandardMaterial({
  map: concreteTexture,
  roughness: 0.82,
  metalness: 0.05,
});

const earthMaterial = new THREE.MeshStandardMaterial({
  map: earthTexture,
  roughness: 0.9,
  metalness: 0.0,
});

const land = createCurvedSurface(12000, 6000, 0, 2900, -0.5, groundMaterial, 48, 24);
scene.add(land);

const ocean = createCurvedSurface(20000, 5000, 0, -2600, -0.7, oceanMaterial, 48, 20);
scene.add(ocean);

const beach = createCurvedSurface(12000, 80, 0, -100, -0.48, beachMaterial, 24, 2);
scene.add(beach);

const earthSphere = new THREE.Mesh(
  new THREE.SphereGeometry(EARTH_R, 64, 32),
  earthMaterial
);
earthSphere.position.set(0, -(EARTH_R + 2), 0);
scene.add(earthSphere);

const roadMaterial = new THREE.MeshStandardMaterial({
  color: 0x2f3234,
  roughness: 0.95,
  metalness: 0.02,
});

const road1 = createCurvedSurface(12, 3200, -80, 1700, -0.49, roadMaterial, 2, 32);
scene.add(road1);

const road2 = createCurvedSurface(3200, 12, 0, 300, -0.49, roadMaterial, 32, 2);
scene.add(road2);

function addBuilding(
  x: number,
  z: number,
  width: number,
  depth: number,
  height: number,
  color: number
): void {
  const material = new THREE.MeshStandardMaterial({
    color,
    roughness: 0.88,
    metalness: 0.03,
  });
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(width, height, depth), material);
  const groundY = -0.5 - (x * x + z * z) / (2 * EARTH_R);
  mesh.position.set(x, groundY + height / 2, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);
}

addBuilding(-150, 240, 22, 14, 8, 0xc9c7bb);
addBuilding(-120, 310, 18, 20, 6, 0xb8b6aa);
addBuilding(-210, 380, 30, 12, 7, 0xd1cfc1);
addBuilding(170, 220, 20, 16, 9, 0xb4b2a6);
addBuilding(220, 360, 28, 24, 5, 0xc6c4b6);
addBuilding(-260, 180, 14, 12, 4, 0xa9a79b);
addBuilding(140, 470, 34, 18, 6, 0xbcb9aa);

const bushGeometry = new THREE.IcosahedronGeometry(1, 0);
const bushMaterial = new THREE.MeshStandardMaterial({
  color: 0x394d28,
  roughness: 0.95,
  metalness: 0.0,
});
const bushCount = 420;
const bushes = new THREE.InstancedMesh(bushGeometry, bushMaterial, bushCount);
bushes.castShadow = true;
bushes.receiveShadow = true;

const dummy = new THREE.Object3D();
let placed = 0;
while (placed < bushCount) {
  const x = (Math.random() - 0.5) * 10500;
  const z = -80 + Math.random() * 5600;
  if (z < -100 || z > 5900) {
    continue;
  }
  if (Math.abs(x) < 130 && Math.abs(z) < 130) {
    continue;
  }
  const groundY = -0.5 - (x * x + z * z) / (2 * EARTH_R);
  const sx = 1.3 + Math.random() * 3.2;
  const sy = 0.55 + Math.random() * 1.2;
  const sz = 1.3 + Math.random() * 3.2;
  dummy.position.set(x, groundY + sy * 0.5, z);
  dummy.scale.set(sx, sy, sz);
  dummy.rotation.y = Math.random() * Math.PI * 2;
  dummy.updateMatrix();
  bushes.setMatrixAt(placed, dummy.matrix);
  placed++;
}
bushes.count = placed;
bushes.instanceMatrix.needsUpdate = true;
scene.add(bushes);

const pad = new THREE.Mesh(new THREE.BoxGeometry(60, 1.5, 60), concreteMaterial);
pad.position.set(0, 0.25, 0);
pad.castShadow = true;
pad.receiveShadow = true;
scene.add(pad);

const trenchMaterial = new THREE.MeshStandardMaterial({
  color: 0x171717,
  roughness: 0.98,
  metalness: 0.0,
});

const trench = new THREE.Mesh(new THREE.PlaneGeometry(42, 8), trenchMaterial);
trench.rotation.x = -Math.PI / 2;
trench.position.set(0, PAD_TOP + 0.02, -7);
trench.receiveShadow = true;
scene.add(trench);

const flameHole = new THREE.Mesh(new THREE.CircleGeometry(3.4, 32), trenchMaterial);
flameHole.rotation.x = -Math.PI / 2;
flameHole.position.set(0, PAD_TOP + 0.03, 0);
scene.add(flameHole);

const trenchWallMaterial = new THREE.MeshStandardMaterial({
  color: 0x8f8f88,
  roughness: 0.9,
  metalness: 0.02,
});

const trenchWall1 = new THREE.Mesh(new THREE.BoxGeometry(42, 0.9, 1.1), trenchWallMaterial);
trenchWall1.position.set(0, PAD_TOP + 0.45, -11.2);
trenchWall1.castShadow = true;
trenchWall1.receiveShadow = true;
scene.add(trenchWall1);

const trenchWall2 = new THREE.Mesh(new THREE.BoxGeometry(42, 0.9, 1.1), trenchWallMaterial);
trenchWall2.position.set(0, PAD_TOP + 0.45, -2.8);
trenchWall2.castShadow = true;
trenchWall2.receiveShadow = true;
scene.add(trenchWall2);

const sunPosition = new THREE.Vector3(700, 900, 500);
const sunDirection = sunPosition.clone().normalize();

const sun = new THREE.DirectionalLight(0xfff2df, 3.2);
sun.position.copy(sunPosition);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 100;
sun.shadow.camera.far = 2500;
sun.shadow.camera.left = -160;
sun.shadow.camera.right = 160;
sun.shadow.camera.top = 160;
sun.shadow.camera.bottom = -160;
sun.shadow.bias = -0.0001;
sun.shadow.normalBias = 0.02;
sun.target.position.set(0, PAD_TOP, 0);
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0x9fc8ff, 0x304224, 0.6);
scene.add(hemi);

const ambient = new THREE.AmbientLight(0xffffff, 0.12);
scene.add(ambient);

const flameLight = new THREE.PointLight(0xff9a3c, 0, 800, 2);
flameLight.position.set(0, PAD_TOP, 0);
scene.add(flameLight);

const beamMaterial = new THREE.MeshStandardMaterial({
  color: 0x555c61,
  roughness: 0.55,
  metalness: 0.72,
});

const unitBeamGeometry = new THREE.BoxGeometry(1, 1, 1);

function addBeam(
  parent: THREE.Group,
  a: THREE.Vector3,
  b: THREE.Vector3,
  thickness: number,
  material: THREE.Material
): void {
  const direction = b.clone().sub(a);
  const length = direction.length();
  if (length <= 0.001) {
    return;
  }

  const beam = new THREE.Mesh(unitBeamGeometry, material);
  beam.position.copy(a).add(b).multiplyScalar(0.5);
  beam.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), direction.normalize());
  beam.scale.set(thickness, length, thickness);
  beam.castShadow = true;
  beam.receiveShadow = true;
  parent.add(beam);
}

function createLatticeTower(
  height: number,
  width: number,
  levelStep: number,
  thickness: number
): THREE.Group {
  const group = new THREE.Group();
  const corners: Array<[number, number]> = [
    [-width / 2, -width / 2],
    [width / 2, -width / 2],
    [width / 2, width / 2],
    [-width / 2, width / 2],
  ];

  for (const corner of corners) {
    addBeam(
      group,
      new THREE.Vector3(corner[0], 0, corner[1]),
      new THREE.Vector3(corner[0], height, corner[1]),
      thickness,
      beamMaterial
    );
  }

  let level = 0;
  while (level <= height) {
    for (let i = 0; i < 4; i++) {
      const a = new THREE.Vector3(corners[i][0], level, corners[i][1]);
      const b = new THREE.Vector3(corners[(i + 1) % 4][0], level, corners[(i + 1) % 4][1]);
      addBeam(group, a, b, thickness * 0.72, beamMaterial);

      const nextLevel = Math.min(height, level + levelStep);
      if (nextLevel > level) {
        const c = new THREE.Vector3(
          corners[(i + 1) % 4][0],
          nextLevel,
          corners[(i + 1) % 4][1]
        );
        addBeam(group, a, c, thickness * 0.62, beamMaterial);
      }
    }
    level += levelStep;
  }

  return group;
}

const launchTower = createLatticeTower(85, 7, 6, 0.22);
launchTower.position.set(9, PAD_TOP, 8);
scene.add(launchTower);

addBeam(
  launchTower,
  new THREE.Vector3(0, 80, 0),
  new THREE.Vector3(-5.5, 80, -7.5),
  0.16,
  beamMaterial
);

const mastPositions: Array<[number, number]> = [
  [55, 50],
  [-55, 52],
  [52, -48],
];

for (const pos of mastPositions) {
  const mast = createLatticeTower(55, 3.5, 8, 0.16);
  const groundY = -0.5 - (pos[0] * pos[0] + pos[1] * pos[1]) / (2 * EARTH_R);
  mast.position.set(pos[0], groundY, pos[1]);
  scene.add(mast);
}

const whiteMaterial = new THREE.MeshStandardMaterial({
  color: 0xf2f2ee,
  roughness: 0.38,
  metalness: 0.08,
});

const bodyMaterial = new THREE.MeshStandardMaterial({
  map: bodyTexture,
  roughness: 0.38,
  metalness: 0.08,
});

const darkMaterial = new THREE.MeshStandardMaterial({
  color: 0x2d2e31,
  roughness: 0.48,
  metalness: 0.62,
});

const engineMaterial = new THREE.MeshStandardMaterial({
  color: 0x3b3b3d,
  roughness: 0.42,
  metalness: 0.8,
});

function addCylinder(
  group: THREE.Group,
  radiusTop: number,
  radiusBottom: number,
  height: number,
  yBottom: number,
  material: THREE.Material,
  segments: number,
  openEnded: boolean
): THREE.Mesh {
  const geometry = new THREE.CylinderGeometry(
    radiusTop,
    radiusBottom,
    height,
    segments,
    1,
    openEnded
  );
  const mesh = new THREE.Mesh(geometry, material);
  mesh.position.y = yBottom + height / 2;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  group.add(mesh);
  return mesh;
}

const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, PAD_TOP, 0);
scene.add(rocketGroup);

addCylinder(rocketGroup, 1.85, 1.85, 3.0, 1.2, engineMaterial, 32, false);
addCylinder(rocketGroup, 1.85, 1.85, 42.0, 4.2, bodyMaterial, 32, false);
addCylinder(rocketGroup, 1.88, 1.88, 1.0, 42.8, darkMaterial, 32, false);
addCylinder(rocketGroup, 1.87, 1.87, 3.0, 46.2, darkMaterial, 32, false);
addCylinder(rocketGroup, 1.85, 1.85, 14.0, 49.2, whiteMaterial, 32, false);
addCylinder(rocketGroup, 1.85, 1.85, 3.0, 63.2, whiteMaterial, 32, false);

const nose = new THREE.Mesh(new THREE.ConeGeometry(1.85, 3.8, 32), whiteMaterial);
nose.position.y = 66.2 + 1.9;
nose.castShadow = true;
nose.receiveShadow = true;
rocketGroup.add(nose);

const nozzleGeometry = new THREE.CylinderGeometry(0.25, 0.55, 1.2, 12, 1, true);

for (let i = 0; i < 8; i++) {
  const angle = (i / 8) * Math.PI * 2;
  const nozzle = new THREE.Mesh(nozzleGeometry, engineMaterial);
  nozzle.position.set(Math.cos(angle) * 1.02, 0.6, Math.sin(angle) * 1.02);
  nozzle.castShadow = true;
  nozzle.receiveShadow = true;
  rocketGroup.add(nozzle);
}

const centerNozzle = new THREE.Mesh(nozzleGeometry, engineMaterial);
centerNozzle.position.set(0, 0.6, 0);
centerNozzle.castShadow = true;
centerNozzle.receiveShadow = true;
rocketGroup.add(centerNozzle);

const plumeGroup = new THREE.Group();
rocketGroup.add(plumeGroup);

function createFlameMaterial(nearColor: number, farColor: number): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0 },
      uIntensity: { value: 1 },
      uColorA: { value: new THREE.Color(nearColor) },
      uColorB: { value: new THREE.Color(farColor) },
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
      uniform vec3 uColorA;
      uniform vec3 uColorB;
      varying vec2 vUv;
      void main() {
        float t = clamp(vUv.y, 0.0, 1.0);
        vec3 col = mix(uColorB, uColorA, t);
        float flick = 0.75 + 0.25 * sin(uTime * 37.0 + vUv.y * 20.0);
        float alpha = uIntensity * flick * (0.22 + 0.78 * t);
        gl_FragColor = vec4(col * (1.15 + t * 0.75), alpha);
      }
    `,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
  });
}

const flameMaterials: THREE.ShaderMaterial[] = [];

function addPlumeCylinder(
  parent: THREE.Group,
  radiusTop: number,
  radiusBottom: number,
  height: number,
  material: THREE.ShaderMaterial
): void {
  const geometry = new THREE.CylinderGeometry(radiusTop, radiusBottom, height, 24, 1, true);
  const mesh = new THREE.Mesh(geometry, material);
  mesh.position.y = -height / 2;
  parent.add(mesh);
}

const outerFlameMaterial = createFlameMaterial(0xffdd88, 0xd83c00);
flameMaterials.push(outerFlameMaterial);
addPlumeCylinder(plumeGroup, 0.7, 3.2, 26, outerFlameMaterial);

const coreFlameMaterial = createFlameMaterial(0xffffff, 0xff8b20);
flameMaterials.push(coreFlameMaterial);
addPlumeCylinder(plumeGroup, 0.35, 1.25, 14, coreFlameMaterial);

const innerFlameMaterial = createFlameMaterial(0xffffff, 0xffd36a);
flameMaterials.push(innerFlameMaterial);
addPlumeCylinder(plumeGroup, 0.2, 0.62, 7, innerFlameMaterial);

const diamondMaterial = new THREE.MeshBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.9,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
});

const machDiamonds: THREE.Mesh[] = [];
for (let i = 0; i < 5; i++) {
  const diamond = new THREE.Mesh(new THREE.SphereGeometry(0.32, 8, 8), diamondMaterial);
  diamond.position.y = -2.2 - i * 2.1;
  diamond.scale.set(1 + i * 0.1, 0.45, 1 + i * 0.1);
  plumeGroup.add(diamond);
  machDiamonds.push(diamond);
}

class SmokeCloud {
  public points: THREE.Points;
  private readonly count = 4200;
  private positions: Float32Array;
  private velocities: Float32Array;
  private ages: Float32Array;
  private lifetimes: Float32Array;
  private baseSizes: Float32Array;
  private sizes: Float32Array;
  private baseAlphas: Float32Array;
  private alphas: Float32Array;
  private nextIndex = 0;
  private spawnAccumulator = 0;
  private geometry: THREE.BufferGeometry;
  private positionAttr: THREE.BufferAttribute;
  private sizeAttr: THREE.BufferAttribute;
  private alphaAttr: THREE.BufferAttribute;

  constructor() {
    this.positions = new Float32Array(this.count * 3);
    this.velocities = new Float32Array(this.count * 3);
    this.ages = new Float32Array(this.count);
    this.lifetimes = new Float32Array(this.count);
    this.baseSizes = new Float32Array(this.count);
    this.sizes = new Float32Array(this.count);
    this.baseAlphas = new Float32Array(this.count);
    this.alphas = new Float32Array(this.count);

    this.geometry = new THREE.BufferGeometry();
    this.positionAttr = new THREE.BufferAttribute(this.positions, 3);
    this.positionAttr.setUsage(THREE.DynamicDrawUsage);
    this.sizeAttr = new THREE.BufferAttribute(this.sizes, 1);
    this.sizeAttr.setUsage(THREE.DynamicDrawUsage);
    this.alphaAttr = new THREE.BufferAttribute(this.alphas, 1);
    this.alphaAttr.setUsage(THREE.DynamicDrawUsage);

    this.geometry.setAttribute('position', this.positionAttr);
    this.geometry.setAttribute('aSize', this.sizeAttr);
    this.geometry.setAttribute('aAlpha', this.alphaAttr);

    const material = new THREE.ShaderMaterial({
      uniforms: {
        uColor: { value: new THREE.Color(0xe9eef3) },
      },
      vertexShader: `
        attribute float aSize;
        attribute float aAlpha;
        varying float vAlpha;
        void main() {
          vAlpha = aAlpha;
          vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
          gl_PointSize = clamp(aSize * (320.0 / max(1.0, -mvPosition.z)), 1.0, 180.0);
          gl_Position = projectionMatrix * mvPosition;
        }
      `,
      fragmentShader: `
        uniform vec3 uColor;
        varying float vAlpha;
        void main() {
          vec2 p = gl_PointCoord - vec2(0.5);
          float d = length(p);
          float alpha = smoothstep(0.5, 0.05, d) * vAlpha;
          gl_FragColor = vec4(uColor, alpha);
        }
      `,
      transparent: true,
      depthWrite: false,
      depthTest: true,
      blending: THREE.NormalBlending,
    });

    this.points = new THREE.Points(this.geometry, material);
    this.points.frustumCulled = false;
    this.points.renderOrder = 2;
  }

  public reset(): void {
    this.nextIndex = 0;
    this.spawnAccumulator = 0;
    for (let i = 0; i < this.count; i++) {
      this.positions[i * 3] = 0;
      this.positions[i * 3 + 1] = 0;
      this.positions[i * 3 + 2] = 0;
      this.velocities[i * 3] = 0;
      this.velocities[i * 3 + 1] = 0;
      this.velocities[i * 3 + 2] = 0;
      this.ages[i] = 0;
      this.lifetimes[i] = 0;
      this.baseSizes[i] = 0;
      this.sizes[i] = 0;
      this.baseAlphas[i] = 0;
      this.alphas[i] = 0;
    }
    this.positionAttr.needsUpdate = true;
    this.sizeAttr.needsUpdate = true;
    this.alphaAttr.needsUpdate = true;
  }

  private spawn(): void {
    const index = this.nextIndex % this.count;
    this.nextIndex++;

    const side = Math.random() < 0.5 ? -1 : 1;
    const x = (Math.random() - 0.5) * 38;
    const y = PAD_TOP + 0.35 + Math.random() * 2.0;
    const z = -7 + (Math.random() - 0.5) * 7;

    this.positions[index * 3] = x;
    this.positions[index * 3 + 1] = y;
    this.positions[index * 3 + 2] = z;

    this.velocities[index * 3] = side * (7 + Math.random() * 16) + (Math.random() - 0.5) * 5;
    this.velocities[index * 3 + 1] = 0.4 + Math.random() * 2.6;
    this.velocities[index * 3 + 2] = (Math.random() - 0.5) * 8;

    this.ages[index] = 0;
    this.lifetimes[index] = 10 + Math.random() * 26;
    this.baseSizes[index] = 2.5 + Math.random() * 5.5;
    this.sizes[index] = this.baseSizes[index];
    this.baseAlphas[index] = 0.55 + Math.random() * 0.35;
    this.alphas[index] = 0;
  }

  public update(dt: number, simTime: number, burning: boolean): void {
    if (burning && simTime < 35 && dt > 0) {
      this.spawnAccumulator += dt * 110;
      let spawnCount = Math.floor(this.spawnAccumulator);
      this.spawnAccumulator -= spawnCount;
      spawnCount = Math.min(spawnCount, 80);
      for (let i = 0; i < spawnCount; i++) {
        this.spawn();
      }
    }

    for (let i = 0; i < this.count; i++) {
      const age = this.ages[i];
      const life = this.lifetimes[i];

      if (life <= 0 || age >= life) {
        this.alphas[i] = 0;
        continue;
      }

      const newAge = age + dt;
      this.ages[i] = newAge;

      const drag = Math.exp(-0.9 * dt);
      this.velocities[i * 3] *= drag;
      this.velocities[i * 3 + 2] *= drag;
      this.velocities[i * 3 + 1] += (2.1 + newAge * 0.13) * dt;

      this.positions[i * 3] += this.velocities[i * 3] * dt;
      this.positions[i * 3 + 1] += this.velocities[i * 3 + 1] * dt;
      this.positions[i * 3 + 2] += this.velocities[i * 3 + 2] * dt;

      if (this.positions[i * 3 + 1] < -0.3) {
        this.positions[i * 3 + 1] = -0.3;
        this.velocities[i * 3 + 1] = Math.max(this.velocities[i * 3 + 1], 0.2);
      }

      this.sizes[i] = this.baseSizes[i] * (1 + newAge * 0.24);

      const fadeIn = Math.min(1, newAge / 1.4);
      const fadeOut = Math.max(0, 1 - newAge / life);
      this.alphas[i] = this.baseAlphas[i] * fadeIn * fadeOut * 0.7;
    }

    this.positionAttr.needsUpdate = true;
    this.sizeAttr.needsUpdate = true;
    this.alphaAttr.needsUpdate = true;
  }
}

const smoke = new SmokeCloud();
scene.add(smoke.points);

const MAX_TRAIL_POINTS = 30000;
const trailPositions = new Float32Array(MAX_TRAIL_POINTS * 3);
const trailGeometry = new THREE.BufferGeometry();
const trailPositionAttr = new THREE.BufferAttribute(trailPositions, 3);
trailPositionAttr.setUsage(THREE.DynamicDrawUsage);
trailGeometry.setAttribute('position', trailPositionAttr);
trailGeometry.setDrawRange(0, 0);

const trailMaterial = new THREE.LineBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.34,
  depthWrite: false,
  fog: false,
});

const trailLine = new THREE.Line(trailGeometry, trailMaterial);
trailLine.frustumCulled = false;
trailLine.visible = false;
scene.add(trailLine);

const skyMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uAltitude: { value: 0 },
    uSunDirection: { value: sunDirection.clone() },
  },
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vec4 worldPosition = modelMatrix * vec4(position, 1.0);
      vDir = normalize(worldPosition.xyz - cameraPosition);
      gl_Position = projectionMatrix * viewMatrix * worldPosition;
    }
  `,
  fragmentShader: `
    uniform float uAltitude;
    uniform vec3 uSunDirection;
    varying vec3 vDir;

    void main() {
      vec3 dir = normalize(vDir);
      float up = clamp(dir.y, -1.0, 1.0);

      vec3 horizon = vec3(0.68, 0.79, 0.92);
      vec3 zenith = vec3(0.07, 0.23, 0.60);
      float t = clamp(pow(max(up, 0.0), 0.55), 0.0, 1.0);
      vec3 sky = mix(horizon, zenith, t);

      sky += vec3(0.25, 0.30, 0.34) * pow(clamp(1.0 - abs(up), 0.0, 1.0), 8.0) * 0.45;

      float sun = max(dot(dir, normalize(uSunDirection)), 0.0);
      sky += vec3(1.0, 0.82, 0.48) * pow(sun, 128.0) * 1.8;
      sky += vec3(1.0, 0.50, 0.18) * pow(sun, 12.0) * 0.12;

      float spaceFade = smoothstep(20000.0, 100000.0, uAltitude);
      vec3 space = vec3(0.0015, 0.0025, 0.006);
      sky = mix(sky, space, spaceFade);

      float ring = smoothstep(0.18, 0.0, abs(up)) * smoothstep(30000.0, 100000.0, uAltitude);
      sky += vec3(0.05, 0.12, 0.28) * ring;

      gl_FragColor = vec4(sky, 1.0);
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: true,
  transparent: false,
});

const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(20_000_000, 32, 16), skyMaterial);
skyMesh.frustumCulled = false;
skyMesh.renderOrder = -1000;
scene.add(skyMesh);

const skyUniforms = skyMaterial.uniforms;

const starCount = 1500;
const starPositions = new Float32Array(starCount * 3);
const starRadius = 18_000_000;
for (let i = 0; i < starCount; i++) {
  const theta = Math.random() * Math.PI * 2;
  const phi = Math.acos(2 * Math.random() - 1);
  const sinPhi = Math.sin(phi);
  starPositions[i * 3] = Math.cos(theta) * sinPhi * starRadius;
  starPositions[i * 3 + 1] = Math.cos(phi) * starRadius;
  starPositions[i * 3 + 2] = Math.sin(theta) * sinPhi * starRadius;
}

const starGeometry = new THREE.BufferGeometry();
starGeometry.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));

const starMaterial = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 1.8,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  fog: false,
  blending: THREE.AdditiveBlending,
});

const stars = new THREE.Points(starGeometry, starMaterial);
stars.frustumCulled = false;
stars.renderOrder = -999;
stars.visible = false;
scene.add(stars);

const rocket = new RocketSim();

const groundCamPos = new THREE.Vector3(30, 4, 60);
const chaseOffset = new THREE.Vector3(30, 40, 65);
const chaseStartOffset = new THREE.Vector3(0, 0, 0);
let chaseStarted = false;
let chaseProgress = 0;

function resetVisuals(): void {
  rocketGroup.position.set(0, PAD_TOP, 0);
  rocketGroup.rotation.z = 0;

  smoke.reset();
  trailLine.visible = false;
  trailGeometry.setDrawRange(0, 0);

  chaseStarted = false;
  chaseProgress = 0;

  camera.position.copy(groundCamPos);
  camera.lookAt(0, PAD_TOP + 35, 0);

  flameLight.intensity = 0;
  plumeGroup.visible = true;
}

rocket.onReset = resetVisuals;
rocket.reset();

function updatePlume(elapsed: number, state: RocketState): void {
  const burning = state.t < BURN_TIME;

  if (!burning) {
    plumeGroup.visible = false;
    flameLight.intensity = 0;
    return;
  }

  plumeGroup.visible = true;

  const altFactor = Math.min(1, Math.max(0, state.alt / 100000));
  const lengthScale = 1 + altFactor * 3.5;
  const widthScale = 1 + altFactor * 2.0;

  plumeGroup.scale.set(widthScale, lengthScale, widthScale);

  const flicker =
    0.78 +
    0.12 * Math.sin(elapsed * 41.3) +
    0.07 * Math.sin(elapsed * 73.1 + 1.2);

  for (const material of flameMaterials) {
    material.uniforms.uTime.value = elapsed;
    material.uniforms.uIntensity.value = 0.72 + flicker * 0.36;
  }

  diamondMaterial.opacity = 0.55 + flicker * 0.42;

  for (const diamond of machDiamonds) {
    diamond.scale.x = widthScale * 1.0;
    diamond.scale.z = widthScale * 1.0;
  }

  flameLight.intensity = (12000 + 18000 * altFactor) * flicker;
  flameLight.position.set(
    rocketGroup.position.x,
    rocketGroup.position.y - 1.5 * lengthScale,
    rocketGroup.position.z
  );
}

function updateTrailLine(state: RocketState): void {
  const start = Math.max(0, rocket.trail.length - MAX_TRAIL_POINTS);
  const n = rocket.trail.length - start;

  if (n < 2) {
    trailLine.visible = false;
    trailGeometry.setDrawRange(0, 0);
    return;
  }

  trailLine.visible = true;
  const drift = Math.min(80, state.t * 0.08);

  for (let i = 0; i < n; i++) {
    const point = rocket.trail[start + i];
    const ageFactor = (n - i) / n;
    trailPositions[i * 3] = point.x + drift * ageFactor * 0.6;
    trailPositions[i * 3 + 1] = point.y;
    trailPositions[i * 3 + 2] = point.z + drift * ageFactor * 0.3;
  }

  trailPositionAttr.needsUpdate = true;
  trailGeometry.setDrawRange(0, n);
}

function updateCamera(delta: number): void {
  const base = new THREE.Vector3(rocket.x, PAD_TOP + rocket.alt, 0);
  const center = new THREE.Vector3(base.x, base.y + 35, base.z);

  if (!chaseStarted && rocket.alt > TOWER_HEIGHT) {
    chaseStarted = true;
    chaseProgress = 0;
    chaseStartOffset.copy(camera.position).sub(base);
  }

  if (chaseStarted) {
    chaseProgress = Math.min(1, chaseProgress + delta / 1.5);
    const w = THREE.MathUtils.smoothstep(chaseProgress, 0, 1);
    const offset = chaseStartOffset.clone().lerp(chaseOffset, w);
    camera.position.copy(base).add(offset);
  } else {
    camera.position.copy(groundCamPos);
  }

  camera.lookAt(center);
}

function updateSky(alt: number): void {
  skyUniforms.uAltitude.value = alt;

  const starOpacity = THREE.MathUtils.smoothstep(alt, 70000, 100000) * 0.95;
  starMaterial.opacity = starOpacity;
  stars.visible = starOpacity > 0.005;

  skyMesh.position.copy(camera.position);
  stars.position.copy(camera.position);

  fog.density = THREE.MathUtils.lerp(
    0.00012,
    0.0000015,
    Math.min(1, Math.max(0, alt / 100000))
  );
}

const overlay = document.createElement('div');
overlay.style.cssText =
  'position:fixed;left:12px;top:12px;z-index:10;color:#fff;' +
  'font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;' +
  'background:rgba(0,0,0,.48);padding:10px 12px;border-radius:8px;' +
  'border:1px solid rgba(255,255,255,.22);user-select:none;';
document.body.appendChild(overlay);

const missionEl = document.createElement('div');
missionEl.textContent = 'T+ 00:00   ALT 0.00 km   VEL 0 m/s';
overlay.appendChild(missionEl);

const speedEl = document.createElement('div');
speedEl.style.marginTop = '4px';
speedEl.textContent = 'TIME SCALE x1';
overlay.appendChild(speedEl);

const controls = document.createElement('div');
controls.style.cssText = 'display:flex;gap:6px;margin-top:8px;';
overlay.appendChild(controls);

const speedButtons: Array<{ speed: number; el: HTMLButtonElement }> = [];

for (const speed of [1, 10, 30]) {
  const button = document.createElement('button');
  button.textContent = `x${speed}`;
  button.style.cssText =
    'font:inherit;padding:3px 8px;border-radius:4px;' +
    'border:1px solid rgba(255,255,255,.35);cursor:pointer;background:#2a2f33;color:#fff;';
  button.addEventListener('click', () => {
    rocket.setSpeed(speed);
  });
  controls.appendChild(button);
  speedButtons.push({ speed, el: button });
}

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === '1') {
    rocket.setSpeed(1);
  } else if (event.key === '2') {
    rocket.setSpeed(10);
  } else if (event.key === '3') {
    rocket.setSpeed(30);
  } else if (event.key.toLowerCase() === 'p') {
    rocket.paused = !rocket.paused;
  }
});

function formatTime(t: number): string {
  const minutes = Math.floor(t / 60);
  const seconds = Math.floor(t - minutes * 60);
  return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
}

function updateOverlay(state: RocketState): void {
  missionEl.textContent =
    `T+ ${formatTime(state.t)}   ALT ${(state.alt / 1000).toFixed(2)} km   VEL ${Math.round(state.vel)} m/s`;
  speedEl.textContent =
    `TIME SCALE x${state.speed}${rocket.paused ? '   PAUSED' : ''}`;

  for (const button of speedButtons) {
    const active = state.speed === button.speed;
    button.el.style.background = active ? '#d8b25a' : '#2a2f33';
    button.el.style.color = active ? '#111' : '#fff';
  }
}

const clock = new THREE.Clock();
let elapsed = 0;
let firstFrame = true;

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__rocket = rocket;

renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 1 / 30);
  elapsed += delta;

  let simDt = 0;
  if (!rocket.paused) {
    const speed = rocket.state().speed;
    simDt = Math.min(delta, 1 / 30) * speed;
    rocket.step(simDt);
  }

  const state = rocket.state();

  rocketGroup.position.set(rocket.x, PAD_TOP + rocket.alt, 0);
  rocketGroup.rotation.z = -state.pitch;

  updatePlume(elapsed, state);
  updateTrailLine(state);
  updateCamera(delta);

  if (!rocket.paused) {
    smoke.update(simDt, state.t, state.t < BURN_TIME);
  }

  updateSky(state.alt);
  updateOverlay(state);

  composer.render();

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```