```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as BufferGeometryUtils from 'three/addons/utils/BufferGeometryUtils.js';

// ============================================================
// 1. STATE + HELPERS
// ============================================================
const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const BURN_TIME = 200;
const TWR = 1.3;
const THROTTLE_CAP = 3;
const SUBSTEP = 0.02;
const TRAIL_MAX = 8000;
const WIND = new THREE.Vector3(3.0, 0.15, 1.0);
const SUN_DIR = new THREE.Vector3(-0.55, 0.42, 0.62).normalize();
const FOG_COLOR = new THREE.Color(0xcfd9e4);

const S = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  composer: null as EffectComposer | null,
  bloom: null as UnrealBloomPass | null,
  sun: null as THREE.DirectionalLight | null,
  clock: null as THREE.Clock | null,
  mats: {} as Record<string, THREE.Material>,
  rocketGroup: null as THREE.Group | null,
  flameCore: null as THREE.Mesh | null,
  flameOuter: null as THREE.Mesh | null,
  machDiamonds: [] as THREE.Sprite[],
  plumeGlow: null as THREE.Sprite | null,
  plumeLight: null as THREE.PointLight | null,
  particleMats: [] as THREE.ShaderMaterial[],
  particleSystems: [] as { points: THREE.Points; cursor: number; count: number }[],
  ribbonGeo: null as THREE.BufferGeometry | null,
  sky: null as THREE.Mesh | null,
  skyMat: null as THREE.ShaderMaterial | null,
  oceanMat: null as THREE.ShaderMaterial | null,
  hud: {} as Record<string, HTMLElement>,
  camPos: new THREE.Vector3(-118, 8, 96),
  camLook: new THREE.Vector3(0, 42, 0),
  blend: 0,
  tmpA: new THREE.Vector3(),
  tmpB: new THREE.Vector3(),
  tmpC: new THREE.Vector3(),
  tmpD: new THREE.Vector3(),
};

function mulberry32(a: number) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rand = mulberry32(20240501);

function boxGeo(w: number, h: number, d: number, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0): THREE.BoxGeometry {
  const g = new THREE.BoxGeometry(w, h, d);
  const m = new THREE.Matrix4().compose(
    new THREE.Vector3(x, y, z),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)),
    new THREE.Vector3(1, 1, 1)
  );
  g.applyMatrix4(m);
  return g;
}

function latticeGeometry(w: number, h: number, d: number, step: number, braceT: number): THREE.BufferGeometry {
  const parts: THREE.BufferGeometry[] = [];
  const hw = w / 2, hd = d / 2;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    parts.push(boxGeo(0.55, h, 0.55, sx * hw, h / 2, sz * hd));
  }
  const levels = Math.max(1, Math.round(h / step));
  const s = h / levels;
  for (let i = 0; i <= levels; i++) {
    const y = i * s;
    parts.push(boxGeo(w, braceT, braceT, 0, y, hd));
    parts.push(boxGeo(w, braceT, braceT, 0, y, -hd));
    parts.push(boxGeo(braceT, braceT, d, hw, y, 0));
    parts.push(boxGeo(braceT, braceT, d, -hw, y, 0));
    if (i < levels) {
      const yc = y + s / 2;
      const len = Math.hypot(w, s);
      const ang = Math.atan2(s, w);
      const dir = i % 2 === 0 ? 1 : -1;
      parts.push(boxGeo(len, braceT * 0.8, braceT * 0.8, 0, yc, hd, 0, 0, ang * dir));
      parts.push(boxGeo(len, braceT * 0.8, braceT * 0.8, 0, yc, -hd, 0, 0, -ang * dir));
      const len2 = Math.hypot(d, s);
      const ang2 = Math.atan2(s, d);
      parts.push(boxGeo(braceT * 0.8, braceT * 0.8, len2, hw, yc, 0, ang2 * dir, 0, 0));
      parts.push(boxGeo(braceT * 0.8, braceT * 0.8, len2, -hw, yc, 0, -ang2 * dir, 0, 0));
    }
  }
  return BufferGeometryUtils.mergeGeometries(parts, false);
}

function canvasTexture(w: number, h: number, draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d')!;
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

function rocketCenter(out: THREE.Vector3): THREE.Vector3 {
  const p = S.rocketGroup;
  out.set(0, 34, 0);
  if (p) out.applyMatrix4(p.matrixWorld);
  return out;
}

// ============================================================
// 2. PHYSICS  (window.__rocket)
// ============================================================
function massAt(t: number): number {
  if (t >= BURN_TIME) return M_DRY;
  return M0 - (M0 - M_DRY) * (t / BURN_TIME);
}
function thrustAt(t: number): number {
  if (t >= BURN_TIME) return 0;
  return Math.min(TWR * M0 * G0, THROTTLE_CAP * massAt(t) * G0);
}
function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t <= 150) {
    const u = (t - 10) / 140;
    return 0.5 * (u * u * (3 - 2 * u));
  }
  return 0.5 + 0.9 * (1 - Math.exp(-(t - 150) / 400));
}

const phys = {
  t: 0, x: 0, y: 0, vx: 0, vy: 0, acc: 0, pitch: 0,
  paused: false,
  viewerSpeed: null as number | null,
  trail: [] as { x: number; y: number; z: number }[],
  trailTimes: [] as number[],
  reset() {
    this.t = 0; this.x = 0; this.y = 0; this.vx = 0; this.vy = 0;
    this.acc = 0; this.pitch = 0;
    this.viewerSpeed = null;
    this.trail.length = 0;
    this.trailTimes.length = 0;
  },
  step(dt: number) {
    if (dt <= 0) return;
    const n = Math.max(1, Math.ceil(dt / SUBSTEP));
    const h = dt / n;
    for (let i = 0; i < n; i++) {
      const m = massAt(this.t);
      const g = G0 * (R_EARTH / (R_EARTH + this.y)) ** 2;
      const T = thrustAt(this.t);
      const p = pitchAt(this.t);
      const ay = (T * Math.cos(p)) / m - g;
      const ax = (T * Math.sin(p)) / m;
      this.vy += ay * h;
      this.vx += ax * h;
      this.y += this.vy * h;
      this.x += this.vx * h;
      if (this.y < 0) { this.y = 0; if (this.vy < 0) this.vy = 0; }
      this.t += h;
      this.acc = ay;
      this.pitch = p;
    }
    const c = rocketCenter(S.tmpA);
    this.trail.push({ x: c.x, y: c.y, z: c.z });
    this.trailTimes.push(this.t);
    if (this.trail.length > TRAIL_MAX) {
      this.trail.splice(0, 2000);
      this.trailTimes.splice(0, 2000);
    }
  },
  state() {
    const speed = this.viewerSpeed !== null ? this.viewerSpeed : (this.t < 10 ? 1 : 10);
    return {
      t: this.t,
      alt: this.y,
      vel: Math.hypot(this.vx, this.vy),
      acc: this.acc,
      pitch: this.pitch,
      speed,
    };
  },
};
(window as any).__rocket = phys;

// ============================================================
// 3. RENDERER / SCENE / CAMERA
// ============================================================
function initRenderer() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.85;
  document.body.appendChild(renderer.domElement);
  S.renderer = renderer;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(FOG_COLOR.getHex(), 4000, 200000);
  S.scene = scene;

  const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.5, 8e6);
  camera.position.copy(S.camPos);
  S.camera = camera;

  const composer = new EffectComposer(renderer);
  composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  composer.setSize(window.innerWidth, window.innerHeight);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.55, 0.55, 0.78);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  S.composer = composer;
  S.bloom = bloom;

  S.clock = new THREE.Clock();
}

// ============================================================
// 4. LIGHTING + ALL MATERIALS / GEOMETRIES / TEXTURES
// ============================================================
function initLightsAndMaterials() {
  const scene = S.scene!;

  const sun = new THREE.DirectionalLight(0xfff2dd, 3.2);
  sun.position.copy(SUN_DIR).multiplyScalar(1000);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -180; sun.shadow.camera.right = 180;
  sun.shadow.camera.top = 180; sun.shadow.camera.bottom = -180;
  sun.shadow.camera.near = 50; sun.shadow.camera.far = 1200;
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 1.2;
  scene.add(sun);
  scene.add(sun.target);
  S.sun = sun;

  scene.add(new THREE.HemisphereLight(0xbdd2e8, 0x4a5540, 0.55));

  const M = S.mats;
  M.concrete = new THREE.MeshStandardMaterial({ color: 0x9a9a96, roughness: 0.95, metalness: 0.0 });
  M.concreteDark = new THREE.MeshStandardMaterial({ color: 0x55544f, roughness: 1.0 });
  M.steel = new THREE.MeshStandardMaterial({ color: 0xb9bdc4, roughness: 0.55, metalness: 0.35 });
  M.steelDark = new THREE.MeshStandardMaterial({ color: 0x6f747a, roughness: 0.6, metalness: 0.4 });
  M.copper = new THREE.MeshStandardMaterial({ color: 0xb0703a, roughness: 0.35, metalness: 0.85 });
  M.ground = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1.0, metalness: 0.0 });
  M.apron = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, metalness: 0.0 });
  M.building = new THREE.MeshStandardMaterial({ color: 0xcfccc2, roughness: 0.85 });
  M.building2 = new THREE.MeshStandardMaterial({ color: 0xb4b1a6, roughness: 0.85 });
  M.roof = new THREE.MeshStandardMaterial({ color: 0x8f8d86, roughness: 0.9 });
  M.tank = new THREE.MeshStandardMaterial({ color: 0xe8e9e6, roughness: 0.5, metalness: 0.1 });
  M.tree = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1.0 });
  M.bush = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1.0 });
  M.waterTower = new THREE.MeshStandardMaterial({ color: 0xd8d5cc, roughness: 0.6, metalness: 0.2 });
}

function initSharedGeometries() {
  // (geometry creation happens inside builders; shared ones centralized here)
  (S as any).geo = {
    tree: (() => { const g = new THREE.ConeGeometry(2.6, 11, 7); g.translate(0, 5.5, 0); return g; })(),
    bush: (() => { const g = new THREE.IcosahedronGeometry(1.7, 0); g.scale(1, 0.62, 1); g.translate(0, 1.0, 0); return g; })(),
  };
}

// ---------- procedural textures ----------
function makeS1Texture(): THREE.CanvasTexture {
  return canvasTexture(1024, 512, (ctx, w, h) => {
    ctx.fillStyle = '#f2f3f5'; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = 'rgba(0,0,0,0.05)'; ctx.lineWidth = 2;
    for (let x = 0; x < w; x += 128) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
    for (let y = 0; y < h; y += 64) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }
    // dark bands top & bottom
    ctx.fillStyle = '#26282b';
    ctx.fillRect(0, 0, w, 14); ctx.fillRect(0, h - 14, w, 14);
    // US flag
    const fx = w * 0.66, fy = h * 0.30, fw = 150, fh = 88;
    ctx.fillStyle = '#fff'; ctx.fillRect(fx, fy, fw, fh);
    ctx.fillStyle = '#b22234';
    for (let i = 0; i < 7; i++) ctx.fillRect(fx, fy + i * (fh / 7), fw, fh / 13);
    ctx.fillStyle = '#3c3b6e'; ctx.fillRect(fx, fy, fw * 0.42, fh * 0.55);
    ctx.fillStyle = '#fff';
    for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) {
      ctx.beginPath(); ctx.arc(fx + 8 + c * (fw * 0.42 - 14) / 4, fy + 8 + r * (fh * 0.55 - 14) / 3, 2.2, 0, 7); ctx.fill();
    }
    // vertical SPACEX lettering
    ctx.save();
    ctx.translate(w * 0.30, h * 0.5);
    ctx.rotate(-Math.PI / 2);
    ctx.fillStyle = '#15161a';
    ctx.font = 'bold 64px Arial, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('SPACEX', 0, 0);
    ctx.restore();
    ctx.fillStyle = 'rgba(0,0,0,0.35)';
    ctx.font = 'bold 26px Arial, sans-serif';
    ctx.fillText('FALCON 9', w * 0.30, h * 0.06);
  });
}
function makeS2Texture(): THREE.CanvasTexture {
  return canvasTexture(1024, 256, (ctx, w, h) => {
    ctx.fillStyle = '#f2f3f5'; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#26282b'; ctx.fillRect(0, 0, w, 10); ctx.fillRect(0, h - 10, w, 10);
    const fx = w * 0.60, fy = h * 0.28, fw = 130, fh = 74;
    ctx.fillStyle = '#fff'; ctx.fillRect(fx, fy, fw, fh);
    ctx.fillStyle = '#b22234';
    for (let i = 0; i < 7; i++) ctx.fillRect(fx, fy + i * (fh / 7), fw, fh / 13);
    ctx.fillStyle = '#3c3b6e'; ctx.fillRect(fx, fy, fw * 0.42, fh * 0.55);
    ctx.fillStyle = '#15161a';
    ctx.font = 'bold 58px Arial, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('FALCON 9', w * 0.32, h * 0.52);
  });
}
function makeGlowTexture(): THREE.CanvasTexture {
  return canvasTexture(128, 128, (ctx, w, h) => {
    const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.25, 'rgba(255,230,180,0.85)');
    g.addColorStop(0.6, 'rgba(255,150,50,0.25)');
    g.addColorStop(1, 'rgba(255,120,30,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  });
}
function makeCloudTexture(): THREE.CanvasTexture {
  return canvasTexture(256, 256, (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    for (let i = 0; i < 14; i++) {
      const x = w * (0.25 + rand() * 0.5), y = h * (0.35 + rand() * 0.3), r = 20 + rand() * 45;
      const g = ctx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, 'rgba(255,255,255,0.55)');
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
    }
  });
}
function makeGroundTexture(): THREE.CanvasTexture {
  const GX0 = -250000, GW = 256000, GZ0 = -200000, GD = 400000;
  const tex = canvasTexture(2048, 2048, (ctx, w, h) => {
    const px = (x: number) => ((x - GX0) / GW) * w;
    const pz = (z: number) => ((z - GZ0) / GD) * h;
    ctx.fillStyle = '#4c5c33'; ctx.fillRect(0, 0, w, h);
    const palette = ['#3d5029', '#556b38', '#5f7440', '#6d7a45', '#7a7a4d', '#8a8355', '#43552c'];
    for (let i = 0; i < 5000; i++) {
      ctx.fillStyle = palette[(rand() * palette.length) | 0];
      ctx.globalAlpha = 0.05 + rand() * 0.10;
      const x = rand() * w, y = rand() * h, r = 8 + rand() * 90;
      ctx.beginPath(); ctx.ellipse(x, y, r, r * (0.4 + rand() * 0.6), rand() * 3, 0, 7); ctx.fill();
    }
    ctx.globalAlpha = 1;
    // concrete corridor around pad
    ctx.fillStyle = '#8f8f8a';
    ctx.beginPath(); ctx.ellipse(px(0), pz(0), px(900) - px(0), (pz(900) - pz(0)), 0, 0, 7); ctx.fill();
    // crawlerway
    ctx.strokeStyle = '#7d7d78'; ctx.lineCap = 'round';
    ctx.lineWidth = (26 / GW) * w;
    ctx.beginPath(); ctx.moveTo(px(0), pz(0)); ctx.lineTo(px(-6000), pz(0)); ctx.lineTo(px(-12000), pz(2500)); ctx.stroke();
    // beach road
    ctx.lineWidth = (16 / GW) * w;
    ctx.beginPath(); ctx.moveTo(px(5800), pz(1200)); ctx.lineTo(px(-8000), pz(1200)); ctx.stroke();
    // buildings apron
    ctx.fillStyle = '#9a9a94';
    ctx.fillRect(px(200), pz(-1500), px(4200) - px(200), pz(1500) - pz(-1500));
    // beach sand near shoreline (right edge)
    const grad = ctx.createLinearGradient(px(4200), 0, px(6000), 0);
    grad.addColorStop(0, 'rgba(201,180,138,0)');
    grad.addColorStop(1, 'rgba(201,180,138,0.95)');
    ctx.fillStyle = grad;
    ctx.fillRect(px(4200), 0, px(6000) - px(4200), h);
  });
  tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
  return tex;
}
function makeApronTexture(): THREE.CanvasTexture {
  return canvasTexture(1024, 1024, (ctx, w, h) => {
    ctx.fillStyle = '#a4a4a0'; ctx.fillRect(0, 0, w, h);
    for (let i = 0; i < 2500; i++) {
      ctx.fillStyle = rand() > 0.5 ? 'rgba(0,0,0,0.05)' : 'rgba(255,255,255,0.05)';
      ctx.fillRect(rand() * w, rand() * h, 2 + rand() * 4, 2 + rand() * 4);
    }
    ctx.strokeStyle = 'rgba(0,0,0,0.28)'; ctx.lineWidth = 3;
    for (let i = 0; i <= 8; i++) {
      const p = (i / 8) * w;
      ctx.beginPath(); ctx.moveTo(p, 0); ctx.lineTo(p, h); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, p); ctx.lineTo(w, p); ctx.stroke();
    }
    // scorch mark under rocket
    const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w * 0.09);
    g.addColorStop(0, 'rgba(30,25,20,0.75)');
    g.addColorStop(1, 'rgba(30,25,20,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  });
}

// ============================================================
// 5. WORLD GENERATION
// ============================================================
function buildSky() {
  const geo = new THREE.SphereGeometry(4e6, 48, 24);
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    uniforms: {
      uSunDir: { value: SUN_DIR.clone() },
      uAlt: { value: 0 },
      uTime: { value: 0 },
    },
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: `
      uniform vec3 uSunDir;
      uniform float uAlt;
      uniform float uTime;
      varying vec3 vDir;
      float hash13(vec3 p) {
        p = fract(p * 0.1031);
        p += dot(p, p.zyx + 31.32);
        return fract((p.x + p.y) * p.z);
      }
      void main() {
        vec3 dir = normalize(vDir);
        float elev = dir.y;
        vec3 zen = vec3(0.10, 0.27, 0.62);
        vec3 hor = vec3(0.72, 0.80, 0.90);
        float t = pow(clamp(elev, 0.0, 1.0), 0.55);
        vec3 sky = mix(hor, zen, t);
        sky = mix(vec3(0.32, 0.36, 0.42), sky, smoothstep(-0.10, 0.015, elev));
        float sd = dot(dir, uSunDir);
        float disc = smoothstep(0.999930, 0.999989, sd);
        float corona = pow(max(sd, 0.0), 900.0) * 0.9 + pow(max(sd, 0.0), 18.0) * 0.10;
        sky += vec3(1.0, 0.93, 0.78) * (disc * 6.0 + corona);
        float dark = 0.97 * smoothstep(40000.0, 110000.0, uAlt);
        sky = mix(sky, vec3(0.004, 0.006, 0.012), clamp(dark, 0.0, 1.0));
        // stars
        float starAlpha = smoothstep(60000.0, 95000.0, uAlt);
        if (starAlpha > 0.001) {
          vec3 sp = dir * 260.0;
          vec3 cell = floor(sp);
          float hsh = hash13(cell);
          vec3 c = fract(sp) - 0.5;
          float d = length(c);
          float star = smoothstep(0.9975, 1.0, hsh) * smoothstep(0.45, 0.05, d);
          star *= 0.65 + 0.35 * sin(uTime * 2.5 + hsh * 40.0);
          vec3 starCol = mix(vec3(0.75, 0.82, 1.0), vec3(1.0, 0.88, 0.7), hash13(cell + 7.0));
          sky += starCol * star * starAlpha * 1.6;
        }
        gl_FragColor = vec4(sky, 1.0);
      }`,
  });
  const sky = new THREE.Mesh(geo, mat);
  sky.frustumCulled = false;
  sky.renderOrder = -10;
  S.scene!.add(sky);
  S.sky = sky;
  S.skyMat = mat;
}

function buildGroundAndOcean() {
  const scene = S.scene!;
  const groundTex = makeGroundTexture();
  S.mats.ground.map = groundTex;
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(256000, 400000), S.mats.ground);
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(-122000, -0.4, 0);
  ground.receiveShadow = true;
  scene.add(ground);

  // beach slope
  const slope = new THREE.Mesh(new THREE.PlaneGeometry(760, 400000), new THREE.MeshStandardMaterial({ color: 0xc9b48a, roughness: 1 }));
  slope.rotation.x = -Math.PI / 2;
  slope.rotation.z = Math.atan2(6.6, 700);
  slope.position.set(5650, -3.7, 0);
  slope.receiveShadow = true;
  scene.add(slope);

  // ocean
  const oceanMat = new THREE.ShaderMaterial({
    fog: false,
    uniforms: {
      uTime: { value: 0 },
      uSunDir: { value: SUN_DIR.clone() },
      uFogColor: { value: FOG_COLOR.clone() },
      uFogNear: { value: 4000 },
      uFogFar: { value: 200000 },
    },
    vertexShader: `
      varying vec3 vWorld;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorld = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: `
      uniform float uTime;
      uniform vec3 uSunDir;
      uniform vec3 uFogColor;
      uniform float uFogNear;
      uniform float uFogFar;
      varying vec3 vWorld;
      void main() {
        vec3 p = vWorld;
        float w = sin(p.x * 0.08 + uTime * 1.2) * 0.5
                + sin(p.z * 0.11 - uTime * 0.9) * 0.3
                + sin((p.x + p.z) * 0.05 + uTime * 0.6) * 0.4;
        vec3 n = normalize(vec3(w * 0.09, 1.0, cos(p.x * 0.06 + uTime * 0.8) * 0.05 + w * 0.04));
        vec3 V = normalize(cameraPosition - p);
        float fres = pow(1.0 - max(dot(n, V), 0.0), 3.0);
        vec3 deep = vec3(0.012, 0.07, 0.14);
        vec3 shallow = vec3(0.06, 0.24, 0.32);
        float shore = smoothstep(14000.0, 6200.0, p.x);
        vec3 base = mix(deep, shallow, shore);
        vec3 skyRef = vec3(0.45, 0.58, 0.72);
        vec3 col = mix(base, skyRef, clamp(fres * 0.85 + 0.08, 0.0, 1.0));
        vec3 R = reflect(-uSunDir, n);
        float spec = pow(max(dot(R, V), 0.0), 700.0) * 4.0;
        col += vec3(1.0, 0.95, 0.85) * spec;
        float d = distance(cameraPosition, p);
        col = mix(col, uFogColor, smoothstep(uFogNear, uFogFar, d));
        gl_FragColor = vec4(col, 1.0);
      }`,
  });
  const ocean = new THREE.Mesh(new THREE.PlaneGeometry(300000, 400000), oceanMat);
  ocean.rotation.x = -Math.PI / 2;
  ocean.position.set(155400, -6, 0);
  scene.add(ocean);
  S.oceanMat = oceanMat;

  // clouds
  const cloudTex = makeCloudTexture();
  for (let i = 0; i < 14; i++) {
    const mat = new THREE.SpriteMaterial({ map: cloudTex, transparent: true, opacity: 0.35 + rand() * 0.25, depthWrite: false, fog: true });
    const sp = new THREE.Sprite(mat);
    const sc = 9000 + rand() * 22000;
    sp.scale.set(sc, sc * 0.42, 1);
    sp.position.set(-180000 + rand() * 380000, 2500 + rand() * 7000, -170000 + rand() * 340000);
    scene.add(sp);
  }
}

