```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const G0 = 9.81;
const EARTH_R = 6_371_000;
const M0 = 550_000;
const M_DRY = 220_000;
const BURN_TIME = 200;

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

class RocketFlight {
  readonly trail: TrailPoint[] = [];
  readonly trailTimes: number[] = [];
  paused = false;

  private time = 0;
  private altitude = 0;
  private vy = 0;
  private vz = 0;
  private horizontal = 0;
  private chosenSpeed: number | null = null;

  reset(): void {
    this.time = 0;
    this.altitude = 0;
    this.vy = 0;
    this.vz = 0;
    this.horizontal = 0;
    this.chosenSpeed = null;
    this.trail.length = 0;
    this.trailTimes.length = 0;
  }

  setSpeedChoice(speed: number | null): void {
    this.chosenSpeed = speed;
  }

  speedChoice(): number | null {
    return this.chosenSpeed;
  }

  effectiveSpeed(): number {
    if (this.chosenSpeed !== null) return this.chosenSpeed;
    return this.time < 10 ? 1 : 10;
  }

  massAt(t: number): number {
    if (t <= BURN_TIME) return M0 + (M_DRY - M0) * (t / BURN_TIME);
    return M_DRY;
  }

  thrustAt(t: number): number {
    if (t >= BURN_TIME) return 0;
    const m = this.massAt(t);
    return Math.min(1.3 * M0 * G0, 3 * m * G0);
  }

  pitchAt(t: number): number {
    if (t <= 10) return 0;
    const u = Math.min(1, (t - 10) / 140);
    const smooth = u * u * (3 - 2 * u);
    return 0.5 * smooth;
  }

  gravityAt(alt: number): number {
    const r = EARTH_R / (EARTH_R + Math.max(0, alt));
    return G0 * r * r;
  }

  step(dt: number): void {
    let remaining = Number.isFinite(dt) ? Math.max(0, dt) : 0;

    while (remaining > 1e-9) {
      const h = Math.min(0.02, remaining);
      const t = this.time;
      const m = this.massAt(t);
      const thrust = this.thrustAt(t);
      const pitch = this.pitchAt(t);
      const g = this.gravityAt(this.altitude);

      const accV = (thrust * Math.cos(pitch)) / m - g;
      const accH = (thrust * Math.sin(pitch)) / m;

      this.vy += accV * h;
      this.vz += accH * h;
      this.altitude += this.vy * h;
      this.horizontal += this.vz * h;

      if (this.altitude < 0) {
        this.altitude = 0;
        if (this.vy < 0) this.vy = 0;
      }

      this.time += h;
      remaining -= h;
    }

    this.trail.push({
      x: 0,
      y: this.altitude,
      z: this.horizontal,
    });
    this.trailTimes.push(this.time);
  }

  state(): RocketState {
    const m = this.massAt(this.time);
    const thrust = this.thrustAt(this.time);
    const pitch = this.pitchAt(this.time);
    const g = this.gravityAt(this.altitude);
    const acc = (thrust * Math.cos(pitch)) / m - g;

    return {
      t: this.time,
      alt: this.altitude,
      vel: this.vy,
      acc,
      pitch,
      speed: this.effectiveSpeed(),
    };
  }

  horizontalPosition(): number {
    return this.horizontal;
  }

  totalVelocity(): number {
    return Math.hypot(this.vy, this.vz);
  }

  engineOn(): boolean {
    return this.time < BURN_TIME && this.thrustAt(this.time) > 0;
  }

  thrustFraction(): number {
    const nominal = 1.3 * M0 * G0;
    return this.thrustAt(this.time) / nominal;
  }
}

const rocketFlight = new RocketFlight();
(window as any).__rocket = rocketFlight;

// -----------------------------------------------------------------------------
// Renderer
// -----------------------------------------------------------------------------

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
  logarithmicDepthBuffer: true,
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);
renderer.domElement.style.display = 'block';

// -----------------------------------------------------------------------------
// Scene and camera
// -----------------------------------------------------------------------------

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);

const fog = new THREE.FogExp2(0xa9c4df, 0.00007);
scene.fog = fog;

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.1,
  2_000_000,
);
camera.position.set(42, 11, -58);
camera.lookAt(new THREE.Vector3(0, 37, 0));

const cameraLook = new THREE.Vector3(0, 37, 0);
const rocketAxis = new THREE.Vector3(0, 1, 0);
const rocketSide = new THREE.Vector3(1, 0, 0);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

// -----------------------------------------------------------------------------
// Texture helpers
// -----------------------------------------------------------------------------

function makeCanvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
  repeatX = 1,
  repeatY = 1,
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D context unavailable');

  draw(ctx, width, height);

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(repeatX, repeatY);
  texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  return texture;
}

function drawConcrete(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.fillStyle = '#b7b3a8';
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 40000; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const v = Math.floor(130 + Math.random() * 70);
    const a = 0.03 + Math.random() * 0.13;
    ctx.fillStyle = `rgba(${v},${v},${v},${a})`;
    ctx.fillRect(x, y, 1 + Math.random() * 2, 1 + Math.random() * 2);
  }

  ctx.strokeStyle = 'rgba(70,70,65,0.25)';
  ctx.lineWidth = 2;
  for (let x = 0; x <= w; x += w / 8) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
  for (let y = 0; y <= h; y += h / 8) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
    ctx.stroke();
  }

  ctx.strokeStyle = 'rgba(55,50,45,0.35)';
  ctx.lineWidth = 1 + Math.random() * 2;
  for (let i = 0; i < 18; i++) {
    ctx.beginPath();
    let x = Math.random() * w;
    let y = Math.random() * h;
    ctx.moveTo(x, y);
    for (let j = 0; j < 6; j++) {
      x += (Math.random() - 0.5) * 35;
      y += (Math.random() - 0.5) * 35;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }

  for (let i = 0; i < 5000; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    ctx.fillStyle = `rgba(90,85,75,${0.02 + Math.random() * 0.08})`;
    ctx.beginPath();
    ctx.arc(x, y, 1 + Math.random() * 4, 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawGround(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.fillStyle = '#515b38';
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 90000; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = Math.floor(45 + Math.random() * 55);
    const g = Math.floor(65 + Math.random() * 70);
    const b = Math.floor(30 + Math.random() * 40);
    const a = 0.06 + Math.random() * 0.2;
    ctx.fillStyle = `rgba(${r},${g},${b},${a})`;
    ctx.fillRect(x, y, 1 + Math.random() * 3, 1 + Math.random() * 3);
  }

  for (let i = 0; i < 200; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = 8 + Math.random() * 45;
    ctx.fillStyle = `rgba(${40 + Math.random() * 30},${55 + Math.random() * 55},${25 + Math.random() * 30},${0.05 + Math.random() * 0.12})`;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.strokeStyle = 'rgba(112,95,60,0.18)';
  ctx.lineWidth = 2;
  for (let i = 0; i < 24; i++) {
    ctx.beginPath();
    let x = Math.random() * w;
    let y = Math.random() * h;
    ctx.moveTo(x, y);
    for (let j = 0; j < 4; j++) {
      x += (Math.random() - 0.5) * 60;
      y += (Math.random() - 0.5) * 60;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
}

function drawOcean(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.fillStyle = '#164b70';
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 50000; i++) {
    const y = Math.random() * h;
    const x = Math.random() * w;
    const b = Math.floor(70 + Math.random() * 70);
    ctx.fillStyle = `rgba(${20 + Math.random() * 30},${70 + Math.random() * 60},${b},${0.04 + Math.random() * 0.12})`;
    ctx.fillRect(x, y, 3 + Math.random() * 18, 0.5 + Math.random() * 2);
  }

  for (let i = 0; i < 350; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    ctx.strokeStyle = `rgba(180,215,235,${0.03 + Math.random() * 0.1})`;
    ctx.lineWidth = 0.5 + Math.random() * 1.5;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + 25 + Math.random() * 90, y + (Math.random() - 0.5) * 4);
    ctx.stroke();
  }
}

function drawRocketMarkings(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.fillStyle = '#f4f2ee';
  ctx.fillRect(0, 0, w, h);

  ctx.strokeStyle = 'rgba(90,95,100,0.16)';
  ctx.lineWidth = 2;
  for (let x = 0; x <= w; x += w / 12) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
  for (let y = 0; y <= h; y += h / 8) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
    ctx.stroke();
  }

  for (let i = 0; i < 9000; i++) {
    const v = Math.floor(210 + Math.random() * 35);
    ctx.fillStyle = `rgba(${v},${v},${v},${0.02 + Math.random() * 0.08})`;
    ctx.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 2, 1 + Math.random() * 2);
  }

  // US flag
  const fx = w * 0.38;
  const fy = h * 0.2;
  const fw = 118;
  const fh = 68;
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(fx, fy, fw, fh);
  for (let i = 0; i < 7; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#b22234' : '#ffffff';
    ctx.fillRect(fx, fy + (i * fh) / 7, fw, fh / 7);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(fx, fy, fw * 0.45, fh * 0.54);
  ctx.fillStyle = '#ffffff';
  for (let i = 0; i < 9; i++) {
    ctx.beginPath();
    ctx.arc(
      fx + 5 + (i % 3) * 16,
      fy + 5 + Math.floor(i / 3) * 12,
      1.8,
      0,
      Math.PI * 2,
    );
    ctx.fill();
  }

  ctx.fillStyle = '#16181b';
  ctx.font = 'bold 42px Arial';
  ctx.fillText('SPACEX', w * 0.08, h * 0.55);

  ctx.font = 'bold 25px Arial';
  ctx.fillStyle = '#2b2d30';
  ctx.fillText('FALCON 9', w * 0.08, h * 0.64);

  ctx.fillStyle = '#30363d';
  ctx.font = 'bold 18px Arial';
  ctx.fillText('CAPE CANAVERAL', w * 0.73, h * 0.35);
}

function drawSmoke(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.clearRect(0, 0, w, h);
  const cx = w / 2;
  const cy = h / 2;
  const radius = Math.min(w, h) / 2;
  const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius);
  grad.addColorStop(0, 'rgba(255,255,255,0.95)');
  grad.addColorStop(0.25, 'rgba(255,255,255,0.72)');
  grad.addColorStop(0.55, 'rgba(255,255,255,0.38)');
  grad.addColorStop(0.82, 'rgba(255,255,255,0.12)');
  grad.addColorStop(1, 'rgba(255,255,255,0.0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 30; i++) {
    const x = cx + (Math.random() - 0.5) * w * 0.55;
    const y = cy + (Math.random() - 0.5) * h * 0.55;
    const r = radius * (0.08 + Math.random() * 0.22);
    const g2 = ctx.createRadialGradient(x, y, 0, x, y, r);
    g2.addColorStop(0, `rgba(255,255,255,${0.04 + Math.random() * 0.1})`);
    g2.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g2;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawEarth(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  ctx.fillStyle = '#174d74';
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 140; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const rx = 18 + Math.random() * 120;
    const ry = 8 + Math.random() * 55;
    ctx.fillStyle = `rgba(${45 + Math.random() * 45},${65 + Math.random() * 55},${38 + Math.random() * 35},${0.45 + Math.random() * 0.45})`;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }

  for (let i = 0; i < 25000; i++) {
    ctx.fillStyle = `rgba(255,255,255,${0.015 + Math.random() * 0.035})`;
    ctx.fillRect(Math.random() * w, Math.random() * h, 2 + Math.random() * 4, 1 + Math.random() * 2);
  }
}

const concreteTexture = makeCanvasTexture(512, 512, drawConcrete, 3, 3);
const groundTexture = makeCanvasTexture(512, 512, drawGround, 100, 100);
const oceanTexture = makeCanvasTexture(512, 512, drawOcean, 80, 80);
const rocketTexture = makeCanvasTexture(1024, 512, drawRocketMarkings, 1, 1);
rocketTexture.wrapT = THREE.ClampToEdgeWrapping;

const smokeTexture = makeCanvasTexture(128, 128, drawSmoke, 1, 1);
smokeTexture.wrapS = THREE.ClampToEdgeWrapping;
smokeTexture.wrapT = THREE.ClampToEdgeWrapping;

const earthTexture = makeCanvasTexture(1024, 512, drawEarth, 1, 1);
earthTexture.wrapT = THREE.ClampToEdgeWrapping;

// -----------------------------------------------------------------------------
// Lighting
// -----------------------------------------------------------------------------

const sun = new THREE.DirectionalLight(0xfff1dd, 2.8);
sun.position.set(430, 620, 220);
sun.target.position.set(0, 35, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 1400;
sun.shadow.camera.left = -200;
sun.shadow.camera.right = 200;
sun.shadow.camera.top = 200;
sun.shadow.camera.bottom = -200;
sun.shadow.bias = -0.0005;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xc8ddff, 0x24301b, 0.55);
scene.add(hemi);

const ambient = new THREE.AmbientLight(0x8090a0, 0.16);
scene.add(ambient);

// -----------------------------------------------------------------------------
// Sky and stars
// -----------------------------------------------------------------------------

const skyGeometry = new THREE.SphereGeometry(9000, 48, 24);
const skyMaterial = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  fog: false,
  uniforms: {
    uAltitude: { value: 0 },
    uSunDir: { value: sun.position.clone().normalize() },
  },
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vec4 world = modelMatrix * vec4(position, 1.0);
      vDir = normalize(world.xyz - cameraPosition);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uAltitude;
    uniform vec3 uSunDir;
    varying vec3 vDir;

    void main() {
      vec3 dir = normalize(vDir);
      float up = smoothstep(-0.08, 0.85, dir.y);
      vec3 zenith = vec3(0.075, 0.28, 0.62);
      vec3 horizon = vec3(0.70, 0.81, 0.95);
      vec3 col = mix(horizon, zenith, up);

      float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
      col += vec3(1.0, 0.70, 0.42) * pow(sunDot, 8.0) * 0.28;
      col += vec3(0.45, 0.58, 0.95) * pow(1.0 - abs(dir.y), 4.0) * 0.14;

      float high = smoothstep(6000.0, 52000.0, uAltitude);
      col = mix(col, vec3(0.025, 0.04, 0.09), high * 0.82);

      float space = smoothstep(65000.0, 105000.0, uAltitude);
      col = mix(col, vec3(0.0), space);

      gl_FragColor = vec4(col, 1.0);
    }
  `,
});

