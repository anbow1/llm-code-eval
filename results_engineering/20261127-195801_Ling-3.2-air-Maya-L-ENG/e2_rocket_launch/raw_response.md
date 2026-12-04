```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';

// ============================================================
// 1. CONSTANTS, SINGLE STATE OBJECT, HELPERS
// ============================================================
const G0 = 9.81;
const RE = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const BURN_T = 200;
const T_REF = 1.3 * M0 * G0;
const PAD_TOP = 3.4;
const LAND_SIZE = 500000;
const SMOKE_N = 1600;
const TRAIL_MAX = 2400;

const S = {
  t: 0, x: 0, y: 0, vx: 0, vy: 0,
  trail: [] as { x: number; y: number; z: number }[],
  paused: false,
  userSpeed: 0,
  ready: false,
};

function clamp(v: number, a: number, b: number) { return v < a ? a : (v > b ? b : v); }
function lerp(a: number, b: number, t: number) { return a + (b - a) * t; }
function sstep(a: number, b: number, x: number) { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }

function lat(ix: number, iz: number) { const s = Math.sin(ix * 127.1 + iz * 311.7) * 43758.5453; return s - Math.floor(s); }
function vnoise(x: number, z: number) {
  const ix = Math.floor(x), iz = Math.floor(z), fx = x - ix, fz = z - iz;
  const sx = fx * fx * (3 - 2 * fx), sz = fz * fz * (3 - 2 * fz);
  return lerp(lerp(lat(ix, iz), lat(ix + 1, iz), sx), lerp(lat(ix, iz + 1), lat(ix + 1, iz + 1), sx), sz);
}
function fbm(x: number, z: number) { return vnoise(x, z) * 0.6 + vnoise(x * 2.13 + 5.2, z * 2.13 + 1.3) * 0.3 + vnoise(x * 4.31 + 9.1, z * 4.31 + 7.7) * 0.1; }

function coastBoundary(x: number) { return -60000 + 9000 * Math.sin(x * 0.000021 + 1.7) + 5000 * Math.sin(x * 0.000053 + 0.4); }
function oceanMask(x: number, z: number) { return z < coastBoundary(x); }

function landHeight(x: number, z: number) {
  const curve = -(x * x + z * z) / (2 * RE);
  const r = Math.sqrt(x * x + z * z);
  const flat = sstep(1500, 15000, r);
  let n = (fbm(x * 0.000012 + 7.3, z * 0.000012 + 2.9) - 0.5) * 14 * flat + (fbm(x * 0.00005 + 3.1, z * 0.00005 + 8.8) - 0.5) * 3 * flat;
  const trench = Math.max(0, 1 - Math.abs(z) / 9) * Math.max(0, 1 - Math.abs(x) / 85);
  n -= 7 * trench;
  if (oceanMask(x, z)) return -85 + n * 3 + curve;
  return 2.5 + n + curve;
}

function pitchAt(t: number) {
  if (t < 10) return 0;
  const u = clamp((t - 10) / 140, 0, 1);
  let p = 0.5 * (u * u * (3 - 2 * u));
  if (t > 150) p += Math.min(0.25, 0.0011 * (t - 150));
  return p;
}
function massAt(t: number) { return t < BURN_T ? M0 - (M0 - M_DRY) * (t / BURN_T) : M_DRY; }

// ============================================================
// 2. RENDERER / SCENE / CAMERA / POST-PROCESSING
// ============================================================
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
renderer.logarithmicDepthBuffer = true;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xcdd8e2, 0.00045);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.5, 1e7);
camera.position.set(88, 4.5, 138);
camera.lookAt(0, 42, 0);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.55, 0.5, 0.85);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

// ============================================================
// 3. LIGHTS
// ============================================================
const SUN_DIR = new THREE.Vector3(0.8, 0.28, 0.45).normalize();
const sun = new THREE.DirectionalLight(0xfff1de, 3.0);
sun.position.copy(SUN_DIR).multiplyScalar(3000);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -260; sun.shadow.camera.right = 260;
sun.shadow.camera.top = 260; sun.shadow.camera.bottom = -260;
sun.shadow.camera.near = 500; sun.shadow.camera.far = 7000;
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 1.5;
scene.add(sun);
scene.add(new THREE.HemisphereLight(0xbdd4ee, 0x46543a, 0.55));

// ============================================================
// 4. TEXTURES / MATERIALS / GEOMETRIES (created once)
// ============================================================
function makeCanvas(w: number, h: number, draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const ctx = c.getContext('2d')!;
  draw(ctx, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

const TEX = {} as {
  concrete: THREE.CanvasTexture,
  land: THREE.CanvasTexture,
  body: THREE.CanvasTexture,
  smoke: THREE.CanvasTexture,
  glow: THREE.CanvasTexture,
};
TEX.concrete = makeCanvas(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#b3b1ab'; ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 9000; i++) {
    const g = 150 + Math.random() * 70;
    ctx.fillStyle = `rgba(${g},${g},${g - 6},${0.12 + Math.random() * 0.2})`;
    ctx.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 1 + Math.random() * 3);
  }
  for (let i = 0; i < 14; i++) {
    ctx.fillStyle = `rgba(60,58,54,${0.04 + Math.random() * 0.08})`;
    ctx.beginPath();
    ctx.ellipse(Math.random() * w, Math.random() * h, 20 + Math.random() * 70, 15 + Math.random() * 50, Math.random() * 3, 0, 7);
    ctx.fill();
  }
  ctx.strokeStyle = 'rgba(70,68,64,0.55)'; ctx.lineWidth = 2;
  for (let i = 0; i <= 4; i++) {
    ctx.beginPath(); ctx.moveTo(i * w / 4, 0); ctx.lineTo(i * w / 4, h); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i * h / 4); ctx.lineTo(w, i * h / 4); ctx.stroke();
  }
});
TEX.concrete.wrapS = TEX.concrete.wrapT = THREE.RepeatWrapping;
TEX.concrete.repeat.set(6, 6);

TEX.land = makeCanvas(1024, 1024, (ctx, w, h) => {
  const img = ctx.createImageData(w, h);
  const d = img.data;
  for (let j = 0; j < h; j++) {
    const wz = (j / (h - 1) - 0.5) * LAND_SIZE;
    for (let i = 0; i < w; i++) {
      const wx = (i / (w - 1) - 0.5) * LAND_SIZE;
      const n = fbm(wx * 0.00002 + 3.7, wz * 0.00002 + 9.1);
      const coast = coastBoundary(wx);
      let r: number, g: number, b: number;
      if (wz < coast) {
        const depth = clamp((coast - wz) / 60000, 0, 1);
        const m = (fbm(wx * 0.0004, wz * 0.0004) - 0.5) * 18;
        r = lerp(74, 8, depth) + m; g = lerp(122, 34, depth) + m; b = lerp(138, 62, depth) + m;
        if (depth < 0.03) { r = 186; g = 176; b = 140; }
      } else {
        const near = sstep(12000, 2000, wz - coast);
        const m = (fbm(wx * 0.0004 + 11, wz * 0.0004 + 4) - 0.5) * 40;
        r = lerp(188, 52 + n * 34, near) + m;
        g = lerp(178, 88 + n * 44, near) + m;
        b = lerp(138, 40 + n * 26, near) + m;
      }
      const k = (j * w + i) * 4;
      d[k] = r; d[k + 1] = g; d[k + 2] = b; d[k + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
});

TEX.body = makeCanvas(1024, 256, (ctx, w, h) => {
  ctx.fillStyle = '#eef1f4'; ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = 'rgba(120,126,134,0.25)';
  for (let i = 1; i < 6; i++) ctx.fillRect(0, i * h / 6, w, 2);
  // US flag
  const fx = 60, fy = 40, fw = 150, fh = 86;
  ctx.fillStyle = '#b22234'; ctx.fillRect(fx, fy, fw, fh);
  ctx.fillStyle = '#fff';
  for (let i = 0; i < 6; i++) ctx.fillRect(fx, fy + i * fh / 6.5, fw, fh / 13);
  ctx.fillStyle = '#3c3b6e'; ctx.fillRect(fx, fy, fw * 0.42, fh * 0.55);
  ctx.fillStyle = '#fff';
  for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) ctx.fillRect(fx + 6 + c * 11, fy + 6 + r * 10, 3, 3);
  // lettering
  ctx.fillStyle = '#15181c';
  ctx.font = 'bold 74px Arial, sans-serif';
  ctx.textBaseline = 'middle';
  ctx.fillText('FALCON 9', 260, h / 2 + 4);
  ctx.font = 'bold 26px Arial, sans-serif';
  ctx.fillStyle = '#5a6068';
  ctx.fillText('U.S. AIR FORCE / NASA', 264, h - 34);
  // second flag
  ctx.fillStyle = '#b22234'; ctx.fillRect(820, 60, 120, 66);
  ctx.fillStyle = '#fff';
  for (let i = 0; i < 6; i++) ctx.fillRect(820, 60 + i * 11, 120, 5.5);
  ctx.fillStyle = '#3c3b6e'; ctx.fillRect(820, 60, 50, 36);
});

TEX.smoke = makeCanvas(128, 128, (ctx, w, h) => {
  ctx.clearRect(0, 0, w, h);
  for (let i = 0; i < 7; i++) {
    const cx = w / 2 + (Math.random() - 0.5) * 34, cy = h / 2 + (Math.random() - 0.5) * 34;
    const r = 26 + Math.random() * 26;
    const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
    g.addColorStop(0, 'rgba(255,255,255,0.55)');
    g.addColorStop(0.6, 'rgba(255,255,255,0.22)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.fill();
  }
  const m = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, 62);
  m.addColorStop(0, 'rgba(255,255,255,1)');
  m.addColorStop(0.55, 'rgba(255,255,255,0.5)');
  m.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.globalCompositeOperation = 'destination-in';
  ctx.fillStyle = m; ctx.fillRect(0, 0, w, h);
});

TEX.glow = makeCanvas(128, 128, (ctx, w, h) => {
  const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.25, 'rgba(255,240,200,0.85)');
  g.addColorStop(0.55, 'rgba(255,180,80,0.35)');
  g.addColorStop(1, 'rgba(255,140,40,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
});

const MAT = {} as {
  concrete: THREE.MeshStandardMaterial,
  concreteDark: THREE.MeshStandardMaterial,
  steel: THREE.MeshStandardMaterial,
  steelRed: THREE.MeshStandardMaterial,
  rocketWhite: THREE.MeshStandardMaterial,
  rocketDark: THREE.MeshStandardMaterial,
  nozzle: THREE.MeshStandardMaterial,
  land: THREE.MeshStandardMaterial,
  sea: THREE.MeshStandardMaterial,
  building: THREE.MeshStandardMaterial,
  buildingDark: THREE.MeshStandardMaterial,
  roof: THREE.MeshStandardMaterial,
  road: THREE.MeshStandardMaterial,
  bush: THREE.MeshStandardMaterial,
  deck: THREE.MeshStandardMaterial,
};
MAT.concrete = new THREE.MeshStandardMaterial({ map: TEX.concrete, roughness: 0.95, metalness: 0.0 });
MAT.concreteDark = new THREE.MeshStandardMaterial({ color: 0x6f6d68, roughness: 0.95 });
MAT.steel = new THREE.MeshStandardMaterial({ color: 0x9aa1a8, roughness: 0.55, metalness: 0.65 });
MAT.steelRed = new THREE.MeshStandardMaterial({ color: 0xb03a2e, roughness: 0.6, metalness: 0.3 });
MAT.rocketWhite = new THREE.MeshStandardMaterial({ map: TEX.body, roughness: 0.38, metalness: 0.18 });
MAT.rocketDark = new THREE.MeshStandardMaterial({ color: 0x22262c, roughness: 0.6, metalness: 0.4 });
MAT.nozzle = new THREE.MeshStandardMaterial({ color: 0x707880, roughness: 0.35, metalness: 0.9, side: THREE.DoubleSide });
MAT.land = new THREE.MeshStandardMaterial({ map: TEX.land, roughness: 1.0, metalness: 0.0 });
MAT.sea = new THREE.MeshStandardMaterial({ color: 0x14405f, roughness: 0.28, metalness: 0.1 });
MAT.building = new THREE.MeshStandardMaterial({ color: 0xd8d5cc, roughness: 0.9 });
MAT.buildingDark = new THREE.MeshStandardMaterial({ color: 0x8f9296, roughness: 0.9 });
MAT.roof = new THREE.MeshStandardMaterial({ color: 0x565a60, roughness: 0.9 });
MAT.road = new THREE.MeshStandardMaterial({ color: 0x2c2f33, roughness: 0.95 });
MAT.bush = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1.0, flatShading: true });
MAT.deck = new THREE.MeshStandardMaterial({ color: 0x3a3d42, roughness: 0.8, metalness: 0.4 });

const GEO = {} as {
  unitBox: THREE.BoxGeometry,
  padSide: THREE.BoxGeometry,
  padEnd: THREE.BoxGeometry,
  trenchWall: THREE.BoxGeometry,
  trenchEnd: THREE.BoxGeometry,
  deck: THREE.BoxGeometry,
  mastTip: THREE.SphereGeometry,
  bush: THREE.IcosahedronGeometry,
  road: THREE.PlaneGeometry,
  land: THREE.PlaneGeometry,
  sea: THREE.PlaneGeometry,
  sky: THREE.SphereGeometry,
  body1: THREE.CylinderGeometry,
  interstage: THREE.CylinderGeometry,
  body2: THREE.CylinderGeometry,
  fairing: THREE.LatheGeometry,
  nozzle: THREE.CylinderGeometry,
  skirt: THREE.CylinderGeometry,
  fin: THREE.BoxGeometry,
  leg: THREE.BoxGeometry,
  plume: THREE.CylinderGeometry,
  glowSphere: THREE.SphereGeometry,
  smoke: THREE.BufferGeometry,
};
GEO.unitBox = new THREE.BoxGeometry(1, 1, 1);
GEO.padSide = new THREE.BoxGeometry(170, 3, 78);
GEO.padEnd = new THREE.BoxGeometry(64, 3, 16);
GEO.trenchWall = new THREE.BoxGeometry(170, 9, 2.5);
GEO.trenchEnd = new THREE.BoxGeometry(2.5, 9, 18);
GEO.deck = new THREE.BoxGeometry(16, 1.6, 16);
GEO.mastTip = new THREE.SphereGeometry(0.6, 8, 8);
GEO.bush = new THREE.IcosahedronGeometry(1, 1);
GEO.road = new THREE.PlaneGeometry(1, 1);
GEO.land = new THREE.PlaneGeometry(LAND_SIZE, LAND_SIZE, 180, 180);
GEO.land.rotateX(-Math.PI / 2);
GEO.sea = new THREE.PlaneGeometry(1.2e7, 1.2e7);
GEO.sea.rotateX(-Math.PI / 2);
GEO.sky = new THREE.SphereGeometry(4.5e6, 32, 20);
GEO.body1 = new THREE.CylinderGeometry(1.85, 1.85, 41, 28);
GEO.interstage = new THREE.CylinderGeometry(1.86, 1.86, 6, 28);
GEO.body2 = new THREE.CylinderGeometry(1.85, 1.85, 12, 28);
GEO.fairing = new THREE.LatheGeometry([
  new THREE.Vector2(1.85, 0), new THREE.Vector2(1.85, 1.6), new THREE.Vector2(1.78, 3.4),
  new THREE.Vector2(1.55, 5.6), new THREE.Vector2(1.15, 7.6), new THREE.Vector2(0.62, 9.1),
  new THREE.Vector2(0.18, 10.0), new THREE.Vector2(0.001, 10.3),
], 28);
GEO.nozzle = new THREE.CylinderGeometry(0.3, 0.66, 1.9, 12, 1, true);
GEO.skirt = new THREE.CylinderGeometry(1.85, 1.85, 2.4, 28);
GEO.fin = new THREE.BoxGeometry(1.7, 0.12, 1.3);
GEO.leg = new THREE.BoxGeometry(0.34, 5.6, 0.34);
GEO.plume = new THREE.CylinderGeometry(0.55, 1.7, 1, 20, 8, true);
GEO.plume.translate(0, -0.5, 0);
GEO.glowSphere = new THREE.SphereGeometry(0.95, 14, 14);
GEO.smoke = new THREE.BufferGeometry();
{
  const pos = new Float32Array(SMOKE_N * 3);
  GEO.smoke.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  GEO.smoke.setAttribute('aSize', new THREE.BufferAttribute(new Float32Array(SMOKE_N), 1));
  GEO.smoke.setAttribute('aAlpha', new THREE.BufferAttribute(new Float32Array(SMOKE_N), 1));
  GEO.smoke.setAttribute('aColor', new THREE.BufferAttribute(new Float32Array(SMOKE_N * 3), 3));
}

// ============================================================
// 5. SKY, GROUND, SEA
// ============================================================
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  fog: false,
  uniforms: {
    uSunDir: { value: SUN_DIR.clone() },
    uAlt: { value: 0 },
  },
  vertexShader: `
    varying vec3 vWorld;
    void main(){
      vWorld = (modelMatrix * vec4(position,1.0)).xyz;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
    }`,
  fragmentShader: `
    uniform vec3 uSunDir;
    uniform float uAlt;
    varying vec3 vWorld;
    float hash13(vec3 p){ p = fract(p*0.1031); p += dot(p, p.zyx+31.32); return fract((p.x+p.y)*p.z); }
    vec3 hash33(vec3 p){ p = fract(p*vec3(0.1031,0.1030,0.0973)); p += dot(p, p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
    void main(){
      vec3 dir = normalize(vWorld - cameraPosition);
      float y = dir.y;
      float atm = exp(-uAlt / 26000.0);
      float sunD = dot(dir, uSunDir);
      float up = max(y, 0.0);
      vec3 zen = vec3(0.055, 0.19, 0.52);
      vec3 hor = vec3(0.65, 0.76, 0.88);
      vec3 col = mix(hor, zen, pow(up, 0.5));
      float fwd = pow(max(sunD, 0.0), 6.0);
      col += vec3(0.95, 0.72, 0.42) * fwd * 0.35 * atm;
      float disc = smoothstep(0.99935, 0.99965, sunD);
      col += vec3(1.3, 1.15, 0.95) * disc * (1.5 + 4.0 * atm);
      float hz = pow(1.0 - abs(y), 14.0);
      col += vec3(0.72, 0.78, 0.85) * hz * 0.55 * min(atm * 4.0, 1.0);
      float below = smoothstep(0.002, -0.004, y);
      float limb = exp(-max(-y, 0.0) * 70.0);
      vec3 planet = mix(vec3(0.03, 0.05, 0.08), vec3(0.30, 0.48, 0.68), limb * (0.25 + 0.75 * atm));
      col = mix(col, planet, below);
      float starVis = smoothstep(40000.0, 85000.0, uAlt);
      if (starVis > 0.001) {
        vec3 g = dir * 180.0;
        vec3 id = floor(g);
        float h = hash13(id);
        vec3 f = fract(g) - 0.5 - (hash33(id) - 0.5) * 0.75;
        float d = length(f);
        float star = smoothstep(0.16, 0.03, d) * step(0.965, h);
        float tw = 0.6 + 0.7 * hash13(id + 11.1);
        col += vec3(0.9, 0.95, 1.0) * star * tw * starVis * 1.7;
      }
      gl_FragColor = vec4(col, 1.0);
    }`,
});
const skyMesh = new THREE.Mesh(GEO.sky, skyMat);
skyMesh.frustumCulled = false;
skyMesh.renderOrder = -10;
scene.add(skyMesh);

const landMesh = new THREE.Mesh(GEO.land, MAT.land);
{
  const p = GEO.land.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, landHeight(p.getX(i), p.getZ(i)));
  GEO.land.computeVertexNormals();
}
landMesh.receiveShadow = true;
scene.add(landMesh);

const seaMesh = new THREE.Mesh(GEO.sea, MAT.sea);
seaMesh.position.y = -6;
scene.add(seaMesh);

// ============================================================
// 6. PAD, TOWER, MASTS, BUILDINGS, ROADS, VEGETATION
// ============================================================
const latticeMatrices: THREE.Matrix4[] = [];
const _m4 = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _up = new THREE.Vector3(0, 1, 0);
const _dir = new THREE.Vector3();
const _mid = new THREE.Vector3();
const _sc = new THREE.Vector3();
function beam(x1: number, y1: number, z1: number, x2: number, y2: number, z2: number, thick: number) {
  _dir.set(x2 - x1, y2 - y1, z2 - z1);
  const len = _dir.length();
  if (len < 1e-4) return;
  _dir.normalize();
  _q.setFromUnitVectors(_up, _dir);
  _mid.set((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2);
  _sc.set(thick, len, thick);
  _m4.compose(_mid, _q, _sc);
  latticeMatrices.push(_m4.clone());
}
function latticeTower(cx: number, cz: number, base: number, w: number, d: number, h: number, step: number, thick: number) {
  const c = [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]];
  for (const [ox, oz] of c) beam(cx + ox, base, cz + oz, cx + ox, base + h, cz + oz, thick);
  for (let y = base + step; y <= base + h + 0.01; y += step) {
    beam(cx - w / 2, y, cz - d / 2, cx + w / 2, y, cz - d / 2, thick * 0.8);
    beam(cx + w / 2, y, cz - d / 2, cx + w / 2, y, cz + d / 2, thick * 0.8);
    beam(cx + w / 2, y, cz + d / 2, cx - w / 2, y, cz + d / 2, thick * 0.8);
    beam(cx - w / 2, y, cz + d / 2, cx - w / 2, y, cz - d / 2, thick * 0.8);
  }
  for (let y = base; y < base + h - 0.01; y += step) {
    const k = Math.round((y - base) / step) % 2 === 0 ? 1 : -1;
    beam(cx - w / 2, y, cz - d / 2, cx + w / 2, y + step, cz - d / 2, thick * 0.6);
    beam(cx + w / 2, y, cz + d / 2, cx - w / 2, y + step, cz + d / 2, thick * 0.6);
    beam(cx + k * w / 2, y, cz - d / 2, cx - k * w / 2, y + step, cz + d / 2, thick * 0.6);
    beam(cx - k * w / 2, y, cz - d / 2, cx + k * w / 2, y + step, cz + d / 2, thick * 0.6);
  }
}

const padGroup = new THREE.Group();
scene.add(padGroup);
{
  const side1 = new THREE.Mesh(GEO.padSide, MAT.concrete); side1.position.set(0, 1.5, 47);
  const side2 = new THREE.Mesh(GEO.padSide, MAT.concrete); side2.position.set(0, 1.5, -47);
  const end1 = new THREE.Mesh(GEO.padEnd, MAT.concrete); end1.position.set(117, 1.5, 0);
  const end2 = new THREE.Mesh(GEO.padEnd, MAT.concrete); end2.position.set(-117, 1.5, 0);
  const w1 = new THREE.Mesh(GEO.trenchWall, MAT.concreteDark); w1.position.set(0, 2.5, 8);
  const w2 = new THREE.Mesh(GEO.trenchWall, MAT.concreteDark); w2.position.set(0, 2.5, -8);
  const e1 = new THREE.Mesh(GEO.trenchEnd, MAT.concreteDark); e1.position.set(85, 2.5, 0);
  const e2 = new THREE.Mesh(GEO.trenchEnd, MAT.concreteDark); e2.position.set(-85, 2.5, 0);
  const defl = new THREE.Mesh(GEO.unitBox, MAT.concreteDark);
  defl.scale.set(12, 1.1, 13); defl.position.set(0, 2.4, 0); defl.rotation.z = 0.35;
  const deck = new THREE.Mesh(GEO.deck, MAT.deck); deck.position.set(0, PAD_TOP - 0.8, 0);
  for (const m of [side1, side2, end1, end2, w1, w2, e1, e2, defl, deck]) {
    m.castShadow = true; m.receiveShadow = true; padGroup.add(m);
  }
}

// launch / umbilical tower + crane + umbilical arm
latticeTower(-25, 0, 2.5, 12, 12, 84, 5.2, 0.7);
beam(-25, 86.5, 0, -25, 95, 0, 1.0);                 // crane mast
beam(-25, 94, 0, 2, 94, 0, 1.1);                    // hammerhead jib (over rocket)
beam(-25, 94, 0, -40, 94, 0, 0.9);                  // counter jib
beam(-6, 94, 0, -6, 80, 0, 0.09);                   // hoist cable
beam(-14, 55, 0, -2.2, 55, 0, 0.55);                // umbilical arm
beam(-14, 62, 0, -2.2, 62, 0, 0.4);                 // second arm
beam(-25, 30, 6, -8, 30, 2, 0.4);                   // craneaux
// lightning masts
const mastPositions: Array<[number, number]> = [[-85, -75], [-85, 75], [75, -75], [75, 75]];
for (const [mx, mz] of mastPositions) {
  latticeTower(mx, mz, landHeight(mx, mz), 2.4, 2.4, 30, 4, 0.34);
  beam(mx - 1.2, landHeight(mx, mz) + 28, mz, mx, landHeight(mx, mz) + 31.5, mz, 0.25);
  beam(mx + 1.2, landHeight(mx, mz) + 28, mz, mx, landHeight(mx, mz) + 31.5, mz, 0.25);
}
{
  const lattice = new THREE.InstancedMesh(GEO.unitBox, MAT.steel, latticeMatrices.length);
  latticeMatrices.forEach((m, i) => lattice.setMatrixAt(i, m));
  lattice.castShadow = true;
  lattice.receiveShadow = true;
  scene.add(lattice);
  const tips = new THREE.InstancedMesh(GEO.mastTip, MAT.steelRed, mastPositions.length);
  mastPositions.forEach(([mx, mz], i) => {
    _m4.makeTranslation(mx, landHeight(mx, mz) + 31.6, mz);
    tips.setMatrixAt(i, _m4);
  });
  scene.add(tips);
}

// roads + low buildings
const structures: Array<{ x: number; z: number; r: number }> = [];
{
  const r1 = new THREE.Mesh(GEO.road, MAT.road);
  r1.rotation.x = -Math.PI / 2; r1.scale.set(620, 15, 1); r1.position.set(330, 2.7, 0); r1.receiveShadow = true;
  const r2 = new THREE.Mesh(GEO.road, MAT.road);
  r2.rotation.x = -Math.PI / 2; r2.scale.set(15, 760, 1); r2.position.set(620, 2.7, 320); r2.receiveShadow = true;
  scene.add(r1, r2);
  const bdefs: Array<[number, number, number, number, number, number]> = [
    [240, 90, 46, 10, 26, 0.1], [260, 140, 30, 7, 20, -0.2], [330, 60, 60, 12, 30, 0.05],
    [420, 120, 36, 9, 22, 0.4], [180, -70, 40, 8, 24, -0.1], [700, -260, 110, 55, 80, 0.08],
    [640, -160, 40, 14, 30, 0.2], [560, 60, 26, 6, 18, -0.3],
  ];
  for (const [bx, bz, bw, bh, bd, br] of bdefs) {
    const g = new THREE.Group();
    const body = new THREE.Mesh(GEO.unitBox, Math.random() > 0.5 ? MAT.building : MAT.buildingDark);
    body.scale.set(bw, bh, bd); body.position.y = bh / 2;
    body.castShadow = true; body.receiveShadow = true;
    const roof = new THREE.Mesh(GEO.unitBox, MAT.roof);
    roof.scale.set(bw * 1.02, 0.8, bd * 1.02); roof.position.y = bh + 0.4;
    g.add(body, roof);
    g.position.set(bx, landHeight(bx, bz), bz);
    g.rotation.y = br;
    scene.add(g);
    structures.push({ x: bx, z: bz, r: Math.max(bw, bd) * 0.7 + 12 });
  }
}

// scrub vegetation
{
  const N = 1400;
  const bushes = new THREE.InstancedMesh(GEO.bush, MAT.bush, N);
  const col = new THREE.Color();
  let placed = 0, guard = 0;
  while (placed < N && guard++ < 20000) {
    const a = Math.random() * Math.PI * 2;
    const r = 170 + Math.pow(Math.random(), 0.7) * 24000;
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (oceanMask(x, z)) continue;
    if (Math.abs(z) < 14 && x > 40 && x < 660) continue;
    let ok = true;
    for (const s of structures) { const dx = x - s.x, dz = z - s.z; if (dx * dx + dz * dz < s.r * s.r) { ok = false; break; } }
    if (!ok) continue;
    const sc = 1.6 + Math.random() * 3.6;
    _m4.compose(
      _mid.set(x, landHeight(x, z) + sc * 0.25, z),
      _q.setFromAxisAngle(_up, Math.random() * Math.PI),
      _sc.set(sc, sc * (0.6 + Math.random() * 0.5), sc),
    );
    bushes.setMatrixAt(placed, _m4);
    col.setHSL(0.29 + Math.random() * 0.06, 0.32 + Math.random() * 0.2, 0.2 + Math.random() * 0.12);
    bushes.setColorAt(placed, col);
    placed++;
  }
  bushes.count = placed;
  bushes.castShadow = true;
  scene.add(bushes);
}

// ============================================================
// 7. ROCKET + PLUME
// ============================================================
const rocketGroup = new THREE.Group();
scene.add(rocketGroup);
{
  const b1 = new THREE.Mesh(GEO.body1, MAT.rocketWhite); b1.position.y = 2.0 + 20.5;
  const inter = new THREE.Mesh(GEO.interstage, MAT.rocketDark); inter.position.y = 43 + 3;
  const b2 = new THREE.Mesh(GEO.body2, MAT.rocketWhite); b2.position.y = 49 + 6;
  const fair = new THREE.Mesh(GEO.fairing, MAT.rocketWhite); fair.position.y = 61;
  const skirt = new THREE.Mesh(GEO.skirt, MAT.rocketDark); skirt.position.y = 3.2;
  rocketGroup.add(b1, inter, b2, fair, skirt);
  for (let i = 0; i < 9; i++) {
    const a = (i / 8) * Math.PI * 2;
    const nx = i === 8 ? 0 : Math.cos(a) * 1.12;
    const nz = i === 8 ? 0 : Math.sin(a) * 1.12;
    const noz = new THREE.Mesh(GEO.nozzle, MAT.nozzle);
    noz.position.set(nx, 1.05, nz);
    rocketGroup.add(noz);
  }
  for (let i = 0; i < 4; i++) {
    const a = i * Math.PI / 2 + Math.PI / 4;
    const fin = new THREE.Mesh(GEO.fin, MAT.rocketDark);
    fin.position.set(Math.cos(a) * 1.92, 41.5, Math.sin(a) * 1.92);
    fin.rotation.y = -a;
    const leg = new THREE.Mesh(GEO.leg, MAT.rocketDark);
    leg.position.set(Math.cos(a) * 1.55, 3.4, Math.sin(a) * 1.55);
    leg.rotation.z = Math.cos(a) * 0.18;
    leg.rotation.x = -Math.sin(a) * 0.18;
    rocketGroup.add(fin, leg);
  }
  rocketGroup.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } });
}

// plume (child of rocket, inherits pitch)
const plumeGroup = new THREE.Group();
plumeGroup.position.y = 0.2;
rocketGroup.add(plumeGroup);
const plumeMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
  uniforms: { uTime: { value: 0 }, uInt: { value: 1 } },
  vertexShader: `
    varying float vAxial; varying vec3 vN; varying vec3 vV;
    void main(){
      vAxial = clamp(-position.y, 0.0, 1.0);
      vN = normalize(normalMatrix * normal);
      vec4 mv = modelViewMatrix * vec4(position,1.0);
      vV = -mv.xyz;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    uniform float uTime; uniform float uInt;
    varying float vAxial; varying vec3 vN; varying vec3 vV;
    void main(){
      float ax = vAxial;
      float core = pow(1.0 - ax, 1.6);
      vec3 col = mix(vec3(1.0,0.32,0.04), vec3(1.0,0.92,0.72), core*core);
      float rim = abs(dot(normalize(vN), normalize(vV)));
      float a = (0.22 + 0.78*core) * pow(rim, 1.4) * uInt;
      a *= 0.85 + 0.15 * sin(uTime*40.0 + ax*25.0);
      gl_FragColor = vec4(col * a * 2.4, a);
    }`,
});
const plumeMesh = new THREE.Mesh(GEO.plume, plumeMat);
plumeGroup.add(plumeMesh);

function makeGlowSprite(color: number, scale: number, opacity: number) {
  const m = new THREE.SpriteMaterial({
    map: TEX.glow, color, transparent: true, opacity,
    blending: THREE.AdditiveBlending, depthWrite: false,
  });
  const s = new THREE.Sprite(m);
  s.scale.set(scale, scale, 1);
  return s;
}
const coreSprite = makeGlowSprite(0xfff6e0, 7, 0.95); coreSprite.position.y = -2.5;
const midSprite = makeGlowSprite(0xffa030, 13, 0.55); midSprite.position.y = -6;
const outerSprite = makeGlowSprite(0xff6a18, 22, 0.22); outerSprite.position.y = -10;
const nozzleGlow = makeGlowSprite(0xffffff, 5.5, 1.0); nozzleGlow.position.y = -0.6;
plumeGroup.add(coreSprite, midSprite, outerSprite, nozzleGlow);
const diamonds: THREE.Sprite[] = [];
for (let i = 0; i < 4; i++) {
  const d = makeGlowSprite(0xfff2cc, 1.6, 0.9);
  d.position.y = -(4 + i * 3.6);
  plumeGroup.add(d);
  diamonds.push(d);
}
const plumeLight = new THREE.PointLight(0xffa040, 40000, 900, 1.8);
plumeLight.position.y = -4;
plumeGroup.add(plumeLight);

// ============================================================
// 8. SMOKE / STEAM PARTICLES
// ============================================================
const smokePos = GEO.smoke.attributes.position.array as Float32Array;
const smokeSize = GEO.smoke.attributes.aSize.array as Float32Array;
const smokeAlpha = GEO.smoke.attributes.aAlpha.array as Float32Array;
const smokeColor = GEO.smoke.attributes.aColor.array as Float32Array;
const smokeVel = new Float32Array(SMOKE_N * 3);
const smokeLife = new Float32Array(SMOKE_N);
const smokeMaxLife = new Float32Array(SMOKE_N);
const smokeSize0 = new Float32Array(SMOKE_N);
let smokeCursor = 0;
let smokeSpawnAcc = 0;

const smokeMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  uniforms: { uMap: { value: TEX.smoke }, uScale: { value: 600 } },
  vertexShader: `
    attribute float aSize; attribute float aAlpha; attribute vec3 aColor;
    uniform float uScale;
    varying float vA; varying vec3 vC;
    void main(){
      vA = aAlpha; vC = aColor;
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = aSize * uScale / max(1.0, -mv.z);
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    uniform sampler2D uMap;
    varying float vA; varying vec3 vC;
    void main(){
      vec4 t = texture2D(uMap, gl_PointCoord);
      float a = t.a * vA;
      if (a < 0.004) discard;
      gl_FragColor = vec4(vC, a);
    }`,
});
const smokePoints = new THREE.Points(GEO.smoke, smokeMat);
smokePoints.frustumCulled = false;
scene.add(smokePoints);

function spawnSmoke(simDt: number) {
  const t = S.t;
  let rate = 0;
  if (t < 8) rate = 240;
  else if (t < 20) rate = 130;
  else if (t < 45) rate = 45;
  else return;
  smokeSpawnAcc += rate * simDt;
  while (smokeSpawnAcc >= 1) {
    smokeSpawnAcc -= 1;
    const i = smokeCursor;
    smokeCursor = (smokeCursor + 1) % SMOKE_N;
    const side = Math.random() > 0.5 ? 1 : -1;
    const ang = (Math.random() - 0.5) * 0.5;
    smokePos[i * 3] = side * (86 + Math.random() * 4);
    smokePos[i * 3 + 1] = 3.5 + Math.random() * 3;
    smokePos[i * 3 + 2] = (Math.random() - 0.5) * 8;
    const sp = 7 + Math.random() * 13;
    smokeVel[i * 3] = side * sp * Math.cos(ang);
    smokeVel[i * 3 + 1] = 1 + Math.random() * 3;
    smokeVel[i * 3 + 2] = sp * Math.sin(ang) + (Math.random() - 0.5) * 3;
    smokeLife[i] = 0;
    smokeMaxLife[i] = 16 + Math.random() * 14;
    smokeSize0[i] = 6 + Math.random() * 9;
  }
}
function updateSmoke(simDt: number) {
  spawnSmoke(simDt);
  const dragK = Math.exp(-0.32 * simDt);
  for (let i = 0; i < SMOKE_N; i++) {
    if (smokeLife[i] >= smokeMaxLife[i]) { smokeAlpha[i] = 0; continue; }
    smokeLife[i] += simDt;
    const age = smokeLife[i];
    const k = i * 3;
    smokeVel[k] *= dragK;
    smokeVel[k + 2] *= dragK;
    smokeVel[k + 1] = smokeVel[k + 1] * dragK + 0.55 * simDt;
    smokePos[k] += smokeVel[k] * simDt;
    smokePos[k + 1] = Math.max(2.2, smokePos[k + 1] + smokeVel[k + 1] * simDt);
    smokePos[k + 2] += smokeVel[k + 2] * simDt;
    const lf = clamp(age / smokeMaxLife[i], 0, 1);
    smokeSize[i] = smokeSize0[i] * (1 + age * 0.16);
    smokeAlpha[i] = sstep(0, 0.6, age) * Math.pow(1 - lf, 1.25) * 0.5;
    const g = lerp(0.96, 0.52, lf * 0.8);
    smokeColor[k] = g; smokeColor[k + 1] = g; smokeColor[k + 2] = g * 1.02;
  }
  GEO.smoke.attributes.position.needsUpdate = true;
  GEO.smoke.attributes.aSize.needsUpdate = true;
  GEO.smoke.attributes.aAlpha.needsUpdate = true;
  GEO.smoke.attributes.aColor.needsUpdate = true;
}
function clearSmoke() {
  smokeLife.fill(1e9); smokeMaxLife.fill(1); smokeAlpha.fill(0); smokeSpawnAcc = 0;
  GEO.smoke.attributes.aAlpha.needsUpdate = true;
}

// ============================================================
// 9. CONTRAIL (Line2 from trail points)
// ============================================================
const trailMat = new LineMaterial({
  color: 0xffffff,
  vertexColors: true,
  transparent: true,
  opacity: 0.55,
  linewidth: 3.0,
  depthWrite: false,
});
const trailLine = new Line2(new LineGeometry(), trailMat);
trailLine.frustumCulled = false;
scene.add(trailLine);
const _tp: number[] = [];
const _tc: number[] = [];
function updateTrail() {
  const n = S.trail.length;
  if (n < 2) { trailLine.visible = false; return; }
  trailLine.visible = true;
  const stride = Math.max(1, Math.floor(n / TRAIL_MAX));
  _tp.length = 0; _tc.length = 0;
  let last = -1;
  for (let i = 0; i < n; i += stride) {
    const p = S.trail[i];
    _tp.push(p.x, p.y, p.z);
    _tc.push(1, 1, 1);
    last = i;
  }
  const p = S.trail[n - 1];
  if (last !== n - 1) { _tp.push(p.x, p.y, p.z); _tc.push(1, 1, 1); }
  const m = _tc.length / 3;
  for (let i = 0; i < m; i++) {
    const f = Math.pow(i / (m - 1), 1.6);
    _tc[i * 3] = lerp(0.32, 1, f);
    _tc[i * 3 + 1] = lerp(0.38, 1, f);
    _tc[i * 3 + 2] = lerp(0.5, 1, f);
  }
  trailLine.geometry.setPositions(_tp);
  trailLine.geometry.setColors(_tc);
}

// ============================================================
// 10. PHYSICS — window.__rocket
// ============================================================
function currentSpeed(): number {
  if (S.userSpeed > 0) return S.userSpeed;
  return S.t < 10 ? 1 : 10;
}
function computeAccel(t: number, y: number, vx: number, vy: number) {
  const p = pitchAt(t);
  const m = massAt(t);
  const T = t < BURN_T ? Math.min(T_REF, 3 * m * G0) : 0;
  const g = G0 * Math.pow(RE / (RE + y), 2);
  return { ax: T * Math.sin(p) / m, ay: T * Math.cos(p) / m - g, T, m, g, p };
}

window.__rocket = {
  trail: S.trail,
  paused: false,
  reset() {
    S.t = 0; S.x = 0; S.y = 0; S.vx = 0; S.vy = 0;
    S.trail.length = 0;
    S.paused = false;
    S.userSpeed = 0;
    clearSmoke();
    cameraHistory.length = 0;
  },
  step(dt: number) {
    if (dt <= 0) return;
    let remaining = dt;
    while (remaining > 1e-9) {
      const h = Math.min(0.02, remaining);
      const a = computeAccel(S.t, S.y, S.vx, S.vy);
      S.vx += a.ax * h;
      S.vy += a.ay * h;
      S.x += S.vx * h;
      S.y += S.vy * h;
      if (S.y < 0) { S.y = 0; if (S.vy < 0) S.vy = 0; }
      S.t += h;
      remaining -= h;
    }
    S.trail.push({ x: S.x, y: S.y + PAD_TOP + 35, z: 0 });
  },
  state() {
    const a = computeAccel(S.t, S.y, S.vx, S.vy);
    const vel = Math.hypot(S.vx, S.vy);
    return { t: S.t, alt: S.y, vel, acc: a.ay, pitch: a.p, speed: currentSpeed() };
  },
};

// ============================================================
// 11. CAMERA CONTROLLER
// ============================================================
const cameraHistory: Array<{ t: number; x: number; y: number }> = [];
const camLook = new THREE.Vector3(0, 42, 0);
const camDir = { x: 0, y: 1 };
const _v1 = new THREE.Vector3();
const _v2 = new THREE.Vector3();
const _v3 = new THREE.Vector3();

function histAt(tt: number) {
  const h = cameraHistory;
  for (let i = h.length - 1; i > 0; i--) {
    if (h[i - 1].t <= tt) {
      const a = h[i - 1], b = h[i];
      const f = b.t > a.t ? (tt - a.t) / (b.t - a.t) : 0;
      return { x: lerp(a.x, b.x, f), y: lerp(a.y, b.y, f) };
    }
  }
  return h.length ? h[0] : { x: 0, y: 0 };
}
function updateCamera(dt: number) {
  cameraHistory.push({ t: S.t, x: S.x, y: S.y });
  while (cameraHistory.length > 2 && cameraHistory[1].t < S.t - 40) cameraHistory.shift();

  const rc = _v1.set(S.x, S.y + PAD_TOP + 35, 0);
  // pad camera target
  const padT = _v2.set(88 + Math.sin(S.t * 0.13) * 2.5, 4.5, 138 + Math.cos(S.t * 0.09) * 2.5);
  const padL = _v3.set(0, 42, 0);
  // chase camera target (time-delayed, follows the flight path)
  const h = histAt(Math.max(0, S.t - 0.35));
  const spd = Math.hypot(S.vx, S.vy);
  let dx = 0, dy = 1;
  if (spd > 2) { dx = S.vx / spd; dy = S.vy / spd; }
  const dk = Math.min(1, dt * 1.4);
  camDir.x += (dx - camDir.x) * dk;
  camDir.y += (dy - camDir.y) * dk;
  const dist = 95 + Math.min(60, S.y * 0.0005);
  const chT = _v2.set(S.x - camDir.x * dist, Math.max(3, S.y + PAD_TOP + 35 - camDir.y * dist + 20), 26);
  const chL = _v3.copy(rc).add(_v1.set(camDir.x * 45, camDir.y * 45, 0).multiplyScalar(1));
  const m = sstep(9, 15, S.t);
  padT.lerp(chT, m);
  padL.lerp(chL, m);
  const k = 1 - Math.exp(-dt * (m > 0.5 ? 5 : 1.2));
  camera.position.lerp(padT, k);
  camLook.lerp(padL, k);
  camera.lookAt(camLook);
}

// ============================================================
// 12. HUD + INPUT
// ============================================================
const hudEl = document.createElement('div');
hudEl.style.cssText = 'position:fixed;top:10px;left:10px;z-index:10;font:12px/1.5 "Courier New",monospace;color:#dfe8ff;background:rgba(8,12,20,0.42);padding:8px 12px;border-radius:6px;border:1px solid rgba(160,190,255,0.25);pointer-events:none;white-space:pre;';
document.body.appendChild(hudEl);

const btnPanel = document.createElement('div');
btnPanel.style.cssText = 'position:fixed;bottom:14px;left:50%;transform:translateX(-50%);z-index:10;display:flex;gap:8px;font:13px "Courier New",monospace;';
document.body.appendChild(btnPanel);

function fmtT(t: number) {
  const m = Math.floor(t / 60), s = t - m * 60;
  return `${String(m).padStart(2, '0')}:${s < 10 ? '0' : ''}${s.toFixed(1)}`;
}
function updateHUD() {
  const st = (window as any).__rocket.state();
  hudEl.textContent =
    `T+ ${fmtT(st.t)}   ALT ${(st.alt / 1000).toFixed(1)} km   VEL ${st.vel.toFixed(0)} m/s\n` +
    `PITCH ${(st.pitch * 180 / Math.PI).toFixed(1)} deg   ACC ${st.acc.toFixed(1)} m/s^2   x${st.speed}` +
    (S.paused ? '   [PAUSED]' : '');
  for (const b of btnPanel.children as IterableIterator<HTMLButtonElement>) {
    (b as HTMLButtonElement).style.outline = (b as HTMLButtonElement).dataset.spd === String(st.speed) ? '2px solid #7fb2ff' : 'none';
  }
}
function makeButton(label: string, speed: number, cb?: () => void) {
  const b = document.createElement('button');
  b.textContent = label;
  b.dataset.spd = String(speed);
  b.style.cssText = 'background:rgba(8,12,20,0.55);color:#dfe8ff;border:1px solid rgba(160,190,255,0.35);border-radius:6px;padding:6px 14px;cursor:pointer;';
  b.addEventListener('click', () => { if (cb) cb(); else setSpeed(speed); });
  btnPanel.appendChild(b);
  return b;
}
function setSpeed(s: number) {
  S.userSpeed = s;
  updateHUD();
}
makeButton('x1', 1);
makeButton('x10', 10);
makeButton('x30', 30);
makeButton('PAUSE', 0, () => { S.paused = !S.paused; updateHUD(); });
makeButton('RESET', 0, () => { (window as any).__rocket.reset(); cameraHistory.length = 0; updateHUD(); });

window.addEventListener('keydown', (e) => {
  if (e.code === 'Digit1') setSpeed(1);
  else if (e.code === 'Digit2') setSpeed(10);
  else if (e.code === 'Digit3') setSpeed(30);
  else if (e.code === 'Space') { S.paused = !S.paused; e.preventDefault(); updateHUD(); }
  else if (e.code === 'KeyR') { (window as any).__rocket.reset(); cameraHistory.length = 0; updateHUD(); }
});

// ============================================================
// 13. RESIZE
// ============================================================
function onResize() {
  const w = window.innerWidth, h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  bloomPass.setSize(w, h);
  trailMat.resolution.set(w, h);
  smokeMat.uniforms.uScale.value = (h * renderer.getPixelRatio()) * 0.5 * camera.projectionMatrix.elements[5];
}
window.addEventListener('resize', onResize);
onResize();

// ============================================================
// 14. ANIMATION LOOP
// ============================================================
const clock = new THREE.Clock();
function animate() {
  const dt = Math.min(clock.getDelta(), 0.1);
  if (!S.paused) {
    const simDt = Math.min(dt, 1 / 30) * currentSpeed();
    if (simDt > 0) {
      (window as any).__rocket.step(simDt);
      updateSmoke(simDt);
    }
  }
  // rocket transform
  rocketGroup.position.set(S.x, S.y + PAD_TOP, 0);
  rocketGroup.rotation.z = -pitchAt(S.t);
  // plume
  const burning = S.t < BURN_T;
  plumeGroup.visible = burning;
  if (burning) {
    const L = clamp(16 * (1 + S.y / 4500), 8, 70);
    plumeMesh.scale.set(3.2 + L * 0.09, L, 3.2 + L * 0.09);
    plumeMat.uniforms.uTime.value = S.t;
    plumeMat.uniforms.uInt.value = 1;
    const flick = 0.82 + 0.14 * Math.sin(S.t * 43) + 0.08 * Math.sin(S.t * 97 + 1.3);
    plumeLight.intensity = 40000 * flick;
    const cs = 1 + 0.12 * Math.sin(S.t * 51);
    coreSprite.scale.set(7 * cs, 9 * cs, 1);
    midSprite.scale.set(13 * cs, 15 * cs, 1);
    outerSprite.scale.set(22 * cs, 26 * cs, 1);
    const dk = clamp(1 - S.y / 9000, 0.15, 1);
    for (let i = 0; i < diamonds.length; i++) {
      const d = diamonds[i];
      d.material.opacity = 0.9 * dk * (0.7 + 0.3 * Math.sin(S.t * 60 + i * 2));
      d.scale.set(1.6 * (1 + 0.2 * Math.sin(S.t * 48 + i)), 2.4, 1);
    }
  }
  // sky + fog driven by altitude
  skyMat.uniforms.uAlt.value = S.y;
  scene.fog!.density = 0.00045 / (1 + S.y / 2500);
  updateCamera(dt);
  updateTrail();
  updateHUD();
  composer.render();
  if (!S.ready) { S.ready = true; (window as any).__ready = true; }
}

// ============================================================
// 15. INIT — assemble, expose, start
// ============================================================
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__rocket.reset();
rocketGroup.position.set(0, PAD_TOP, 0);
cameraHistory.push({ t: 0, x: 0, y: 0 });
renderer.setAnimationLoop(animate);
```