function buildVegetation() {
  const scene = S.scene!;
  const excluded = [
    { x: -3500, z: 300, r: 400 },
    { x: 800, z: 350, r: 200 }, { x: 950, z: 430, r: 200 },
    { x: 1500, z: -600, r: 150 },
    { x: 1200, z: -1000, r: 150 }, { x: 2200, z: 900, r: 150 }, { x: 2600, z: -700, r: 150 },
  ];
  function clearOf(x: number, z: number): boolean {
    if (Math.hypot(x, z) < 550) return false;
    if (x > 5200) return false;
    for (const e of excluded) if (Math.hypot(x - e.x, z - e.z) < e.r) return false;
    if (Math.abs(z) < 45 && x < 800 && x > -14000) return false;
    if (Math.abs(z - 1200) < 40 && x < 5200) return false;
    if (x > 0 && x < 4600 && Math.abs(z) < 1700) return false;
    return true;
  }
  const treeCount = 4200;
  const trees = new THREE.InstancedMesh((S as any).geo.tree, S.mats.tree, treeCount);
  const dummy = new THREE.Object3D();
  const col = new THREE.Color();
  let placed = 0, guard = 0;
  while (placed < treeCount && guard++ < treeCount * 20) {
    const x = -30000 + rand() * 62000;
    const z = -30000 + rand() * 60000;
    if (!clearOf(x, z)) continue;
    dummy.position.set(x, -0.3, z);
    dummy.rotation.y = rand() * Math.PI * 2;
    dummy.scale.setScalar(0.7 + rand() * 1.1);
    dummy.updateMatrix();
    trees.setMatrixAt(placed, dummy.matrix);
    col.setHSL(0.26 + rand() * 0.05, 0.35 + rand() * 0.2, 0.16 + rand() * 0.12);
    trees.setColorAt(placed, col);
    placed++;
  }
  trees.count = placed;
  trees.instanceMatrix.needsUpdate = true;
  if (trees.instanceColor) trees.instanceColor.needsUpdate = true;
  scene.add(trees);

  const bushCount = 5200;
  const bushes = new THREE.InstancedMesh((S as any).geo.bush, S.mats.bush, bushCount);
  placed = 0; guard = 0;
  while (placed < bushCount && guard++ < bushCount * 20) {
    const x = -40000 + rand() * 90000;
    const z = -40000 + rand() * 80000;
    if (!clearOf(x, z)) continue;
    dummy.position.set(x, -0.3, z);
    dummy.rotation.y = rand() * Math.PI * 2;
    dummy.scale.setScalar(0.6 + rand() * 1.4);
    dummy.updateMatrix();
    bushes.setMatrixAt(placed, dummy.matrix);
    col.setHSL(0.22 + rand() * 0.07, 0.3 + rand() * 0.25, 0.2 + rand() * 0.14);
    bushes.setColorAt(placed, col);
    placed++;
  }
  bushes.count = placed;
  bushes.instanceMatrix.needsUpdate = true;
  if (bushes.instanceColor) bushes.instanceColor.needsUpdate = true;
  scene.add(bushes);
}

