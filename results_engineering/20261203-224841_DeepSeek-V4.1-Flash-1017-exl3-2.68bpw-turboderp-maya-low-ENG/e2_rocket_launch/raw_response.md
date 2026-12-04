```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/* ============================================================
   Physical constants
   ============================================================ */
const G0 = 9.81;
const EARTH_R = 6_371_000;
const M0 = 550_000;
const M_DRY = 220_000;
const BURN_TIME = 200;
const THRUST_MAX = 1.3 * M0 * G0;

/* ============================================================
   Rocket flight simulation
   ============================================================ */
interface TrailPoint { x: number; y: number; z: number; }
interface RocketState {
  t: number;
  alt: number;
  vel: number;
  acc: number;
  pitch: number;
  speed: number;
}

let viewerSpeed: number | null = null;

function massAt(t: number): number {
  if (t >= BURN_TIME) return M_DRY;
  return M0 + (M_DRY - M0) * (t / BURN_TIME);
}

function gravityAt(h: number): number {
  const ratio = EARTH_R / (EARTH_R + h);
  return G0 * ratio * ratio;
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t <= 150) {
    const u = (t - 10) / 140;
    return 0.5 * (u * u * (3 - 2 * u));
  }
  return 0.5 + 0.5 * (1 - Math.exp(-(t - 150) / 110));
}

function timeScale(t: number): number {
  if (viewerSpeed !== null) return viewerSpeed;
  return t < 10 ? 1 : 10;
}

const rocket = {
  t: 0,
  alt: 0,
  x: 0,
  vx: 0,
  vy: 0,
  acc: 0,
  paused: false,
  trail: [] as TrailPoint[],

  reset(): void {
    this.t = 0;
    this.alt = 0;
    this.x = 0;
    this.vx = 0;
    this.vy = 0;
    this.acc = 0;
    this.paused = false;
    this.trail.length = 0;
    viewerSpeed = null;
  },

  step(dt: number): void {
    if (!(dt > 0)) return;
    let remaining = Math.min(dt, 3600);
    while (remaining > 1e-9) {
      const h = Math.min(remaining, 0.02);
      const t = this.t;
      const m = massAt(t);
      const pitch = pitchAt(t);

      let thrust = 0;
      if (t < BURN_TIME) {
        thrust = Math.min(THRUST_MAX, 3 * m * G0);
      }

      const thrustUp = thrust * Math.cos(pitch);
      const thrustSide = thrust * Math.sin(pitch);
      const g = gravityAt(this.alt);

      const ay = thrustUp / m - g;
      const ax = thrustSide / m;

      this.vy += ay * h;
      this.vx += ax * h;

      this.alt += this.vy * h;
      this.x += this.vx * h;

      if (this.alt < 0) {
        this.alt = 0;
        if (this.vy < 0) this.vy = 0;
      }

      this.acc = ay;
      this.t += h;
      remaining -= h;
    }
    this.trail.push({ x: this.x, y: this.alt, z: 0 });
  },

  state(): RocketState {
    return {
      t: this.t,
      alt: this.alt,
      vel: this.vy,
      acc: this.acc,
      pitch: pitchAt(this.t),
      speed: timeScale(this.t)
    };
  }
};

/* ============================================================
   Renderer / scene / camera
   ============================================================ */
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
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
const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.5, 5.0e7);
camera.position.set(-72, 9, -64);

const fogColor = new THREE.Color(0xa9c6dc);
scene.fog = new THREE.FogExp2(fogColor.getHex(), 0.00018);

/* ============================================================
   Sky + sun
   ============================================================ */
const sky = new Sky();
sky.scale.setScalar(450000);
sky.renderOrder = -1000;
const skyMat = sky.material as unknown as THREE.ShaderMaterial;
skyMat.depthWrite = false;
const skyU = skyMat.uniforms as Record<string, THREE.IUniform>;
skyU['turbidity'].value = 8;
skyU['rayleigh'].value = 2.4;
skyU['mieCoefficient'].value = 0.005;
skyU['mieDirectionalG'].value = 0.8;
scene.add(sky);

const sunDir = new THREE.Vector3()
  .setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - 38), THREE.MathUtils.degToRad(155));
skyU['sunPosition'].value.copy(sunDir);

const sunLight = new THREE.DirectionalLight(0xfff3dd, 3.4);
sunLight.position.copy(sunDir).multiplyScalar(600);
sunLight.target.position.set(0, 25, 0);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
const shadowCam = sunLight.shadow.camera as THREE.OrthographicCamera;
shadowCam.left = -220;
shadowCam.right = 220;
shadowCam.top = 320;
shadowCam.bottom = -120;
shadowCam.near = 20;
shadowCam.far = 2000;
sunLight.shadow.bias = -0.0006;
scene.add(sunLight);
scene.add(sunLight.target);

const hemi = new THREE.HemisphereLight(0xbcd8f2, 0x4b5230, 0.7);
scene.add(hemi);

/* ============================================================
   Star field
   ============================================================ */
const starCount = 2600;
const starPos = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const u = Math.random() * 2 - 1;
  const phi = Math.random() * Math.PI * 2;
  const r = Math.sqrt(Math.max(0, 1 - u * u));
  starPos[i * 3] = Math.cos(phi) * r * 400000;
  starPos[i * 3 + 1] = u * 400000;
  starPos[i * 3 + 2] = Math.sin(phi) * r * 400000;
}
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
const starMat = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 1.7,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  depthTest: false
});
const stars = new THREE.Points(starGeo, starMat);
stars.renderOrder = -999;
stars.frustumCulled = false;
scene.add(stars);

/* ============================================================
   Procedural textures
   ============================================================ */
function makeCanvas(w: number, h: number): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c;
}
function ctx2d(c: HTMLCanvasElement): CanvasRenderingContext2D {
  const ctx = c.getContext('2d');
  if (!ctx) throw new Error('2d context unavailable');
  return ctx;
}
function makeRng(seed: number): () => number {
  let s = seed >>> 0;
  return (): number => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

function makeTerrainTexture(): THREE.CanvasTexture {
  const S = 2048;
  const c = makeCanvas(S, S);
  const ctx = ctx2d(c);
  const rnd = makeRng(9241);

  // Ocean fills the canvas top (far side, +z).
  const og = ctx.createLinearGradient(0, 0, 0, S * 0.5);
  og.addColorStop(0, '#0c2b45');
  og.addColorStop(0.6, '#1c5474');
  og.addColorStop(1, '#2f7d93');
  ctx.fillStyle = og;
  ctx.fillRect(0, 0, S, S);

  // Land mass under the coastline.
  const coastY = S * 0.44;
  ctx.fillStyle = '#3d4d2b';
  ctx.fillRect(0, coastY, S, S - coastY);

  // Wavy shoreline with sand.
  ctx.beginPath();
  ctx.moveTo(0, coastY);
  for (let x = 0; x <= S; x += 16) {
    const y = coastY + Math.sin(x * 0.011) * 26 + Math.sin(x * 0.0031 + 2) * 44;
    ctx.lineTo(x, y);
  }
  ctx.lineTo(S, S);
  ctx.lineTo(0, S);
  ctx.closePath();
  ctx.fillStyle = '#3d4d2b';
  ctx.fill();

  ctx.beginPath();
  ctx.moveTo(0, coastY);
  for (let x = 0; x <= S; x += 16) {
    const y = coastY + Math.sin(x * 0.011) * 26 + Math.sin(x * 0.0031 + 2) * 44;
    ctx.lineTo(x, y);
  }
  ctx.lineWidth = 14;
  ctx.strokeStyle = '#c9b98d';
  ctx.stroke();

  // Scrub vegetation speckle on land.
  for (let i = 0; i < 9000; i++) {
    const x = rnd() * S;
    const y = coastY + 30 + rnd() * (S - coastY - 30);
    const g = 40 + rnd() * 60;
    ctx.fillStyle = `rgba(${20 + rnd() * 40 | 0},${g | 0},${18 + rnd() * 30 | 0},${0.25 + rnd() * 0.4})`;
    ctx.beginPath();
    ctx.ellipse(x, y, 2 + rnd() * 14, 2 + rnd() * 18, rnd() * 3.14, 0, 6.2832);
    ctx.fill();
  }

  // Dry sandy patches.
  for (let i = 0; i < 900; i++) {
    const x = rnd() * S;
    const y = coastY + 40 + rnd() * (S - coastY - 40);
    ctx.fillStyle = `rgba(${140 + rnd() * 50 | 0},${130 + rnd() * 40 | 0},${90 + rnd() * 30 | 0},0.18)`;
    ctx.beginPath();
    ctx.ellipse(x, y, 8 + rnd() * 40, 6 + rnd() * 30, rnd() * 3.14, 0, 6.2832);
    ctx.fill();
  }

  // Roads (canvas centre == world origin / pad).
  ctx.strokeStyle = '#5a5a55';
  ctx.lineWidth = 7;
  ctx.beginPath();
  ctx.moveTo(S * 0.5, S * 0.52);
  ctx.lineTo(S * 0.22, S * 0.95);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(S * 0.5, S * 0.52);
  ctx.lineTo(S * 0.86, S * 0.9);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(S * 0.3, S * 0.6);
  ctx.lineTo(S * 0.75, S * 0.62);
  ctx.stroke();

  // Ocean wave streaks.
  for (let i = 0; i < 1500; i++) {
    const x = rnd() * S;
    const y = rnd() * coastY;
    ctx.strokeStyle = `rgba(180,215,230,${0.03 + rnd() * 0.06})`;
    ctx.lineWidth = 1 + rnd() * 2;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + 6 + rnd() * 26, y + (rnd() - 0.5) * 3);
    ctx.stroke();
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeConcreteTexture(): THREE.CanvasTexture {
  const S = 512;
  const c = makeCanvas(S, S);
  const ctx = ctx2d(c);
  const rnd = makeRng(551);
  ctx.fillStyle = '#b9b8b0';
  ctx.fillRect(0, 0, S, S);
  for (let i = 0; i < 9000; i++) {
    const v = 150 + rnd() * 70 | 0;
    ctx.fillStyle = `rgba(${v},${v},${v - 6},${0.08 + rnd() * 0.18})`;
    ctx.fillRect(rnd() * S, rnd() * S, 1 + rnd() * 3, 1 + rnd() * 3);
  }
  for (let i = 0; i < 22; i++) {
    ctx.strokeStyle = `rgba(90,88,82,${0.15 + rnd() * 0.25})`;
    ctx.lineWidth = 0.6 + rnd() * 1.6;
    ctx.beginPath();
    let x = rnd() * S;
    let y = rnd() * S;
    ctx.moveTo(x, y);
    for (let k = 0; k < 6; k++) {
      x += (rnd() - 0.5) * 80;
      y += (rnd() - 0.5) * 80;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  for (let i = 0; i < 40; i++) {
    ctx.fillStyle = `rgba(60,58,52,${0.04 + rnd() * 0.1})`;
    ctx.beginPath();
    ctx.ellipse(rnd() * S, rnd() * S, 10 + rnd() * 60, 6 + rnd() * 30, rnd() * 3.14, 0, 6.2832);
    ctx.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(7, 7);
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeBodyTexture(): THREE.CanvasTexture {
  const W = 1024;
  const H = 1024;
  const c = makeCanvas(W, H);
  const ctx = ctx2d(c);
  const rnd = makeRng(313);
  ctx.fillStyle = '#f4f2ec';
  ctx.fillRect(0, 0, W, H);

  for (let i = 0; i < 520; i++) {
    const v = 190 + rnd() * 40 | 0;
    ctx.fillStyle = `rgba(${v},${v},${v - 5},${0.05})`;
    ctx.beginPath();
    ctx.ellipse(rnd() * W, rnd() * H, 2 + rnd() * 26, 16 + rnd() * 110, 0, 0, 6.2832);
    ctx.fill();
  }

  // Dark band close to the top of the tank (canvas top == stage top).
  ctx.fillStyle = '#2b2e34';
  ctx.fillRect(0, 0, W, H * 0.045);
  ctx.fillStyle = '#1c1e22';
  ctx.fillRect(0, H * 0.045, W, H * 0.008);

  // US flag.
  const fx = 110;
  const fy = 330;
  const fw = 250;
  const fh = 150;
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(fx, fy, fw, fh);
  for (let i = 0; i < 13; i += 2) {
    ctx.fillStyle = '#b22234';
    ctx.fillRect(fx, fy + (i * fh) / 13, fw, fh / 13);
  }
  ctx.fillStyle = '#36356d';
  ctx.fillRect(fx, fy, fw * 0.42, (fh * 7) / 13);
  ctx.fillStyle = '#ffffff';
  for (let r = 0; r < 5; r++) {
    for (let col = 0; col < 6; col++) {
      const sx = fx + 8 + col * (fw * 0.42 - 12) / 6 + (r % 2) * 4;
      const sy = fy + 8 + r * (fh * 7 / 13 - 12) / 5;
      ctx.beginPath();
      ctx.arc(sx, sy, 2.4, 0, 6.2832);
      ctx.fill();
    }
  }

  // Lettering (vertical along the tank).
  ctx.save();
  ctx.translate(W * 0.63, H * 0.62);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = '#202328';
  ctx.font = 'bold 96px sans-serif';
  ctx.textBaseline = 'middle';
  ctx.fillText('FALCON', 0, 0);
  ctx.restore();

  ctx.save();
  ctx.translate(W * 0.78, H * 0.62);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = '#3a3d44';
  ctx.font = 'bold 44px sans-serif';
  ctx.textBaseline = 'middle';
  ctx.fillText('9', 0, 0);
  ctx.restore();

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  tex.wrapS = THREE.RepeatWrapping;
  return tex;
}

/* ============================================================
   Terrain + Earth
   ============================================================ */
const terrainTex = makeTerrainTexture();
const terrainGeo = new THREE.PlaneGeometry(40000, 40000, 96, 96);
terrainGeo.rotateX(-Math.PI / 2);
{
  const pos = terrainGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    const r2 = x * x + z * z;
    const fade = Math.min(1, r2 / (450 * 450));
    const bumps = (Math.sin(x * 0.004) * Math.cos(z * 0.005) + Math.sin(x * 0.011 + 1.7) * 0.5) * 1.1 * fade;
    pos.setY(i, -1.2 - r2 / (2 * EARTH_R) + bumps);
  }
  terrainGeo.computeVertexNormals();
}
const terrainMat = new THREE.MeshStandardMaterial({ map: terrainTex, roughness: 1, metalness: 0 });
const terrain = new THREE.Mesh(terrainGeo, terrainMat);
terrain.receiveShadow = true;
scene.add(terrain);

const earthGeo = new THREE.SphereGeometry(EARTH_R, 128, 64);
const earthMat = new THREE.MeshStandardMaterial({ color: 0x1b4a6b, roughness: 0.95, metalness: 0.0 });
const earth = new THREE.Mesh(earthGeo, earthMat);
earth.position.y = -EARTH_R - 1.2;
scene.add(earth);

/* ============================================================
   Vegetation
   ============================================================ */
{
  const bushGeo = new THREE.IcosahedronGeometry(1, 1);
  const bushMat = new THREE.MeshStandardMaterial({ color: 0x2f4522, roughness: 1, flatShading: true });
  const count = 700;
  const bushes = new THREE.InstancedMesh(bushGeo, bushMat, count);
  const dummy = new THREE.Object3D();
  const rnd = makeRng(8821);
  for (let i = 0; i < count; i++) {
    const ang = rnd() * Math.PI * 2;
    const rad = 90 + rnd() * 1400;
    const x = Math.cos(ang) * rad;
    const z = Math.sin(ang) * rad;
    const gy = -1.2 - (x * x + z * z) / (2 * EARTH_R);
    const s = 1.3 + rnd() * 3.4;
    dummy.position.set(x, gy + s * 0.45, z);
    dummy.scale.set(s, s * 0.55, s);
    dummy.rotation.y = rnd() * Math.PI;
    dummy.updateMatrix();
    bushes.setMatrixAt(i, dummy.matrix);
  }
  bushes.instanceMatrix.needsUpdate = true;
  bushes.castShadow = true;
  bushes.receiveShadow = true;
  scene.add(bushes);
}

/* ============================================================
   Pad, trench, launch mount, tower, masts, buildings
   ============================================================ */
const concreteTex = makeConcreteTexture();
const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, color: 0xd0cfc8, roughness: 0.92, metalness: 0.03 });
const steelMat = new THREE.MeshStandardMaterial({ color: 0x8c9096, roughness: 0.45, metalness: 0.85 });
const darkSteelMat = new THREE.MeshStandardMaterial({ color: 0x40444a, roughness: 0.55, metalness: 0.7 });

function box(w: number, h: number, d: number, x: number, y: number, z: number, mat: THREE.Material): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

// Two concrete slabs either side of the flame trench.
scene.add(box(150, 1.2, 46, 0, -0.6, -33, concreteMat));
scene.add(box(150, 1.2, 46, 0, -0.6, 33, concreteMat));
// Trench floor.
const trenchMat = new THREE.MeshStandardMaterial({ color: 0x3a3835, roughness: 1 });
const trenchFloor = box(150, 1.0, 20, 0, -1.5, 0, trenchMat);
trenchFloor.receiveShadow = true;
scene.add(trenchFloor);
// Trench flame deflector wedge.
{
  const wedge = new THREE.Mesh(new THREE.BoxGeometry(8, 3, 16), darkSteelMat);
  wedge.position.set(0, -0.6, 0);
  wedge.rotation.x = Math.PI * 0.25;
  scene.add(wedge);
}

// Launch mount table.
scene.add(box(11, 0.5, 11, 0, -0.25, 0, darkSteelMat));
for (const sx of [-1, 1]) {
  for (const sz of [-1, 1]) {
    scene.add(box(1, 2.0, 1, sx * 4.8, -1.2, sz * 4.8, darkSteelMat));
  }
}

// Lattice helper.
function beamGeo(a: THREE.Vector3, b: THREE.Vector3, t: number): THREE.BufferGeometry {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  if (len < 1e-6) {
    const g = new THREE.BoxGeometry(0.01, 0.01, 0.01);
    g.applyMatrix4(new THREE.Matrix4().makeTranslation(a.x, a.y, a.z));
    return g;
  }
  const mid = new THREE.Vector3().copy(a).addScaledVector(dir, 0.5);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1, 0, 0), dir.clone().normalize());
  const mtx = new THREE.Matrix4().compose(mid, q, new THREE.Vector3(1, 1, 1));
  const g = new THREE.BoxGeometry(len, t, t);
  g.applyMatrix4(mtx);
  return g;
}

function latticeGeometry(width: number, height: number, levels: number, thick: number): THREE.BufferGeometry {
  const geos: THREE.BufferGeometry[] = [];
  const h = width / 2;
  const corners: THREE.Vector3[] = [
    new THREE.Vector3(-h, 0, -h),
    new THREE.Vector3(h, 0, -h),
    new THREE.Vector3(h, 0, h),
    new THREE.Vector3(-h, 0, h)
  ];
  for (const c of corners) {
    geos.push(beamGeo(c.clone(), new THREE.Vector3(c.x, height, c.z), thick));
  }
  for (let i = 1; i <= levels; i++) {
    const y0 = ((i - 1) * height) / levels;
    const y1 = (i * height) / levels;
    for (let s = 0; s < 4; s++) {
      const a = corners[s];
      const b = corners[(s + 1) % 4];
      geos.push(beamGeo(new THREE.Vector3(a.x, y1, a.z), new THREE.Vector3(b.x, y1, b.z), thick * 0.75));
      geos.push(beamGeo(new THREE.Vector3(a.x, y0, a.z), new THREE.Vector3(b.x, y1, b.z), thick * 0.6));
    }
  }
  const merged = mergeGeometries(geos, false);
  if (merged) return merged;
  return geos[0];
}

// Launch / umbilical tower.
{
  const towerGeo = latticeGeometry(7, 92, 14, 0.34);
  const tower = new THREE.Mesh(towerGeo, steelMat);
  tower.position.set(-10, 0, 0);
  tower.castShadow = true;
  tower.receiveShadow = true;
  scene.add(tower);

  // Access arms toward the vehicle.
  scene.add(box(6, 0.5, 0.6, -6.4, 22, 0, darkSteelMat));
  scene.add(box(6, 0.5, 0.6, -6.4, 48, 0, darkSteelMat));
  // Hammerhead crane on top.
  scene.add(box(16, 0.6, 1.2, -10, 92, 0, steelMat));
}

// Lightning protection masts.
{
  const mastPositions: Array<[number, number]> = [
    [-135, -70],
    [70, -140],
    [95, 105]
  ];
  for (const [mx, mz] of mastPositions) {
    const geo = latticeGeometry(3.4, 110, 11, 0.24);
    const mast = new THREE.Mesh(geo, steelMat);
    mast.position.set(mx, 0, mz);
    mast.castShadow = true;
    scene.add(mast);
    const spike = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.22, 12, 6), steelMat);
    spike.position.set(mx, 116, mz);
    scene.add(spike);
  }
}

// Roads.
{
  const roadMat = new THREE.MeshStandardMaterial({ color: 0x56585c, roughness: 0.95 });
  const r1 = new THREE.Mesh(new THREE.PlaneGeometry(6, 900), roadMat);
  r1.rotation.x = -Math.PI / 2;
  r1.rotation.z = 0.55;
  r1.position.set(180, -1.12, -180);
  r1.receiveShadow = true;
  scene.add(r1);
  const r2 = new THREE.Mesh(new THREE.PlaneGeometry(6, 1200), roadMat);
  r2.rotation.x = -Math.PI / 2;
  r2.rotation.z = -0.25;
  r2.position.set(-220, -1.12, -260);
  r2.receiveShadow = true;
  scene.add(r2);
}

// Low buildings around the pad.
{
  const wallMat = new THREE.MeshStandardMaterial({ color: 0xc7c5bb, roughness: 0.85 });
  const roofMat = new THREE.MeshStandardMaterial({ color: 0x8b9699, roughness: 0.6, metalness: 0.2 });
  const placements: Array<[number, number, number, number, number, number]> = [
    [420, -560, 55, 14, 34, 0.3],
    [-620, 380, 40, 10, 26, -0.5],
    [260, 520, 70, 18, 44, 1.1],
    [-380, -720, 34, 8, 22, 0.9],
    [780, -180, 90, 22, 52, 0.15],
    [-880, -240, 48, 12, 30, -0.9]
  ];
  for (const [bx, bz, w, hgt, d, rot] of placements) {
    const gy = -1.2 - (bx * bx + bz * bz) / (2 * EARTH_R);
    const body = box(w, hgt, d, bx, gy + hgt / 2, bz, wallMat);
    body.rotation.y = rot;
    scene.add(body);
    const roof = box(w * 1.05, 0.6, d * 1.05, bx, gy + hgt + 0.3, bz, roofMat);
    roof.rotation.y = rot;
    scene.add(roof);
  }
}

/* ============================================================
   The rocket
   ============================================================ */
const ROCKET_H = 70.5;
const ROCKET_R = 1.85;

const bodyTex = makeBodyTexture();
const whiteMat = new THREE.MeshStandardMaterial({ map: bodyTex, roughness: 0.42, metalness: 0.08 });
const whitePlainMat = new THREE.MeshStandardMaterial({ color: 0xf1efe8, roughness: 0.42, metalness: 0.08 });
const darkBandMat = new THREE.MeshStandardMaterial({ color: 0x2b2e34, roughness: 0.55, metalness: 0.35 });
const engineMat = new THREE.MeshStandardMaterial({ color: 0x4c5158, roughness: 0.5, metalness: 0.75 });
const nozzleMat = new THREE.MeshStandardMaterial({ color: 0x33363b, roughness: 0.4, metalness: 0.9, side: THREE.DoubleSide });

const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

function addCylinder(r: number, h: number, y0: number, mat: THREE.Material): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 40, 1, false), mat);
  m.position.y = y0 + h / 2;
  m.castShadow = true;
  m.receiveShadow = true;
  rocketGroup.add(m);
  return m;
}

// Nine engine bells.
for (let i = 0; i < 9; i++) {
  const isCenter = i === 0;
  const ang = (i - 1) * (Math.PI * 2 / 8);
  const rr = isCenter ? 0 : 1.22;
  const bell = new THREE.Mesh(new THREE.ConeGeometry(0.42, 1.6, 14, 1, true), nozzleMat);
  bell.position.set(Math.cos(ang) * rr, 0.8, Math.sin(ang) * rr);
  bell.castShadow = true;
  rocketGroup.add(bell);
}

// Engine section.
addCylinder(ROCKET_R, 4.0, 1.4, engineMat);

// First stage.
addCylinder(ROCKET_R, 39.6, 5.4, whiteMat);

// Dark band at the top of the first stage.
{
  const band = new THREE.Mesh(new THREE.CylinderGeometry(ROCKET_R + 0.02, ROCKET_R + 0.02, 1.1, 40), darkBandMat);
  band.position.y = 44.4;
  band.castShadow = true;
  rocketGroup.add(band);
}

// Interstage.
addCylinder(ROCKET_R, 5.0, 45.0, darkBandMat);

// Second stage.
addCylinder(ROCKET_R, 8.5, 50.0, whitePlainMat);

// Payload fairing (lathe ogive).
{
  const pts: THREE.Vector2[] = [];
  const fairH = 12;
  for (let i = 0; i <= 24; i++) {
    const y = (i / 24) * fairH;
    let r: number;
    if (y < 4) {
      r = ROCKET_R;
    } else {
      const u = (y - 4) / (fairH - 4);
      r = ROCKET_R * Math.sqrt(Math.max(0, 1 - u * u));
    }
    pts.push(new THREE.Vector2(r, y));
  }
  const fairGeo = new THREE.LatheGeometry(pts, 40);
  const fair = new THREE.Mesh(fairGeo, whitePlainMat);
  fair.position.y = 58.5;
  fair.castShadow = true;
  fair.receiveShadow = true;
  rocketGroup.add(fair);
}

// Grid fins near the top of the first stage.
for (let i = 0; i < 4; i++) {
  const ang = i * Math.PI / 2 + Math.PI / 4;
  const fin = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.12, 1.0), darkBandMat);
  fin.position.set(Math.cos(ang) * 2.05, 43.4, Math.sin(ang) * 2.05);
  fin.rotation.y = -ang;
  rocketGroup.add(fin);
}

/* ============================================================
   Plume
   ============================================================ */
const plumeGroup = new THREE.Group();
plumeGroup.position.y = 0.2;
rocketGroup.add(plumeGroup);

function plumeCone(r: number, h: number, color: number, opacity: number): THREE.Mesh {
  const g = new THREE.ConeGeometry(r, h, 22, 1, true);
  const mat = new THREE.MeshBasicMaterial({
    color,
    transparent: true,
    opacity,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    side: THREE.DoubleSide,
    toneMapped: false
  });
  const mesh = new THREE.Mesh(g, mat);
  mesh.position.y = -h / 2;
  return mesh;
}

const plumeOuter = plumeCone(3.2, 46, 0xff5418, 0.26);
const plumeMid = plumeCone(2.1, 28, 0xffab3d, 0.55);
const plumeCore = plumeCone(1.15, 16, 0xfff7d6, 0.95);
plumeGroup.add(plumeOuter, plumeMid, plumeCore);

// Mach diamonds in the core.
const diamondMat = new THREE.MeshBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.85,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  toneMapped: false
});
const diamondGroup = new THREE.Group();
for (let i = 0; i < 4; i++) {
  const d = new THREE.Mesh(new THREE.SphereGeometry(0.45 - i * 0.05, 12, 8), diamondMat);
  d.position.y = -2.2 - i * 3.2;
  diamondGroup.add(d);
}
plumeGroup.add(diamondGroup);

const flameLight = new THREE.PointLight(0xffb070, 0, 0, 2);
flameLight.position.set(0, -7, 0);
rocketGroup.add(flameLight);

const padFlameLight = new THREE.PointLight(0xffa055, 0, 0, 2);
padFlameLight.position.set(0, 2, 0);
scene.add(padFlameLight);

/* ============================================================
   Smoke / steam particle system (soft points)
   ============================================================ */
const SMOKE_MAX = 1400;
const smokePos = new Float32Array(SMOKE_MAX * 3);
const smokeSize = new Float32Array(SMOKE_MAX);
const smokeAlpha = new Float32Array(SMOKE_MAX);
const smokeCol = new Float32Array(SMOKE_MAX * 3);
const smokeVel = new Float32Array(SMOKE_MAX * 3);
const smokeAge = new Float32Array(SMOKE_MAX);
const smokeLife = new Float32Array(SMOKE_MAX);
const smokeBase = new Float32Array(SMOKE_MAX);
const smokeAlive = new Uint8Array(SMOKE_MAX);
let smokeCursor = 0;
let smokeAccum = 0;

const smokeGeo = new THREE.BufferGeometry();
smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePos, 3).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aSize', new THREE.BufferAttribute(smokeSize, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aAlpha', new THREE.BufferAttribute(smokeAlpha, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aColor', new THREE.BufferAttribute(smokeCol, 3).setUsage(THREE.DynamicDrawUsage));

const smokeMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  uniforms: {
    uScale: { value: 1000 }
  },
  vertexShader: `
    attribute float aSize;
    attribute float aAlpha;
    attribute vec3 aColor;
    uniform float uScale;
    varying float vAlpha;
    varying vec3 vColor;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * mv;
      float dist = max(-mv.z, 0.5);
      gl_PointSize = clamp(aSize * uScale / dist, 0.0, 900.0);
      vAlpha = aAlpha;
      vColor = aColor;
    }
  `,
  fragmentShader: `
    varying float vAlpha;
    varying vec3 vColor;
    void main() {
      vec2 p = gl_PointCoord - vec2(0.5);
      float d = length(p);
      float a = smoothstep(0.5, 0.08, d);
      a *= 0.75 + 0.25 * smoothstep(0.35, 0.0, d);
      if (a * vAlpha < 0.004) discard;
      gl_FragColor = vec4(vColor, a * vAlpha);
    }
  `
});

const smokePoints = new THREE.Points(smokeGeo, smokeMat);
smokePoints.frustumCulled = false;
smokePoints.renderOrder = 10;
scene.add(smokePoints);

function spawnSmoke(): void {
  const i = smokeCursor;
  smokeCursor = (smokeCursor + 1) % SMOKE_MAX;
  const i3 = i * 3;
  const side = Math.random() < 0.5 ? -1 : 1;
  const px = side * (52 + Math.random() * 18);
  const py = -0.7 + Math.random() * 1.3;
  const pz = (Math.random() - 0.5) * 17;
  smokePos[i3] = px;
  smokePos[i3 + 1] = py;
  smokePos[i3 + 2] = pz;
  const sp = 28 + Math.random() * 42;
  smokeVel[i3] = side * sp;
  smokeVel[i3 + 1] = 3 + Math.random() * 8;
  smokeVel[i3 + 2] = (Math.random() - 0.5) * 18;
  smokeAge[i] = 0;
  smokeLife[i] = 14 + Math.random() * 18;
  smokeBase[i] = 5 + Math.random() * 9;
  smokeSize[i] = smokeBase[i];
  smokeAlpha[i] = 0;
  smokeAlive[i] = 1;
  smokeCol[i3] = 1.0;
  smokeCol[i3 + 1] = 0.82;
  smokeCol[i3 + 2] = 0.55;
}

function updateSmoke(dtReal: number, dtSim: number): void {
  if (!rocket.paused && rocket.t < 26) {
    smokeAccum += dtSim * 42;
    if (smokeAccum > 60) smokeAccum = 60;
    while (smokeAccum >= 1) {
      smokeAccum -= 1;
      spawnSmoke();
    }
  }

  const dt = Math.min(dtReal, 0.05);
  for (let i = 0; i < SMOKE_MAX; i++) {
    if (smokeAlive[i] === 0) continue;
    const i3 = i * 3;
    const age = (smokeAge[i] += dt);
    if (age >= smokeLife[i]) {
      smokeAlive[i] = 0;
      smokeAlpha[i] = 0;
      smokeSize[i] = 0;
      continue;
    }
    smokeVel[i3 + 1] += (2.2 + age * 0.9) * dt;
    const drag = Math.exp(-dt * 0.75);
    smokeVel[i3] *= drag;
    smokeVel[i3 + 2] *= drag;
    smokeVel[i3 + 1] *= Math.exp(-dt * 0.3);

    smokePos[i3] += smokeVel[i3] * dt;
    smokePos[i3 + 1] += smokeVel[i3 + 1] * dt;
    smokePos[i3 + 2] += smokeVel[i3 + 2] * dt;

    if (smokePos[i3 + 1] < -1.0) {
      smokePos[i3 + 1] = -1.0;
      smokeVel[i3 + 1] = Math.max(smokeVel[i3 + 1], 1.5);
    }

    const lf = age / smokeLife[i];
    smokeAlpha[i] = Math.min(1, age / 1.2) * (1 - lf) * (1 - lf) * 0.62;
    smokeSize[i] = smokeBase[i] * (1 + age * 0.55);

    const warm = Math.max(0, 1 - age / 2.2);
    smokeCol[i3] = 0.97;
    smokeCol[i3 + 1] = 0.97 - 0.22 * warm;
    smokeCol[i3 + 2] = 0.97 - 0.5 * warm;
  }

  const posAttr = smokeGeo.attributes['position'] as THREE.BufferAttribute;
  const sizeAttr = smokeGeo.attributes['aSize'] as THREE.BufferAttribute;
  const alphaAttr = smokeGeo.attributes['aAlpha'] as THREE.BufferAttribute;
  const colAttr = smokeGeo.attributes['aColor'] as THREE.BufferAttribute;
  posAttr.needsUpdate = true;
  sizeAttr.needsUpdate = true;
  alphaAttr.needsUpdate = true;
  colAttr.needsUpdate = true;
}

/* ============================================================
   Contrail
   ============================================================ */
const TRAIL_MAX = 6000;
const trailPositions = new Float32Array(TRAIL_MAX * 3);
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions, 3).setUsage(THREE.DynamicDrawUsage));
trailGeo.setDrawRange(0, 0);
const trailMat = new THREE.LineBasicMaterial({
  color: 0xe8f0f8,
  transparent: true,
  opacity: 0.5,
  depthWrite: false
});
const trailLine = new THREE.Line(trailGeo, trailMat);
trailLine.frustumCulled = false;
scene.add(trailLine);

function updateTrail(): void {
  const tr = rocket.trail;
  const n = tr.length;
  if (n < 2) {
    trailGeo.setDrawRange(0, 0);
    return;
  }
  const stride = Math.max(1, Math.ceil(n / TRAIL_MAX));
  let k = 0;
  for (let i = 0; i < n && k < TRAIL_MAX; i += stride) {
    const p = tr[i];
    trailPositions[k * 3] = p.x;
    trailPositions[k * 3 + 1] = p.y;
    trailPositions[k * 3 + 2] = p.z;
    k++;
  }
  if (k < TRAIL_MAX) {
    const last = tr[n - 1];
    trailPositions[k * 3] = last.x;
    trailPositions[k * 3 + 1] = last.y;
    trailPositions[k * 3 + 2] = last.z;
    k++;
  }
  (trailGeo.attributes['position'] as THREE.BufferAttribute).needsUpdate = true;
  trailGeo.setDrawRange(0, k);
}

/* ============================================================
   Overlay UI
   ============================================================ */
const overlay = document.createElement('div');
overlay.style.cssText =
  'position:fixed;left:14px;top:14px;font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;' +
  'color:#e9f3ff;background:rgba(8,16,26,0.55);padding:10px 14px;border-radius:8px;' +
  'pointer-events:none;white-space:pre;letter-spacing:0.5px;text-shadow:0 1px 2px rgba(0,0,0,.6);';
document.body.appendChild(overlay);

const buttonBar = document.createElement('div');
buttonBar.style.cssText = 'position:fixed;left:14px;bottom:14px;display:flex;gap:8px;';
const speedButtons: HTMLButtonElement[] = [];
for (const s of [1, 10, 30]) {
  const b = document.createElement('button');
  b.textContent = 'x' + s;
  b.style.cssText =
    'font:12px ui-monospace,monospace;color:#e9f3ff;background:rgba(20,34,52,0.75);' +
    'border:1px solid rgba(160,200,240,0.4);border-radius:6px;padding:6px 10px;cursor:pointer;';
  b.addEventListener('click', () => {
    viewerSpeed = s;
  });
  buttonBar.appendChild(b);
  speedButtons.push(b);
}
document.body.appendChild(buttonBar);

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === '1') viewerSpeed = 1;
  else if (e.key === '2') viewerSpeed = 10;
  else if (e.key === '3') viewerSpeed = 30;
  else if (e.key === 'p' || e.key === ' ') rocket.paused = !rocket.paused;
  else if (e.key === 'r') rocket.reset();
});

function fmtTime(t: number): string {
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  return `${m < 10 ? '0' : ''}${m}:${s < 10 ? '0' : ''}${s.toFixed(1)}`;
}

function updateOverlay(): void {
  const s = rocket.state();
  const total = Math.sqrt(rocket.vx * rocket.vx + rocket.vy * rocket.vy);
  const lines = [
    `T+ ${fmtTime(s.t)}`,
    `ALT   ${(s.alt / 1000).toFixed(2)} km`,
    `VEL   ${total.toFixed(0)} m/s`,
    `V/S   ${s.vel.toFixed(1)} m/s`,
    `ACC   ${s.acc.toFixed(2)} m/s2`,
    `SPEED x${s.speed}${rocket.paused ? '  (PAUSED)' : ''}`
  ];
  overlay.textContent = lines.join('\n');
}

/* ============================================================
   Camera controller
   ============================================================ */
const padCamPos = new THREE.Vector3(-72, 9, -64);
const lookTarget = new THREE.Vector3(0, 30, 0);
let chaseBlend = 0;

function updateCamera(dtReal: number): void {
  const s = rocket.state();
  const rp = new THREE.Vector3(rocket.x, rocket.alt, 0);
  const fwd = new THREE.Vector3(Math.sin(s.pitch), Math.cos(s.pitch), 0);

  const chasePos = rp.clone()
    .addScaledVector(fwd, -46)
    .add(new THREE.Vector3(0, 7, 58));

  const targetBlend = THREE.MathUtils.smoothstep(s.alt, 85, 300);
  chaseBlend += (targetBlend - chaseBlend) * (1 - Math.exp(-dtReal * 3.5));
  if (chaseBlend > 0.999) chaseBlend = 1;

  const desired = new THREE.Vector3().lerpVectors(padCamPos, chasePos, chaseBlend);
  const look = rp.clone().addScaledVector(fwd, 33);

  const k = 1 - Math.exp(-dtReal * 5);
  if (chaseBlend > 0.995) {
    camera.position.copy(desired);
    lookTarget.copy(look);
  } else {
    camera.position.lerp(desired, k);
    lookTarget.lerp(look, k);
  }
  camera.lookAt(lookTarget);

  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
}

/* ============================================================
   Post processing
   ============================================================ */
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.85,
  0.7,
  0.85
);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

function updatePointScale(): void {
  const h = window.innerHeight * renderer.getPixelRatio();
  smokeMat.uniforms['uScale'].value = h / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5)));
}
updatePointScale();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
  bloomPass.setSize(window.innerWidth, window.innerHeight);
  updatePointScale();
});

/* ============================================================
   Per-frame scene update
   ============================================================ */
const clockTime = { v: 0 };

function updateScene(dtReal: number, dtSim: number): void {
  const s = rocket.state();
  const alt = s.alt;

  // Rocket transform.
  rocketGroup.position.set(rocket.x, alt, 0);
  rocketGroup.rotation.z = -s.pitch;

  // Plume.
  const burning = rocket.t < BURN_TIME + 1.0;
  plumeGroup.visible = burning;
  if (burning) {
    const grow = 1 + alt / 22000;
    const widen = 1 + alt / 55000;
    plumeGroup.scale.set(widen, grow, widen);
    const flick = 0.82 + 0.32 * Math.random();
    plumeGroup.scale.multiplyScalar(flick);
    (plumeCore.material as THREE.MeshBasicMaterial).opacity = 0.85 + 0.15 * Math.random();
    flameLight.intensity = 16000 * (0.7 + 0.6 * Math.random());
    padFlameLight.intensity = 9000 * (0.7 + 0.6 * Math.random());
  } else {
    flameLight.intensity = 0;
    padFlameLight.intensity = 0;
  }

  // Smoke.
  updateSmoke(dtReal, dtSim);

  // Contrail.
  updateTrail();
  trailMat.opacity = 0.55 * THREE.MathUtils.smoothstep(alt, 0, 400) * (1 - THREE.MathUtils.smoothstep(alt, 55000, 95000));

  // Atmosphere.
  const atm = Math.exp(-Math.max(0, alt) / 9000);
  skyU['rayleigh'].value = 0.02 + 2.4 * atm;
  skyU['turbidity'].value = 0.4 + 7.6 * atm;
  skyU['mieCoefficient'].value = 0.0006 + 0.0044 * atm;
  const fog = scene.fog as THREE.FogExp2;
  fog.density = 0.00018 * atm;

  starMat.opacity = THREE.MathUtils.smoothstep(alt, 60000, 110000);

  updateCamera(dtReal);
  updateOverlay();
  clockTime.v += dtReal;
}

/* ============================================================
   Exports for testing
   ============================================================ */
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__rocket = rocket;

/* ============================================================
   Main loop
   ============================================================ */
let lastTime = performance.now();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const now = performance.now();
  const dtReal = Math.min((now - lastTime) / 1000, 0.1);
  lastTime = now;

  const dtSimBase = Math.min(dtReal, 1 / 30);
  if (!rocket.paused) {
    const speed = rocket.state().speed;
    rocket.step(dtSimBase * speed);
  }

  updateScene(dtReal, rocket.paused ? 0 : dtSimBase * rocket.state().speed);

  composer.render();

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```