const sky = new THREE.Mesh(skyGeometry, skyMaterial);
sky.frustumCulled = false;
sky.renderOrder = -20;
scene.add(sky);

const starCount = 2600;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const theta = Math.random() * Math.PI * 2;
  const cosPhi = Math.random() * 2 - 1;
  const phi = Math.acos(cosPhi);
  const r = 8500;
  starPositions[i * 3 + 0] = r * Math.sin(phi) * Math.cos(theta);
  starPositions[i * 3 + 1] = r * Math.cos(phi);
  starPositions[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
}

const starGeometry = new THREE.BufferGeometry();
starGeometry.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starMaterial = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 1.7,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  fog: false,
});
const stars = new THREE.Points(starGeometry, starMaterial);
stars.frustumCulled = false;
stars.renderOrder = -10;
scene.add(stars);

// -----------------------------------------------------------------------------
// Earth sphere (curvature at altitude)
// -----------------------------------------------------------------------------

const earthGeometry = new THREE.SphereGeometry(EARTH_R, 80, 40);
const earthMaterial = new THREE.MeshStandardMaterial({
  map: earthTexture,
  roughness: 1,
  metalness: 0,
});
const earth = new THREE.Mesh(earthGeometry, earthMaterial);
earth.position.set(0, -EARTH_R - 1.4, 0);
earth.visible = false;
earth.receiveShadow = false;
earth.castShadow = false;
scene.add(earth);