function buildBuildings() {
  const scene = S.scene!;
  // VAB
  const vab = new THREE.Group();
  const vabBody = new THREE.Mesh(new THREE.BoxGeometry(218, 160, 156), S.mats.building);
  vabBody.position.y = 80;
  vabBody.castShadow = true; vabBody.receiveShadow = true;
  vab.add(vabBody);
  const vabRoof = new THREE.Mesh(new THREE.BoxGeometry(222, 6, 160), S.mats.roof);
  vabRoof.position.y = 163;
  vab.add(vabRoof);
  const vabDoor = new THREE.Mesh(new THREE.BoxGeometry(10, 24, 4), S.mats.steelDark);
  vabDoor.position.set(0, 12, 79);
  vab.add(vabDoor);
  vab.position.set(-3500, 0, 300);
  scene.add(vab);

  // low buildings
  const spots: [number, number, number, number, number][] = [
    [1200, -900, 60, 10, 40], [1500, 700, 80, 14, 50], [2200, 900, 50, 8, 30],
    [2600, -700, 90, 12, 60], [3200, 200, 70, 9, 45], [-1200, -1500, 60, 12, 40],
    [-2200, 1400, 85, 10, 50], [800, 1600, 55, 7, 35],
  ];
  for (const [x, z, w, h, d] of spots) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), rand() > 0.5 ? S.mats.building : S.mats.building2);
    b.position.set(x, h / 2, z);
    b.castShadow = true; b.receiveShadow = true;
    scene.add(b);
    const roof = new THREE.Mesh(new THREE.BoxGeometry(w + 2, 1.5, d + 2), S.mats.roof);
    roof.position.set(x, h + 0.7, z);
    scene.add(roof);
  }

  // propellant spheres
  for (const [x, z] of [[800, 350], [950, 430]] as [number, number][]) {
    const base = new THREE.Mesh(new THREE.CylinderGeometry(20, 22, 3, 24), S.mats.concrete);
    base.position.set(x, 1.5, z);
    scene.add(base);
    const sph = new THREE.Mesh(new THREE.SphereGeometry(16, 32, 24), S.mats.tank);
    sph.position.set(x, 19, z);
    sph.castShadow = true;
    scene.add(sph);
  }

  // water tower
  const wt = new THREE.Group();
  const legGeo = new THREE.CylinderGeometry(0.5, 0.5, 30, 8);
  for (const [lx, lz] of [[-4, -4], [4, -4], [-4, 4], [4, 4]] as [number, number][]) {
    const leg = new THREE.Mesh(legGeo, S.mats.steel);
    leg.position.set(lx, 15, lz);
    wt.add(leg);
  }
  const tank = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 12, 24), S.mats.waterTower);
  tank.position.y = 36;
  tank.castShadow = true;
  wt.add(tank);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(9, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), S.mats.waterTower);
  cap.position.y = 42;
  wt.add(cap);
  wt.position.set(1500, 0, -600);
  scene.add(wt);
}

function buildPad() {
  const scene = S.scene!;
  const g = new THREE.Group();

  const apron = new THREE.Mesh(new THREE.PlaneGeometry(3200, 3200), S.mats.apron);
  apron.rotation.x = -Math.PI / 2;
  apron.position.y = 0.05;
  apron.receiveShadow = true;
  g.add(apron);

  const deck = new THREE.Mesh(new THREE.BoxGeometry(80, 2.5, 80), S.mats.concrete);
  deck.position.y = -1.25 + 0.05;
  deck.receiveShadow = true; deck.castShadow = true;
  g.add(deck);

  // flame trench
  const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(48, 1, 10), S.mats.concreteDark);
  trenchFloor.position.y = -6.4;
  g.add(trenchFloor);
  for (const sz of [-1, 1]) {
    const wall = new THREE.Mesh(new THREE.BoxGeometry(48, 6.5, 1), S.mats.concrete);
    wall.position.set(0, -3.2, sz * 5);
    wall.receiveShadow = true;
    g.add(wall);
  }
  for (const sx of [-1, 1]) {
    const cap = new THREE.Mesh(new THREE.BoxGeometry(1, 6.5, 11), S.mats.concrete);
    cap.position.set(sx * 24.5, -3.2, 0);
    g.add(cap);
  }
  // hold-down posts
  for (const [hx, hz] of [[-3, -3], [3, -3], [-3, 3], [3, 3]] as [number, number][]) {
    const post = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.4, 1.2), S.mats.steelDark);
    post.position.set(hx, 0.7, hz);
    g.add(post);
  }
  scene.add(g);
}

function buildTower() {
  const scene = S.scene!;
  const g = new THREE.Group();
  const lattice = new THREE.Mesh(latticeGeometry(9, 84, 9, 6, 0.28), S.mats.steel);
  lattice.position.y = 0;
  lattice.castShadow = true; lattice.receiveShadow = true;
  g.add(lattice);
  for (const y of [28, 52, 76]) {
    const plat = new THREE.Mesh(new THREE.BoxGeometry(10.5, 0.6, 10.5), S.mats.steelDark);
    plat.position.y = y;
    plat.castShadow = true;
    g.add(plat);
  }
  // umbilical arm + white room
  const arm = new THREE.Mesh(new THREE.BoxGeometry(13, 1.3, 1.3), S.mats.steel);
  arm.position.set(10.5, 60, 0);
  arm.castShadow = true;
  g.add(arm);
  const room = new THREE.Mesh(new THREE.BoxGeometry(2.6, 3.4, 2.6), S.mats.building);
  room.position.set(16.4, 59.5, 0);
  room.castShadow = true;
  g.add(room);
  // lightning mast on tower top
  const mastTop = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 6, 6), S.mats.copper);
  mastTop.position.y = 87;
  g.add(mastTop);
  g.position.set(-14, 0, 0);
  scene.add(g);
  return g;
}