// -----------------------------------------------------------------------------
// Florida coast terrain, ocean, roads, buildings, scrub
// -----------------------------------------------------------------------------

const land = new THREE.Mesh(
  new THREE.PlaneGeometry(14000, 12000, 1, 1),
  new THREE.MeshStandardMaterial({
    map: groundTexture,
    roughness: 1,
    metalness: 0,
  }),
);
land.rotation.x = -Math.PI / 2;
land.position.set(0, -1.2, -5500);
land.receiveShadow = true;
scene.add(land);

const ocean = new THREE.Mesh(
  new THREE.PlaneGeometry(30000, 30000, 1, 1),
  new THREE.MeshPhysicalMaterial({
    map: oceanTexture,
    color: 0x2b668f,
    roughness: 0.28,
    metalness: 0.12,
    clearcoat: 0.25,
    clearcoatRoughness: 0.35,
  }),
);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -1.36, 10500);
ocean.receiveShadow = true;
scene.add(ocean);

const beach = new THREE.Mesh(
  new THREE.PlaneGeometry(14000, 120, 1, 1),
  new THREE.MeshStandardMaterial({ color: 0xd7c49b, roughness: 1 }),
);
beach.rotation.x = -Math.PI / 2;
beach.position.set(0, -1.15, 500);
beach.receiveShadow = true;
scene.add(beach);

const asphaltMaterial = new THREE.MeshStandardMaterial({
  color: 0x30343a,
  roughness: 0.9,
  metalness: 0,
});

function addRoad(x: number, z: number, w: number, d: number, rotY = 0): void {
  const road = new THREE.Mesh(new THREE.BoxGeometry(w, 0.12, d), asphaltMaterial);
  road.position.set(x, -1.12, z);
  road.rotation.y = rotY;
  road.receiveShadow = true;
  scene.add(road);
}

addRoad(0, -120, 260, 14);
addRoad(120, -30, 14, 330);
addRoad(-170, -190, 400, 12, 0.26);
addRoad(230, -230, 14, 280, -0.18);

const buildingMaterial = new THREE.MeshStandardMaterial({
  color: 0xcac5b8,
  roughness: 0.85,
  metalness: 0,
});
const roofMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a8d8f,
  roughness: 0.75,
  metalness: 0.1,
});
const windowMaterial = new THREE.MeshStandardMaterial({
  color: 0x33414b,
  roughness: 0.25,
  metalness: 0.4,
});

function addBuilding(
  x: number,
  z: number,
  w: number,
  d: number,
  h: number,
  rotation = 0,
): void {
  const base = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), buildingMaterial);
  base.position.set(x, -1.2 + h / 2, z);
  base.rotation.y = rotation;
  base.castShadow = true;
  base.receiveShadow = true;
  scene.add(base);

  const roof = new THREE.Mesh(new THREE.BoxGeometry(w * 1.06, 0.5, d * 1.06), roofMaterial);
  roof.position.set(x, -1.2 + h + 0.25, z);
  roof.rotation.y = rotation;
  roof.castShadow = true;
  roof.receiveShadow = true;
  scene.add(roof);

  const win = new THREE.Mesh(
    new THREE.BoxGeometry(w * 0.6, Math.min(3, h * 0.35), 0.15),
    windowMaterial,
  );
  win.position.set(x, -1.2 + h * 0.62, z + d * 0.505);
  win.rotation.y = rotation;
  scene.add(win);
}