function buildLightningMasts() {
  const scene = S.scene!;
  const tops: THREE.Vector3[] = [];
  const positions: [number, number][] = [[30, 30], [30, -30], [-30, -32]];
  for (const [x, z] of positions) {
    const mast = new THREE.Mesh(latticeGeometry(2.4, 92, 2.4, 5, 0.16), S.mats.steel);
    mast.position.set(x, 0, z);
    mast.castShadow = true;
    scene.add(mast);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.9, 12, 8), S.mats.copper);
    tip.position.set(x, 92.8, z);
    scene.add(tip);
    tops.push(new THREE.Vector3(x, 92.5, z));
  }
  // wires mast -> tower top, and mast -> mast
  const wireMat = new THREE.LineBasicMaterial({ color: 0x2c2f33, transparent: true, opacity: 0.85 });
  const towerTop = new THREE.Vector3(-14, 90.5, 0);
  const wires: [THREE.Vector3, THREE.Vector3][] = [];
  for (const t of tops) wires.push([t, towerTop]);
  wires.push([tops[0], tops[1]], [tops[1], tops[2]], [tops[0], tops[2]]);
  for (const [a, b] of wires) {
    const mid = a.clone().add(b).multiplyScalar(0.5);
    mid.y -= a.distanceTo(b) * 0.06;
    const curve = new THREE.QuadraticBezierCurve3(a, mid, b);
    const geo = new THREE.BufferGeometry().setFromPoints(curve.getPoints(24));
    scene.add(new THREE.Line(geo, wireMat));
  }
}

function buildRocket() {
  const s1Tex = makeS1Texture();
  const s2Tex = makeS2Texture();
  const M: Record<string, THREE.Material> = {
    body: new THREE.MeshStandardMaterial({ map: s1Tex, roughness: 0.38, metalness: 0.08 }),
    s2: new THREE.MeshStandardMaterial({ map: s2Tex, roughness: 0.38, metalness: 0.08 }),
    interstage: new THREE.MeshStandardMaterial({ color: 0xd6d9dc, roughness: 0.5, metalness: 0.15 }),
    fairing: new THREE.MeshStandardMaterial({ color: 0xe4e7ea, roughness: 0.42, metalness: 0.08 }),
    engine: new THREE.MeshStandardMaterial({ color: 0x2c2f33, roughness: 0.55, metalness: 0.75 }),
    nozzle: new THREE.MeshStandardMaterial({ color: 0x5a5d62, roughness: 0.32, metalness: 0.9, side: THREE.DoubleSide }),
    gridfin: new THREE.MeshStandardMaterial({ color: 0x3a3d41, roughness: 0.55, metalness: 0.55 }),
  };
  S.mats.rocket = M;

  const g = new THREE.Group();
  const add = (mesh: THREE.Mesh) => { mesh.castShadow = true; mesh.receiveShadow = true; g.add(mesh); return mesh; };

  // stage 1
  add(new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 41, 48), M.body)).position.y = 20.5;
  // engine deck
  add(new THREE.Mesh(new THREE.CylinderGeometry(1.88, 1.85, 2.2, 48), M.engine)).position.y = 1.1;
  // nozzles: 1 center + 8 ring
  const nozzleGeo = new THREE.CylinderGeometry(0.26, 0.92, 2.4, 14, 1, true);
  nozzleGeo.translate(0, -1.2, 0);
  for (let i = 0; i < 9; i++) {
    const a = (i / 8) * Math.PI * 2;
    const r = i === 0 ? 0 : 1.22;
    const nz = add(new THREE.Mesh(nozzleGeo, M.nozzle));
    nz.position.set(Math.cos(a) * r, 1.6, Math.sin(a) * r);
  }
  // interstage
  add(new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 6, 48), M.interstage)).position.y = 44;
  // grid fins
  const finGeo = new THREE.BoxGeometry(2.4, 1.7, 0.14);
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
    const fin = add(new THREE.Mesh(finGeo, M.gridfin));
    fin.position.set(Math.cos(a) * 2.6, 45.2, Math.sin(a) * 2.6);
    fin.rotation.y = -a + Math.PI / 2;
    fin.rotation.z = 0;
  }
  // stage 2
  add(new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 12, 48), M.s2)).position.y = 53;
  // S2 engine bell (visible below, inside interstage bottom)
  const bell = add(new THREE.Mesh(new THREE.CylinderGeometry(0.34, 1.05, 2.6, 20, 1, true), M.nozzle));
  bell.position.y = 45.6;
  // fairing (lathe)
  const pts: THREE.Vector2[] = [];
  pts.push(new THREE.Vector2(1.85, 0));
  pts.push(new THREE.Vector2(1.85, 2.5));
  pts.push(new THREE.Vector2(1.72, 5.5));
  pts.push(new THREE.Vector2(1.35, 8.2));
  pts.push(new THREE.Vector2(0.85, 10.2));
  pts.push(new THREE.Vector2(0.3, 11.5));
  pts.push(new THREE.Vector2(0.01, 12.0));
  const fairingGeo = new THREE.LatheGeometry(pts, 48);
  add(new THREE.Mesh(fairingGeo, M.fairing)).position.y = 59;

  g.position.set(0, 0, 0);
  S.scene!.add(g);
  S.rocketGroup = g;
}

// ============================================================
// 6. EFFECTS: FLAME, PARTICLES, CONTRAIL
// ============================================================
const PARTICLE_VERT = `
  attribute vec3 aVel;
  attribute float aBirth;
  attribute float aLife;
  attribute float aSize;
  attribute float aSeed;
  attribute float aType;
  uniform float uTime;
  uniform float uScale;
  varying float vT;
  varying float vFade;
  varying float vType;
  varying float vSeed;
  void main() {
    float age = uTime - aBirth;
    float t = clamp(age / aLife, 0.0, 1.0);
    float alive = step(0.0, age) * step(age, aLife);
    float k = 1.1;
    vec3 p = position + aVel * (1.0 - exp(-k * age)) / k;
    float buoy = aType < 1.5 ? 0.10 : 0.05;
    p.y += buoy * age * age;
    float s = aSeed * 6.2831;
    float turb = 1.2 + age * 0.9;
    p.x += sin(age * 0.9 + s) * turb;
    p.z += cos(age * 0.7 + s * 1.31) * turb;
    p += vec3(2.2, 0.0, 0.8) * age;
    float size = aSize * (aType > 1.5 ? (1.0 - t * 0.4) : (0.5 + t * 2.4));
    vT = t;
    vFade = alive * smoothstep(0.0, 0.06, t) * (1.0 - smoothstep(0.5, 1.0, t));
    vType = aType;
    vSeed = aSeed;
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_PointSize = size * uScale / max(1.0, -mv.z);
    gl_Position = projectionMatrix * mv;
  }`;
const PARTICLE_FRAG = `
  precision highp float;
  varying float vT;
  varying float vFade;
  varying float vType;
  varying float vSeed;
  void main() {
    vec2 c = gl_PointCoord - 0.5;
    float d = length(c);
    float a = smoothstep(0.5, 0.08, d);
    float n = fract(sin(dot(gl_PointCoord * (vSeed + 1.0), vec2(12.9898, 78.233))) * 43758.5453);
    a *= 0.72 + 0.28 * n;
    vec3 col;
    float aScale;
    if (vType < 0.5) {
      col = vec3(0.94, 0.95, 0.97);
      aScale = 0.50;
    } else if (vType < 1.5) {
      col = mix(vec3(0.96, 0.95, 0.93), vec3(0.40, 0.39, 0.40), smoothstep(0.0, 0.35, vT));
      aScale = 0.42;
    } else {
      col = mix(vec3(1.0, 0.98, 0.92), vec3(0.96, 0.97, 1.0), vT);
      aScale = 0.26;
    }
    gl_FragColor = vec4(col, a * vFade * aScale);
  }`;
const FLAME_VERT = `
  attribute vec3 aVel;
  attribute float aBirth;
  attribute float aLife;
  attribute float aSize;
  attribute float aSeed;
  uniform float uTime;
  uniform float uScale;
  varying float vT;
  varying float vFade;
  void main() {
    float age = uTime - aBirth;
    float t = clamp(age / aLife, 0.0, 1.0);
    float alive = step(0.0, age) * step(age, aLife);
    vec3 p = position + aVel * age;
    vT = t;
    vFade = alive;
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_PointSize = aSize * (1.0 - t * 0.6) * uScale / max(1.0, -mv.z);
    gl_Position = projectionMatrix * mv;
  }`;
const FLAME_FRAG = `
  precision highp float;
  varying float vT;
  varying float vFade;
  void main() {
    vec2 c = gl_PointCoord - 0.5;
    float d = length(c);
    float a = smoothstep(0.5, 0.05, d) * vFade;
    vec3 col = mix(vec3(1.0, 0.97, 0.9), vec3(1.0, 0.55, 0.15), smoothstep(0.0, 0.5, vT));
    col = mix(col, vec3(0.9, 0.2, 0.02), smoothstep(0.5, 1.0, vT));
    gl_FragColor = vec4(col * (3.0 - vT * 2.0), a);
  }`;

function createParticleSystem(count: number, vertexShader: string, fragmentShader: string, blending: THREE.Blending): {
  points: THREE.Points; cursor: number;
  pos: THREE.BufferAttribute; vel: THREE.BufferAttribute; birth: THREE.BufferAttribute;
  life: THREE.BufferAttribute; size: THREE.BufferAttribute; seed: THREE.BufferAttribute; type: THREE.BufferAttribute;
  mat: THREE.ShaderMaterial;
} {
  const geo = new THREE.BufferGeometry();
  const pos = new THREE.BufferAttribute(new Float32Array(count * 3), 3).setUsage(THREE.DynamicDrawUsage);
  const vel = new THREE.BufferAttribute(new Float32Array(count * 3), 3).setUsage(THREE.DynamicDrawUsage);
  const birth = new THREE.BufferAttribute(new Float32Array(count).fill(-1e9), 1).setUsage(THREE.DynamicDrawUsage);
  const life = new THREE.BufferAttribute(new Float32Array(count).fill(1), 1).setUsage(THREE.DynamicDrawUsage);
  const size = new THREE.BufferAttribute(new Float32Array(count).fill(1), 1).setUsage(THREE.DynamicDrawUsage);
  const seed = new THREE.BufferAttribute(new Float32Array(count).fill(0), 1).setUsage(THREE.DynamicDrawUsage);
  const type = new THREE.BufferAttribute(new Float32Array(count).fill(0), 1).setUsage(THREE.DynamicDrawUsage);
  for (let i = 0; i < count; i++) seed.array[i] = rand();
  geo.setAttribute('position', pos);
  geo.setAttribute('aVel', vel);
  geo.setAttribute('aBirth', birth);
  geo.setAttribute('aLife', life);
  geo.setAttribute('aSize', size);
  geo.setAttribute('aSeed', seed);
  geo.setAttribute('aType', type);
  const mat = new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uScale: { value: 600 } },
    vertexShader, fragmentShader,
    transparent: true, depthWrite: false, blending,
  });
  const points = new THREE.Points(geo, mat);
  points.frustumCulled = false;
  S.scene!.add(points);
  S.particleMats.push(mat);
  return { points, cursor: 0, pos, vel, birth, life, size, seed, type, mat };
}