addBuilding(160, -250, 30, 18, 8, 0.15);
addBuilding(210, -205, 24, 16, 6, -0.2);
addBuilding(95, -310, 42, 22, 10, 0.05);
addBuilding(-260, -260, 34, 18, 7, -0.1);
addBuilding(-340, -180, 22, 15, 5, 0.2);
addBuilding(310, -330, 45, 20, 9, 0.1);
addBuilding(-160, -380, 28, 18, 6, -0.18);
addBuilding(70, -420, 20, 14, 4.5, 0.12);

const scrubGeometry = new THREE.IcosahedronGeometry(1.6, 0);
const scrubMaterial = new THREE.MeshStandardMaterial({
  color: 0x4e6a37,
  roughness: 1,
  metalness: 0,
});
const scrubCount = 420;
const scrub = new THREE.InstancedMesh(scrubGeometry, scrubMaterial, scrubCount);
scrub.castShadow = true;
scrub.receiveShadow = true;
const dummy = new THREE.Object3D();
for (let i = 0; i < scrubCount; i++) {
  const angle = Math.random() * Math.PI * 2;
  const dist = 40 + Math.random() * 650;
  const x = Math.cos(angle) * dist;
  const z = -80 + Math.sin(angle) * dist * 0.55;
  const s = 0.5 + Math.random() * 1.8;
  dummy.position.set(x, -1.2 + s * 1.2, z);
  dummy.rotation.set(Math.random() * 0.4, Math.random() * Math.PI, Math.random() * 0.3);
  dummy.scale.set(s, s * (0.6 + Math.random() * 0.8), s);
  dummy.updateMatrix();
  scrub.setMatrixAt(i, dummy.matrix);
}
scrub.instanceMatrix.needsUpdate = true;
scene.add(scrub);

// -----------------------------------------------------------------------------
// Pad, flame trench, tower, masts
// -----------------------------------------------------------------------------

const concreteMaterial = new THREE.MeshStandardMaterial({
  map: concreteTexture,
  roughness: 0.9,
  metalness: 0,
});

const pad = new THREE.Mesh(new THREE.BoxGeometry(76, 1.2, 76), concreteMaterial);
pad.position.set(0, -0.6, 0);
pad.receiveShadow = true;
pad.castShadow = true;
scene.add(pad);

const trenchMaterial = new THREE.MeshStandardMaterial({
  color: 0x262626,
  roughness: 0.95,
  metalness: 0,
});

const trench = new THREE.Mesh(new THREE.BoxGeometry(62, 0.06, 9), trenchMaterial);
trench.position.set(0, 0.025, 0);
trench.receiveShadow = true;
scene.add(trench);

const trenchLipMaterial = new THREE.MeshStandardMaterial({
  color: 0xa8a49a,
  roughness: 0.92,
  metalness: 0,
});

for (const z of [-5.1, 5.1]) {
  const lip = new THREE.Mesh(new THREE.BoxGeometry(64, 0.35, 1.2), trenchLipMaterial);
  lip.position.set(0, 0.12, z);
  lip.castShadow = true;
  lip.receiveShadow = true;
  scene.add(lip);
}

const launchMountMaterial = new THREE.MeshStandardMaterial({
  color: 0x70747a,
  roughness: 0.55,
  metalness: 0.55,
});

for (const [x, z] of [
  [-4, -4],
  [4, -4],
  [-4, 4],
  [4, 4],
]) {
  const leg = new THREE.Mesh(new THREE.BoxGeometry(0.8, 1.2, 0.8), launchMountMaterial);
  leg.position.set(x, 0.6, z);
  leg.castShadow = true;
  leg.receiveShadow = true;
  scene.add(leg);
}

const beamGeometry = new THREE.CylinderGeometry(0.13, 0.13, 1, 6);

function addBeam(
  group: THREE.Group,
  start: THREE.Vector3,
  end: THREE.Vector3,
  material: THREE.Material,
  thickness = 1,
): void {
  const dir = end.clone().sub(start);
  const length = dir.length();
  if (length < 0.01) return;

  const mesh = new THREE.Mesh(beamGeometry, material);
  mesh.position.copy(start).add(end).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
  mesh.scale.set(thickness, length, thickness);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  group.add(mesh);
}

const towerMaterial = new THREE.MeshStandardMaterial({
  color: 0x8d949c,
  roughness: 0.5,
  metalness: 0.65,
});
const towerAccentMaterial = new THREE.MeshStandardMaterial({
  color: 0xd1d4d7,
  roughness: 0.45,
  metalness: 0.35,
});

function buildLattice(
  group: THREE.Group,
  cx: number,
  cz: number,
  width: number,
  depth: number,
  height: number,
  levels: number,
  material: THREE.Material,
  baseY: number,
  thickness = 1,
): void {
  const corners: THREE.Vector3[] = [
    new THREE.Vector3(cx - width / 2, baseY, cz - depth / 2),
    new THREE.Vector3(cx + width / 2, baseY, cz - depth / 2),
    new THREE.Vector3(cx + width / 2, baseY, cz + depth / 2),
    new THREE.Vector3(cx - width / 2, baseY, cz + depth / 2),
  ];

  for (const c of corners) {
    addBeam(group, c, new THREE.Vector3(c.x, baseY + height, c.z), material, thickness);
  }

  for (let i = 1; i <= levels; i++) {
    const y = baseY + (height * i) / levels;
    const l: THREE.Vector3[] = [
      new THREE.Vector3(cx - width / 2, y, cz - depth / 2),
      new THREE.Vector3(cx + width / 2, y, cz - depth / 2),
      new THREE.Vector3(cx + width / 2, y, cz + depth / 2),
      new THREE.Vector3(cx - width / 2, y, cz + depth / 2),
    ];

    addBeam(group, l[0], l[1], material, thickness * 0.75);
    addBeam(group, l[1], l[2], material, thickness * 0.75);
    addBeam(group, l[2], l[3], material, thickness * 0.75);
    addBeam(group, l[3], l[0], material, thickness * 0.75);

    if (i < levels) {
      const nextY = baseY + (height * (i + 1)) / levels;
      addBeam(
        group,
        new THREE.Vector3(cx - width / 2, y, cz - depth / 2),
        new THREE.Vector3(cx + width / 2, nextY, cz - depth / 2),
        material,
        thickness * 0.55,
      );
      addBeam(
        group,
        new THREE.Vector3(cx + width / 2, y, cz + depth / 2),
        new THREE.Vector3(cx - width / 2, nextY, cz + depth / 2),
        material,
        thickness * 0.55,
      );
      addBeam(
        group,
        new THREE.Vector3(cx - width / 2, y, cz + depth / 2),
        new THREE.Vector3(cx - width / 2, nextY, cz - depth / 2),
        material,
        thickness * 0.55,
      );
      addBeam(
        group,
        new THREE.Vector3(cx + width / 2, y, cz - depth / 2),
        new THREE.Vector3(cx + width / 2, nextY, cz + depth / 2),
        material,
        thickness * 0.55,
      );
    }
  }
}