function initEffects() {
  const scene = S.scene!;
  const glowTex = makeGlowTexture();
  (S as any).glowTex = glowTex;

  // flame core (bright cylinder, additive shader)
  const flameVert = `
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
  const flameFrag = `
    uniform float uTime;
    uniform float uIntensity;
    varying vec2 vUv;
    void main() {
      float t = vUv.y;
      float flick = 0.85 + 0.15 * sin(uTime * 47.0 + t * 22.0) * sin(uTime * 31.0 + t * 9.0);
      vec3 col = mix(vec3(1.0, 0.5, 0.12), vec3(1.0, 0.96, 0.85), (1.0 - t) * (1.0 - t));
      float a = pow(1.0 - t, 1.4) * flick * uIntensity;
      gl_FragColor = vec4(col * (2.5 + 5.0 * (1.0 - t)), a);
    }`;
  const mkFlame = (r0: number, r1: number, op: number) => {
    const mat = new THREE.ShaderMaterial({
      uniforms: { uTime: { value: 0 }, uIntensity: { value: 1 } },
      vertexShader: flameVert, fragmentShader: flameFrag,
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    });
    const geo = new THREE.CylinderGeometry(r1, r0, 1, 20, 1, true);
    geo.translate(0, 0.5, 0);
    const mesh = new THREE.Mesh(geo, mat);
    mesh.frustumCulled = false;
    return mesh;
  };
  S.flameCore = mkFlame(1.5, 0.8, 1);
  S.flameOuter = mkFlame(2.4, 6.5, 1);
  S.rocketGroup!.add(S.flameCore);
  S.rocketGroup!.add(S.flameOuter);

  // mach diamonds
  for (let i = 0; i < 6; i++) {
    const mat = new THREE.SpriteMaterial({
      map: glowTex, color: 0xfff2cc, transparent: true,
      blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const sp = new THREE.Sprite(mat);
    sp.scale.set(4.5, 1.6, 1);
    sp.position.y = -(5 + i * 8);
    S.rocketGroup!.add(sp);
    S.machDiamonds.push(sp);
  }
  // nozzle glow
  const glowMat = new THREE.SpriteMaterial({
    map: glowTex, color: 0xffd9a0, transparent: true,
    blending: THREE.AdditiveBlending, depthWrite: false,
  });
  S.plumeGlow = new THREE.Sprite(glowMat);
  S.plumeGlow.scale.set(26, 26, 1);
  S.plumeGlow.position.y = -2;
  S.rocketGroup!.add(S.plumeGlow);

  // flickering plume light
  const pl = new THREE.PointLight(0xffa050, 90000, 350, 2);
  pl.position.y = -3;
  S.rocketGroup!.add(pl);
  S.plumeLight = pl;

  // particle systems
  S.particleSystems = [
    createParticleSystem(9000, PARTICLE_VERT, PARTICLE_FRAG, THREE.NormalBlending), // steam + smoke + contrail puffs
    createParticleSystem(900, FLAME_VERT, FLAME_FRAG, THREE.AdditiveBlending),      // flame spray
  ];

  // contrail ribbon
  const positions = new Float32Array(TRAIL_MAX * 2 * 3);
  const alphas = new Float32Array(TRAIL_MAX * 2);
  const indices: number[] = [];
  for (let i = 0; i < TRAIL_MAX - 1; i++) {
    const a = i * 2;
    indices.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute('aAlpha', new THREE.BufferAttribute(alphas, 1).setUsage(THREE.DynamicDrawUsage));
  geo.setIndex(indices);
  geo.setDrawRange(0, 0);
  const mat = new THREE.ShaderMaterial({
    uniforms: { uOpacity: { value: 0.85 } },
    vertexShader: `
      attribute float aAlpha;
      varying float vA;
      void main() { vA = aAlpha; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform float uOpacity;
      varying float vA;
      void main() { gl_FragColor = vec4(0.94, 0.95, 0.98, vA * uOpacity); }`,
    transparent: true, depthWrite: false,
  });
  const ribbon = new THREE.Mesh(geo, mat);
  ribbon.frustumCulled = false;
  ribbon.renderOrder = 5;
  scene.add(ribbon);
  S.ribbonGeo = geo;
}

function emitParticles(sys: any, count: number,
  px: number, py: number, pz: number,
  vx: number, vy: number, vz: number,
  life: number, size: number, type: number, t: number) {
  const i = sys.cursor;
  sys.cursor = (sys.cursor + 1) % sys.pos.count;
  const i3 = i * 3;
  sys.pos.array[i3] = px + (rand() - 0.5) * 1.6;
  sys.pos.array[i3 + 1] = py + (rand() - 0.5) * 1.6;
  sys.pos.array[i3 + 2] = pz + (rand() - 0.5) * 1.6;
  sys.vel.array[i3] = vx + (rand() - 0.5) * 6;
  sys.vel.array[i3 + 1] = vy + (rand() - 0.5) * 6;
  sys.vel.array[i3 + 2] = vz + (rand() - 0.5) * 6;
  sys.birth.array[i] = t;
  sys.life.array[i] = life * (0.7 + rand() * 0.6);
  sys.size.array[i] = size * (0.7 + rand() * 0.6);
  sys.type.array[i] = type;
  sys.pos.needsUpdate = true; sys.vel.needsUpdate = true;
  sys.birth.needsUpdate = true; sys.life.needsUpdate = true;
  sys.size.needsUpdate = true; sys.type.needsUpdate = true;
}

function updateEffects(dtSim: number) {
  const t = phys.t;
  const g = S.rocketGroup!;
  g.position.set(phys.x, phys.y, 0);
  g.rotation.z = -phys.pitch;
  g.updateMatrixWorld();

  const T = thrustAt(t);
  const thrust01 = T / (TWR * M0 * G0);
  const alt = phys.y;
  const grow = Math.min(1 + alt / 9000, 5);

  // flame meshes
  S.flameCore!.scale.set(1, 24 * grow, 1);
  S.flameOuter!.scale.set(1, 60 * grow, 1);
  const flick = 0.8 + 0.2 * Math.sin(t * 43) * Math.sin(t * 27 + 1.3);
  (S.flameCore!.material as THREE.ShaderMaterial).uniforms.uTime.value = t;
  (S.flameCore!.material as THREE.ShaderMaterial).uniforms.uIntensity.value = thrust01 * flick;
  (S.flameOuter!.material as THREE.ShaderMaterial).uniforms.uTime.value = t;
  (S.flameOuter!.material as THREE.ShaderMaterial).uniforms.uIntensity.value = thrust01 * (0.55 + 0.15 * flick);
  S.flameCore!.visible = S.flameOuter!.visible = thrust01 > 0.01;
  S.machDiamonds.forEach((sp, i) => {
    const s = (0.85 + 0.3 * Math.sin(t * 38 + i * 1.7)) * Math.min(grow, 2.2);
    sp.scale.set(4.5 * s, 1.6 * s, 1);
    sp.position.y = -(5 + i * 8) * Math.min(grow, 1.6);
    (sp.material as THREE.SpriteMaterial).opacity = thrust01 * (0.6 + 0.4 * Math.sin(t * 30 + i * 2.1));
  });
  S.plumeGlow!.scale.setScalar(26 * (0.8 + 0.3 * flick) * Math.min(grow, 2));
  (S.plumeGlow!.material as THREE.SpriteMaterial).opacity = thrust01;
  S.plumeLight!.intensity = thrust01 * (60000 + 45000 * flick);

  // emission points
  const nozzle = S.tmpA.set(0, 0.6, 0);
  g.localToWorld(nozzle);
  const center = rocketCenter(S.tmpB);

  // plume smoke (type 1)
  if (thrust01 > 0.02 && dtSim > 0) {
    const sys = S.particleSystems[0];
    const n = Math.min(14, Math.round(10 * dtSim * thrust01) + 1);
    for (let i = 0; i < n; i++) {
      emitParticles(sys, 0,
        nozzle.x, nozzle.y, nozzle.z,
        (rand() - 0.5) * 30, -(50 + rand() * 60), (rand() - 0.5) * 30,
        4 + rand() * 3, 3.5 + rand() * 3, 1, t);
    }
  }
  // trench steam (type 0): rolls sideways out of the trench
  if (thrust01 > 0.02 && t < BURN_TIME + 25 && dtSim > 0) {
    const sys = S.particleSystems[0];
    const n = Math.min(10, Math.round(7 * dtSim) + 1);
    for (let i = 0; i < n; i++) {
      const side = rand() > 0.5 ? 1 : -1;
      emitParticles(sys, 0,
        side * (22 + rand() * 4), 0.5 + rand() * 1.5, (rand() - 0.5) * 9,
        side * (5 + rand() * 8), 0.6 + rand() * 1.6, (rand() - 0.5) * 4,
        9 + rand() * 5, 12 + rand() * 14, 0, t);
    }
  }
  // contrail puffs (type 2)
  if (alt > 120 && dtSim > 0) {
    const sys = S.particleSystems[0];
    const n = Math.min(4, Math.round(2.2 * dtSim) + 1);
    const vd = S.tmpC.set(phys.vx, phys.vy, 0).normalize();
    for (let i = 0; i < n; i++) {
      emitParticles(sys, 0,
        center.x + vd.x * 6, center.y + vd.y * 6, 0,
        vd.x * 3 + (rand() - 0.5) * 2, vd.y * 3 + (rand() - 0.5) * 2, (rand() - 0.5) * 2,
        50 + rand() * 40, 5 + rand() * 4, 2, t);
    }
  }
  // flame spray (additive)
  if (thrust01 > 0.02 && dtSim > 0) {
    const sys = S.particleSystems[1];
    const n = Math.min(30, Math.round(22 * dtSim) + 1);
    for (let i = 0; i < n; i++) {
      emitParticles(sys, 0,
        nozzle.x, nozzle.y, nozzle.z,
        (rand() - 0.5) * 24, -(90 + rand() * 90), (rand() - 0.5) * 24,
        0.22 + rand() * 0.2, 2.2 + rand() * 2, 0, t);
    }
  }
  for (const m of S.particleMats) m.uniforms.uTime.value = t;

  updateRibbon(t);
}

function updateRibbon(t: number) {
  const geo = S.ribbonGeo!;
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const alp = geo.attributes.aAlpha as THREE.BufferAttribute;
  const n = phys.trail.length;
  const p = S.tmpA, dir = S.tmpB, toCam = S.tmpC, side = S.tmpD;
  const camPos = S.camera!.position;
  for (let i = 0; i < n; i++) {
    const pt = phys.trail[i];
    const age = t - phys.trailTimes[i];
    p.set(pt.x + WIND.x * age, pt.y + WIND.y * age, pt.z + WIND.z * age);
    const pt2 = phys.trail[Math.min(i + 1, n - 1)];
    const pt0 = phys.trail[Math.max(i - 1, 0)];
    dir.set(pt2.x - pt0.x, pt2.y - pt0.y, pt2.z - pt0.z);
    if (dir.lengthSq() < 1e-6) dir.set(0, 1, 0);
    dir.normalize();
    toCam.set(camPos.x - p.x, camPos.y - p.y, camPos.z - p.z);
    side.crossVectors(dir, toCam);
    if (side.lengthSq() < 1e-8) side.set(0, 0, 1);
    side.normalize();
    const w = 0.9 + Math.min(age, 60) * 0.5;
    const i6 = i * 6;
    pos.array[i6] = p.x + side.x * w; pos.array[i6 + 1] = p.y + side.y * w; pos.array[i6 + 2] = p.z + side.z * w;
    pos.array[i6 + 3] = p.x - side.x * w; pos.array[i6 + 4] = p.y - side.y * w; pos.array[i6 + 5] = p.z - side.z * w;
    let a = 0.6 * THREE.MathUtils.smoothstep(age, 0.5, 3) * (1 - THREE.MathUtils.smoothstep(age, 30, 90));
    a *= THREE.MathUtils.smoothstep(pt.y, 8, 55);
    alp.array[i * 2] = a;
    alp.array[i * 2 + 1] = a;
  }
  pos.needsUpdate = true;
  alp.needsUpdate = true;
  geo.setDrawRange(0, Math.max(0, n - 1) * 6);
}

// ============================================================
// 7. CAMERA
// ============================================================
function updateCamera(dt: number) {
  const st = phys.state();
  const base = S.rocketGroup!.position;
  const center = rocketCenter(S.tmpA);

  const v = S.tmpB.set(phys.vx, phys.vy, 0);
  if (v.lengthSq() > 1) v.normalize(); else v.set(0, 1, 0);

  const chasePos = S.tmpC.copy(center).addScaledVector(v, -85);
  chasePos.y -= 12;
  if (chasePos.y < 6) chasePos.y = 6;
  const chaseLook = S.tmpD.copy(center).addScaledVector(v, 30);

  const padPos = new THREE.Vector3(-118, 8, 96);
  const padLook = new THREE.Vector3(0, 40 + base.y * 0.85, 0);

  const targetBlend = THREE.MathUtils.smoothstep(st.alt, 90, 170);
  S.blend += (targetBlend - S.blend) * Math.min(1, dt * 1.6);
  const b = S.blend * S.blend * (3 - 2 * S.blend);

  const desiredPos = padPos.lerp(chasePos, b);
  const desiredLook = padLook.lerp(chaseLook, b);

  const k = 1 - Math.exp(-dt * 3.2);
  S.camPos.lerp(desiredPos, k);
  S.camLook.lerp(desiredLook, k);
  S.camera!.position.copy(S.camPos);
  S.camera!.lookAt(S.camLook);
}

// ============================================================
// 8. UI + INPUT
// ============================================================
function initHUD() {
  const hud = document.createElement('div');
  hud.style.cssText = `
    position: fixed; top: 14px; left: 14px; z-index: 10;
    font-family: 'Courier New', monospace; font-size: 13px; color: #e8f0f8;
    background: rgba(8, 14, 24, 0.62); border: 1px solid rgba(255,255,255,0.18);
    border-radius: 6px; padding: 10px 14px; line-height: 1.55;
    backdrop-filter: blur(3px); user-select: none;
  `;
  hud.innerHTML = `
    <div style="font-weight:bold; letter-spacing:1px; color:#ffd28a;">FALCON 9 · SLC-40 · CAPE CANAVERAL</div>
    <div><span id="hud-tplus">T+ 00:00:00.0</span></div>
    <div>ALT <span id="hud-alt">0.000</span> km &nbsp; VEL <span id="hud-vel">0</span> m/s</div>
    <div>SPD
      <button data-s="1" class="spd">×1</button>
      <button data-s="10" class="spd">×10</button>
      <button data-s="30" class="spd">×30</button>
      <span id="hud-paused" style="display:none; color:#ff7a7a;"> ⏸ PAUSED</span>
    </div>
    <div style="opacity:0.65; font-size:11px;">1/2/3 speed · SPACE pause · R reset</div>
  `;
  document.body.appendChild(hud);
  S.hud.tplus = hud.querySelector('#hud-tplus') as HTMLElement;
  S.hud.alt = hud.querySelector('#hud-alt') as HTMLElement;
  S.hud.vel = hud.querySelector('#hud-vel') as HTMLElement;
  S.hud.paused = hud.querySelector('#hud-paused') as HTMLElement;
  const buttons = hud.querySelectorAll<HTMLButtonElement>('.spd');
  buttons.forEach(btn => {
    btn.style.cssText = `margin-left:6px; padding:1px 8px; font:inherit; cursor:pointer; background:#1c2836; color:#cfe0f0; border:1px solid rgba(255,255,255,0.25); border-radius:4px;`;
    btn.addEventListener('click', () => setViewerSpeed(parseInt(btn.dataset.s!, 10)));
  });
  S.hud.buttons = Array.from(buttons);

  window.addEventListener('keydown', (e: KeyboardEvent) => {
    if (e.key === '1') setViewerSpeed(1);
    else if (e.key === '2') setViewerSpeed(10);
    else if (e.key === '3') setViewerSpeed(30);
    else if (e.key === ' ') { e.preventDefault(); phys.paused = !phys.paused; syncPauseUI(); }
    else if (e.key === 'r' || e.key === 'R') resetFlight();
  });
}