const tower = new THREE.Group();
buildLattice(tower, -10, -3, 8, 8, 82, 16, towerMaterial, 0, 1);
scene.add(tower);

const towerCap = new THREE.Mesh(new THREE.BoxGeometry(8.5, 1.8, 8.5), towerAccentMaterial);
towerCap.position.set(-10, 82.9, -3);
towerCap.castShadow = true;
scene.add(towerCap);

// Umbilical arm / swing arm
const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 9, 10), towerAccentMaterial);
arm.position.set(-5.4, 48, -3);
arm.rotation.z = Math.PI / 2;
arm.castShadow = true;
scene.add(arm);

const armTip = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.2, 2.2), towerAccentMaterial);
armTip.position.set(-1.1, 48, -3);
armTip.castShadow = true;
scene.add(armTip);

// Tall lightning-protection masts
const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0x757c84,
  roughness: 0.55,
  metalness: 0.55,
});

for (const [mx, mz] of [
  [-52, -52],
  [52, -52],
  [-52, 52],
  [52, 52],
]) {
  buildLattice(scene as unknown as THREE.Group, mx, mz, 3, 3, 108, 14, mastMaterial, -1.2, 0.62);
}

// mast tips
for (const [mx, mz] of [
  [-52, -52],
  [52, -52],
  [-52, 52],
  [52, 52],
]) {
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.12, 8, 6), mastMaterial);
  rod.position.set(mx, 107.8, mz);
  rod.castShadow = true;
  scene.add(rod);
}

// -----------------------------------------------------------------------------
// Rocket
// -----------------------------------------------------------------------------

const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, 1.2, 0);
scene.add(rocketGroup);

const whiteBodyMaterial = new THREE.MeshStandardMaterial({
  map: rocketTexture,
  color: 0xffffff,
  roughness: 0.34,
  metalness: 0.06,
});
const whiteMaterial = new THREE.MeshStandardMaterial({
  color: 0xf1efeb,
  roughness: 0.34,
  metalness: 0.06,
});
const darkMaterial = new THREE.MeshStandardMaterial({
  color: 0x3b3f45,
  roughness: 0.48,
  metalness: 0.35,
});
const blackMaterial = new THREE.MeshStandardMaterial({
  color: 0x141619,
  roughness: 0.42,
  metalness: 0.2,
});
const nozzleMaterial = new THREE.MeshStandardMaterial({
  color: 0x303236,
  roughness: 0.28,
  metalness: 0.9,
});
const finMaterial = new THREE.MeshStandardMaterial({
  color: 0x4d5157,
  roughness: 0.42,
  metalness: 0.55,
});

const body = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 50, 40, 1, false),
  whiteBodyMaterial,
);
body.position.y = 31;
body.castShadow = true;
body.receiveShadow = true;
rocketGroup.add(body);

const engineSection = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 4.8, 36, 1, false),
  darkMaterial,
);
engineSection.position.y = 3.6;
engineSection.castShadow = true;
engineSection.receiveShadow = true;
rocketGroup.add(engineSection);

const blackBand = new THREE.Mesh(
  new THREE.CylinderGeometry(1.862, 1.862, 0.8, 36, 1, false),
  blackMaterial,
);
blackBand.position.y = 55.4;
blackBand.castShadow = true;
blackBand.receiveShadow = true;
rocketGroup.add(blackBand);

const interstage = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 4, 36, 1, false),
  darkMaterial,
);
interstage.position.y = 58;
interstage.castShadow = true;
interstage.receiveShadow = true;
rocketGroup.add(interstage);

const nose = new THREE.Mesh(
  new THREE.ConeGeometry(1.85, 10, 36, 1, false),
  whiteMaterial,
);
nose.position.y = 65;
nose.castShadow = true;
nose.receiveShadow = true;
rocketGroup.add(nose);

const noseTip = new THREE.Mesh(new THREE.SphereGeometry(0.42, 16, 10), whiteMaterial);
noseTip.position.y = 70;
noseTip.castShadow = true;
rocketGroup.add(noseTip);

// Grid fins
for (let i = 0; i < 4; i++) {
  const a = (i * Math.PI) / 2 + Math.PI / 4;
  const fin = new THREE.Mesh(new THREE.BoxGeometry(0.28, 1.4, 1.8), finMaterial);
  fin.position.set(Math.cos(a) * 1.98, 57, Math.sin(a) * 1.98);
  fin.rotation.y = -a;
  fin.castShadow = true;
  rocketGroup.add(fin);
}

// Engine nozzles: 8 around + 1 center
const nozzleGeometry = new THREE.CylinderGeometry(0.34, 0.58, 1.4, 14, 1, true);

for (let i = 0; i < 8; i++) {
  const a = (i * Math.PI) / 4;
  const nozzle = new THREE.Mesh(nozzleGeometry, nozzleMaterial);
  nozzle.position.set(Math.cos(a) * 1.08, 0.7, Math.sin(a) * 1.08);
  nozzle.castShadow = true;
  rocketGroup.add(nozzle);
}

const centerNozzle = new THREE.Mesh(nozzleGeometry, nozzleMaterial);
centerNozzle.position.set(0, 0.7, 0);
centerNozzle.castShadow = true;
rocketGroup.add(centerNozzle);

// Small support details on engine section
for (let i = 0; i < 8; i++) {
  const a = (i * Math.PI) / 4;
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 3.6, 6), blackMaterial);
  pipe.position.set(Math.cos(a) * 1.9, 3.2, Math.sin(a) * 1.9);
  pipe.castShadow = true;
  rocketGroup.add(pipe);
}

// -----------------------------------------------------------------------------
// Flame / plume
// -----------------------------------------------------------------------------

const flameGroup = new THREE.Group();
flameGroup.position.y = 0.9;
rocketGroup.add(flameGroup);

const flameCoreMaterial = new THREE.MeshBasicMaterial({
  color: 0xfff7cf,
  transparent: true,
  opacity: 0.88,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const flameMidMaterial = new THREE.MeshBasicMaterial({
  color: 0xffc24a,
  transparent: true,
  opacity: 0.42,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const flameOuterMaterial = new THREE.MeshBasicMaterial({
  color: 0xff5a16,
  transparent: true,
  opacity: 0.18,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const flameDiamondMaterial = new THREE.MeshBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.75,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  toneMapped: false,
});

const flameCore = new THREE.Mesh(
  new THREE.CylinderGeometry(0.58, 1.15, 12, 20, 1, true),
  flameCoreMaterial,
);
flameCore.position.y = -6;
flameGroup.add(flameCore);

const flameMid = new THREE.Mesh(
  new THREE.CylinderGeometry(0.9, 2.35, 18, 24, 1, true),
  flameMidMaterial,
);
flameMid.position.y = -9;
flameGroup.add(flameMid);

const flameOuter = new THREE.Mesh(
  new THREE.CylinderGeometry(1.3, 4.2, 26, 28, 1, true),
  flameOuterMaterial,
);
flameOuter.position.y = -13;
flameGroup.add(flameOuter);

const diamonds: THREE.Mesh[] = [];
for (let i = 0; i < 5; i++) {
  const d = new THREE.Mesh(new THREE.SphereGeometry(0.38 + i * 0.06, 12, 8), flameDiamondMaterial);
  d.position.y = -1.4 - i * 2.4;
  flameGroup.add(d);
  diamonds.push(d);
}

const plumeLight = new THREE.PointLight(0xff9b3d, 0, 320, 2);
plumeLight.position.set(0, 0.6, 0);
rocketGroup.add(plumeLight);

// -----------------------------------------------------------------------------
// Smoke particle system
// -----------------------------------------------------------------------------

interface SmokeParticle {
  x: number;
  y: number;
  z: number;
  vx: number;
  vy: number;
  vz: number;
  age: number;
  life: number;
  size: number;
  growth: number;
  alpha0: number;
  r: number;
  g: number;
  b: number;
}

class SmokeSystem {
  readonly points: THREE.Points;
  readonly material: THREE.ShaderMaterial;
  readonly geometry: THREE.BufferGeometry;

  private readonly particles: SmokeParticle[] = [];
  private readonly maxParticles = 900;
  private readonly positions: Float32Array;
  private readonly sizes: Float32Array;
  private readonly alphas: Float32Array;
  private readonly colors: Float32Array;
  private spawnAccumulator = 0;

  constructor(texture: THREE.Texture) {
    this.positions = new Float32Array(this.maxParticles * 3);
    this.sizes = new Float32Array(this.maxParticles);
    this.alphas = new Float32Array(this.maxParticles);
    this.colors = new Float32Array(this.maxParticles * 3);

    this.geometry = new THREE.BufferGeometry();
    this.geometry.setAttribute('position', new THREE.BufferAttribute(this.positions, 3));
    this.geometry.setAttribute('aSize', new THREE.BufferAttribute(this.sizes, 1));
    this.geometry.setAttribute('aAlpha', new THREE.BufferAttribute(this.alphas, 1));
    this.geometry.setAttribute('aColor', new THREE.BufferAttribute(this.colors, 3));
    this.geometry.setDrawRange(0, 0);

    this.material = new THREE.ShaderMaterial({
      uniforms: {
        uMap: { value: texture },
        uProjScale: { value: 900 },
      },
      vertexShader: `
        attribute float aSize;
        attribute float aAlpha;
        attribute vec3 aColor;
        uniform float uProjScale;
        varying float vAlpha;
        varying vec3 vColor;

        void main() {
          vec4 mv = modelViewMatrix * vec4(position, 1.0);
          gl_PointSize = aSize * uProjScale / max(-mv.z, 1.0);
          gl_PointSize = clamp(gl_PointSize, 1.0, 1600.0);
          vAlpha = aAlpha;
          vColor = aColor;
          gl_Position = projectionMatrix * mv;
        }
      `,
      fragmentShader: `
        uniform sampler2D uMap;
        varying float vAlpha;
        varying vec3 vColor;

        void main() {
          vec4 tex = texture2D(uMap, gl_PointCoord);
          float a = tex.a * vAlpha;
          if (a <= 0.002) discard;
          gl_FragColor = vec4(vColor * tex.rgb, a);
        }
      `,
      transparent: true,
      depthWrite: false,
      depthTest: true,
      blending: THREE.NormalBlending,
      fog: false,
    });

    this.points = new THREE.Points(this.geometry, this.material);
    this.points.frustumCulled = false;
  }

  setProjectionScale(heightPixels: number, fovRadians: number): void {
    this.material.uniforms.uProjScale.value =
      heightPixels / (2 * Math.tan(fovRadians / 2));
  }

  reset(): void {
    this.particles.length = 0;
    this.spawnAccumulator = 0;
    this.geometry.setDrawRange(0, 0);
  }

  private spawn(
    x: number,
    y: number,
    z: number,
    vx: number,
    vy: number,
    vz: number,
    size: number,
    growth: number,
    life: number,
    alpha0: number,
  ): void {
    if (this.particles.length >= this.maxParticles) return;

    const tint = 0.78 + Math.random() * 0.18;
    this.particles.push({
      x,
      y,
      z,
      vx,
      vy,
      vz,
      age: 0,
      life,
      size,
      growth,
      alpha0,
      r: tint * 0.94,
      g: tint * 0.98,
      b: tint,
    });
  }

  update(
    dt: number,
    simTime: number,
    engineOn: boolean,
    thrustFraction: number,
    rocketAltitude: number,
  ): void {
    if (dt > 0) {
      for (let i = this.particles.length - 1; i >= 0; i--) {
        const p = this.particles[i];
        p.age += dt;
        if (p.age >= p.life) {
          this.particles.splice(i, 1);
          continue;
        }

        const drag = Math.exp(-0.24 * dt);
        p.vx *= drag;
        p.vz *= drag;
        p.vy += 1.55 * dt;
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.z += p.vz * dt;

        if (p.y < 0.4) {
          p.y = 0.4;
          if (p.vy < 0) p.vy = 0;
        }

        p.size = p.size + p.growth * dt;
      }

      if (engineOn && rocketAltitude < 450 && simTime < 42) {
        const rate = 58 * thrustFraction;
        this.spawnAccumulator += rate * dt;
        let spawned = 0;
        while (this.spawnAccumulator >= 1 && spawned < 70 && this.particles.length < this.maxParticles) {
          this.spawnAccumulator -= 1;
          spawned++;

          const side = Math.random() < 0.5 ? -1 : 1;
          const trenchX = side * (30 + Math.random() * 7);
          const trenchZ = (Math.random() - 0.5) * 10;
          this.spawn(
            trenchX,
            0.8 + Math.random() * 1.5,
            trenchZ,
            side * (12 + Math.random() * 12),
            1.1 + Math.random() * 3.4,
            (Math.random() - 0.5) * 9,
            3.5 + Math.random() * 5.5,
            0.7 + Math.random() * 1.4,
            14 + Math.random() * 18,
            0.20 + Math.random() * 0.24,
          );

          if (Math.random() < 0.28) {
            this.spawn(
              (Math.random() - 0.5) * 7,
              1.2 + Math.random() * 2.0,
              (Math.random() - 0.5) * 7,
              (Math.random() - 0.5) * 5,
              4 + Math.random() * 5,
              (Math.random() - 0.5) * 5,
              4 + Math.random() * 6,
              0.8 + Math.random() * 1.6,
              10 + Math.random() * 14,
              0.18 + Math.random() * 0.2,
            );
          }
        }
        this.spawnAccumulator = Math.min(this.spawnAccumulator, 4);
      } else {
        this.spawnAccumulator = 0;
      }
    }

    let count = 0;
    for (let i = 0; i < this.particles.length; i++) {
      const p = this.particles[i];
      const fade = Math.min(1, Math.max(0, 1 - p.age / p.life));
      let alpha = p.alpha0 * fade * fade;
      const soft = Math.min(1, Math.max(0, p.age / 2.5));
      alpha *= soft;

      this.positions[count * 3 + 0] = p.x;
      this.positions[count * 3 + 1] = p.y;
      this.positions[count * 3 + 2] = p.z;
      this.sizes[count] = p.size;
      this.alphas[count] = alpha;
      this.colors[count * 3 + 0] = p.r;
      this.colors[count * 3 + 1] = p.g;
      this.colors[count * 3 + 2] = p.b;
      count++;
    }

    this.geometry.setDrawRange(0, count);
    const posAttr = this.geometry.getAttribute('position') as THREE.BufferAttribute;
    const sizeAttr = this.geometry.getAttribute('aSize') as THREE.BufferAttribute;
    const alphaAttr = this.geometry.getAttribute('aAlpha') as THREE.BufferAttribute;
    const colorAttr = this.geometry.getAttribute('aColor') as THREE.BufferAttribute;
    posAttr.needsUpdate = true;
    sizeAttr.needsUpdate = true;
    alphaAttr.needsUpdate = true;
    colorAttr.needsUpdate = true;
    this.geometry.computeBoundingSphere();
  }
}

const smokeSystem = new SmokeSystem(smokeTexture);
scene.add(smokeSystem.points);

// -----------------------------------------------------------------------------
// Contrail line
// -----------------------------------------------------------------------------

const trailMaterial = new THREE.LineBasicMaterial({
  color: 0xe8f3ff,
  transparent: true,
  opacity: 0.34,
  depthWrite: false,
  blending: THREE.NormalBlending,
  fog: true,
});
const trailGeometry = new THREE.BufferGeometry();
const trailLine = new THREE.Line(trailGeometry, trailMaterial);
trailLine.frustumCulled = false;
scene.add(trailLine);

// -----------------------------------------------------------------------------
// Post-processing
// -----------------------------------------------------------------------------

const composer = new EffectComposer(renderer);
const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);

const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.85,
  0.45,
  0.72,
);
composer.addPass(bloomPass);

const outputPass = new OutputPass();
composer.addPass(outputPass);

// -----------------------------------------------------------------------------
// Overlay UI
// -----------------------------------------------------------------------------

const overlay = document.createElement('div');
overlay.style.position = 'absolute';
overlay.style.left = '14px';
overlay.style.top = '14px';
overlay.style.padding = '10px 12px';
overlay.style.background = 'rgba(5, 10, 18, 0.74)';
overlay.style.color = '#d9e6f2';
overlay.style.fontFamily = 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
overlay.style.fontSize = '12px';
overlay.style.lineHeight = '1.55';
overlay.style.border = '1px solid rgba(150, 190, 230, 0.35)';
overlay.style.borderRadius = '6px';
overlay.style.pointerEvents = 'auto';
overlay.style.userSelect = 'none';
overlay.style.zIndex = '10';

const missionEl = document.createElement('div');
missionEl.textContent = 'T+ 0.0 s   ALT 0.0 km   VEL 0 m/s';
overlay.appendChild(missionEl);

const speedEl = document.createElement('div');
speedEl.style.marginTop = '4px';
speedEl.style.color = '#9fc9f5';
speedEl.textContent = 'PLAYBACK x1';
overlay.appendChild(speedEl);

const buttonRow = document.createElement('div');
buttonRow.style.display = 'flex';
buttonRow.style.gap = '6px';
buttonRow.style.marginTop = '7px';

const speedButtons: HTMLButtonElement[] = [];

function styleSpeedButton(button: HTMLButtonElement): void {
  button.style.background = 'rgba(25, 42, 62, 0.9)';
  button.style.color = '#d8e8f8';
  button.style.border = '1px solid rgba(130, 175, 220, 0.55)';
  button.style.borderRadius = '4px';
  button.style.padding = '4px 8px';
  button.style.fontFamily = 'inherit';
  button.style.fontSize = '11px';
  button.style.cursor = 'pointer';
}

for (const speed of [1, 10, 30]) {
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = `x${speed}`;
  styleSpeedButton(button);
  button.addEventListener('click', () => {
    rocketFlight.setSpeedChoice(speed);
    updateButtonStates();
  });
  buttonRow.appendChild(button);
  speedButtons.push(button);
}

overlay.appendChild(buttonRow);
document.body.appendChild(overlay);

function updateButtonStates(): void {
  const chosen = rocketFlight.speedChoice();
  for (let i = 0; i < speedButtons.length; i++) {
    const value = i === 0 ? 1 : i === 1 ? 10 : 30;
    const active = chosen === value;
    speedButtons[i].style.background = active
      ? 'rgba(55, 115, 170, 0.95)'
      : 'rgba(25, 42, 62, 0.9)';
    speedButtons[i].style.borderColor = active
      ? 'rgba(190, 225, 255, 0.9)'
      : 'rgba(130, 175, 220, 0.55)';
  }
}

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === '1') {
    rocketFlight.setSpeedChoice(1);
    updateButtonStates();
  } else if (event.key === '2') {
    rocketFlight.setSpeedChoice(10);
    updateButtonStates();
  } else if (event.key === '3') {
    rocketFlight.setSpeedChoice(30);
    updateButtonStates();
  } else if (event.key.toLowerCase() === 'p') {
    rocketFlight.paused = !rocketFlight.paused;
  }
});