function currentSpeed(): number {
  return phys.viewerSpeed !== null ? phys.viewerSpeed : (phys.t < 10 ? 1 : 10);
}
function setViewerSpeed(s: number) {
  phys.viewerSpeed = s;
  syncSpeedUI();
}
function syncSpeedUI() {
  const cur = currentSpeed();
  (S.hud.buttons as HTMLButtonElement[]).forEach(btn => {
    btn.style.background = parseInt(btn.dataset.s!, 10) === cur ? '#c96a1e' : '#1c2836';
    btn.style.color = parseInt(btn.dataset.s!, 10) === cur ? '#fff' : '#cfe0f0';
  });
}
function syncPauseUI() {
  S.hud.paused.style.display = phys.paused ? 'inline' : 'none';
}
function fmtT(t: number): string {
  const m = Math.floor(t / 60), s = Math.floor(t % 60), d = Math.floor((t % 1) * 10);
  return `T+ ${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}.${d}`;
}
function updateHUD() {
  const st = phys.state();
  S.hud.tplus.textContent = fmtT(st.t);
  S.hud.alt.textContent = (st.alt / 1000).toFixed(3);
  S.hud.vel.textContent = Math.round(st.vel).toString();
}

function resetFlight() {
  phys.reset();
  for (const sys of S.particleSystems) {
    (sys.birth.array as Float32Array).fill(-1e9);
    sys.birth.needsUpdate = true;
    sys.cursor = 0;
  }
  for (const m of S.particleMats) m.uniforms.uTime.value = 0;
  S.ribbonGeo!.setDrawRange(0, 0);
  S.blend = 0;
  S.camPos.set(-118, 8, 96);
  S.camLook.set(0, 42, 0);
  phys.paused = false;
  syncPauseUI();
  syncSpeedUI();
}

// ============================================================
// 9. RESIZE
// ============================================================
function updateParticleScale() {
  const h = S.renderer!.getSize(new THREE.Vector2()).y * S.renderer!.getPixelRatio();
  const scale = h / (2 * Math.tan(THREE.MathUtils.degToRad(S.camera!.fov / 2)));
  for (const m of S.particleMats) m.uniforms.uScale.value = scale;
}
function onResize() {
  const w = window.innerWidth, h = window.innerHeight;
  S.camera!.aspect = w / h;
  S.camera!.updateProjectionMatrix();
  S.renderer!.setSize(w, h);
  S.composer!.setSize(w, h);
  updateParticleScale();
}

// ============================================================
// 10. MAIN LOOP + INIT
// ============================================================
function animate() {
  const dt = Math.min(S.clock!.getDelta(), 1 / 30);
  const st = phys.state();
  if (!phys.paused) {
    phys.step(Math.min(dt, 1 / 30) * st.speed);
  }
  const st2 = phys.state();
  updateEffects(phys.paused ? 0 : Math.min(dt, 1 / 30) * st2.speed);
  updateCamera(dt);

  // sky + fog follow
  S.sky!.position.copy(S.camera!.position);
  S.skyMat!.uniforms.uAlt.value = st2.alt;
  S.skyMat!.uniforms.uTime.value = st2.t;
  const camAlt = S.camera!.position.y;
  const fog = S.scene!.fog as THREE.Fog;
  fog.near = 3000 + camAlt * 0.2;
  fog.far = fog.near + 60000 + camAlt * 1.4;
  if (S.oceanMat) {
    S.oceanMat.uniforms.uTime.value = st2.t;
    S.oceanMat.uniforms.uFogNear.value = fog.near;
    S.oceanMat.uniforms.uFogFar.value = fog.far;
  }
  // sun shadow follows rocket
  const center = rocketCenter(S.tmpA);
  S.sun!.position.copy(center).addScaledVector(SUN_DIR, 500);
  S.sun!.target.position.copy(center);
  S.sun!.target.updateMatrixWorld();

  updateHUD();
  S.composer!.render();
}

function init() {
  initRenderer();
  initLightsAndMaterials();
  initSharedGeometries();
  buildSky();
  buildGroundAndOcean();
  buildVegetation();
  buildBuildings();
  buildPad();
  buildTower();
  buildLightningMasts();
  buildRocket();
  initEffects();
  initHUD();
  updateParticleScale();
  window.addEventListener('resize', onResize);

  (window as any).__scene = S.scene;
  (window as any).__camera = S.camera;
  (window as any).__renderer = S.renderer;

  S.renderer!.setAnimationLoop(animate);
  // first frame
  S.composer!.render();
  (window as any).__ready = true;
}

init();
```