// -----------------------------------------------------------------------------
// Resize
// -----------------------------------------------------------------------------

function updateSmokeProjection(): void {
  smokeSystem.setProjectionScale(
    renderer.domElement.height,
    THREE.MathUtils.degToRad(camera.fov),
  );
}

window.addEventListener('resize', () => {
  const width = window.innerWidth;
  const height = window.innerHeight;
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height);
  composer.setSize(width, height);
  bloomPass.resolution.set(width, height);
  updateSmokeProjection();
});

updateSmokeProjection();

// -----------------------------------------------------------------------------
// Simulation visuals
// -----------------------------------------------------------------------------

function updateRocketAndEffects(
  dtReal: number,
  dtSim: number,
  elapsed: number,
): void {
  const state = rocketFlight.state();
  const alt = state.alt;
  const horizontal = rocketFlight.horizontalPosition();

  rocketGroup.position.set(0, alt + 1.2, horizontal);
  rocketGroup.quaternion.setFromEuler(new THREE.Euler(state.pitch, 0, 0));

  rocketAxis.set(0, 1, 0).applyQuaternion(rocketGroup.quaternion);
  rocketSide.set(1, 0, 0).applyQuaternion(rocketGroup.quaternion);

  const rocketBase = new THREE.Vector3(0, alt + 1.2, horizontal);
  const rocketCenter = rocketBase.clone().addScaledVector(rocketAxis, 36);
  const chaseActive = alt > 82;

  let desiredCamera: THREE.Vector3;
  if (chaseActive) {
    desiredCamera = rocketBase
      .clone()
      .addScaledVector(rocketAxis, 42)
      .addScaledVector(rocketSide, 55);
  } else {
    desiredCamera = new THREE.Vector3(42, 11, -58);
  }

  const positionLerp = 1 - Math.exp(-dtReal * 28);
  camera.position.lerp(desiredCamera, positionLerp);

  const lookLerp = 1 - Math.exp(-dtReal * 35);
  cameraLook.lerp(rocketCenter, lookLerp);
  camera.lookAt(cameraLook);

  // Sky / stars / atmosphere follow rocket altitude
  skyMaterial.uniforms.uAltitude.value = alt;
  sky.position.copy(camera.position);

  stars.position.copy(camera.position);
  const starOpacity = THREE.MathUtils.smoothstep(alt, 70_000, 100_000);
  starMaterial.opacity = starOpacity;
  starMaterial.size = 1.2 + starOpacity * 1.1;

  earth.visible = alt > 28_000;

  fog.density = 0.000072 * Math.exp(-alt / 14000) + 0.0000012;
  fog.color.setRGB(0.66, 0.77, 0.88);

  // Engine / plume
  const engineOn = rocketFlight.engineOn();
  const thrustFraction = rocketFlight.thrustFraction();
  flameGroup.visible = engineOn;

  if (engineOn) {
    const airThin = THREE.MathUtils.clamp(alt / 90_000, 0, 1);
    const widthScale = 1 + airThin * 1.9;
    const lengthScale = 1 + airThin * 2.8;
    flameGroup.scale.set(widthScale, lengthScale, widthScale);

    const flicker =
      0.74 +
      0.16 * Math.sin(elapsed * 37.0) +
      0.10 * Math.sin(elapsed * 83.0) +
      0.06 * Math.sin(elapsed * 141.0);

    flameCoreMaterial.opacity = 0.70 * flicker * (0.75 + thrustFraction * 0.25);
    flameMidMaterial.opacity = 0.34 * flicker;
    flameOuterMaterial.opacity = 0.14 * flicker;
    flameDiamondMaterial.opacity = 0.52 + 0.32 * flicker;

    for (let i = 0; i < diamonds.length; i++) {
      const scale = 0.8 + 0.35 * Math.sin(elapsed * 61 + i * 1.7);
      diamonds[i].scale.set(scale, 1.2 * scale, scale);
    }

    plumeLight.intensity =
      48_000 *
      flicker *
      (1 - 0.35 * airThin) *
      (0.65 + thrustFraction * 0.35);
  } else {
    plumeLight.intensity = 0;
    flameCoreMaterial.opacity = 0;
    flameMidMaterial.opacity = 0;
    flameOuterMaterial.opacity = 0;
    flameDiamondMaterial.opacity = 0;
  }

  // Smoke
  smokeSystem.update(dtSim, state.t, engineOn, thrustFraction, alt);

  // Contrail
  const points: THREE.Vector3[] = [];
  const trail = rocketFlight.trail;
  const times = rocketFlight.trailTimes;
  for (let i = 0; i < trail.length; i++) {
    const p = trail[i];
    const age = Math.max(0, state.t - times[i]);
    const drift = Math.min(age * 0.32, 80);
    points.push(new THREE.Vector3(p.x + drift * 0.22, p.y, p.z + drift));
  }

  if (points.length >= 2) {
    trailGeometry.setFromPoints(points);
    trailLine.visible = true;
    trailMaterial.opacity = 0.20 + 0.24 * THREE.MathUtils.clamp(alt / 40000, 0, 1);
  } else {
    trailLine.visible = false;
  }

  // Overlay
  missionEl.textContent =
    `T+ ${state.t.toFixed(1)} s   ALT ${(alt / 1000).toFixed(2)} km   ` +
    `VEL ${Math.round(rocketFlight.totalVelocity())} m/s`;
  speedEl.textContent = `PLAYBACK x${state.speed.toFixed(0)}${rocketFlight.paused ? '   PAUSED' : ''}`;
  updateButtonStates();
}

// -----------------------------------------------------------------------------
// Animation loop
// -----------------------------------------------------------------------------

let lastTime: number | null = null;
let firstFrame = true;

renderer.setAnimationLoop((time: number) => {
  const rawDelta = lastTime === null ? 0 : Math.max(0, (time - lastTime) / 1000);
  lastTime = time;
  const dt = Math.min(rawDelta, 1 / 30);
  const speed = rocketFlight.effectiveSpeed();
  const dtSim = rocketFlight.paused ? 0 : dt * speed;

  if (!rocketFlight.paused) {
    rocketFlight.step(dtSim);
  }

  updateRocketAndEffects(dt, dtSim, time / 1000);

  composer.render(rawDelta);

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```