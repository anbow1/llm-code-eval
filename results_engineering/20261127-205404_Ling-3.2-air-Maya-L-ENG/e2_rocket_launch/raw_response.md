```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ============================================================
   1. STATE + PHYSICS CONSTANTS + HELPERS
   ============================================================ */

const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const BURN_TIME = 200;
const THRUST_0 = 1.3 * M0 * G0;
const PAD_TOP = 2.0;          // world y of pad surface
const BASE_REST = 3.5;        // rocket base rest height above ground (hold-downs)
const MAX_TRAIL = 400000;
const TOWER_H = 86;

const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const smoothstep = (a: number, b: number, x: number) => {
  const t = clamp01((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};

function massAt(t: number): number {
  if (t >= BURN_TIME) return M_DRY;
  return M0 - (M0 - M_DRY) * (t / BURN_TIME);
}
function thrustAt(t: number, m: number): number {
  if (t >= BURN_TIME) return 0;
  return Math.min(THRUST_0, 3 * m * G0);
}
function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t <= 150) return 0.5 * smoothstep(10, 150, t);
  return Math.min(0.5 + 0.0012 * (t - 150), 0.78);
}

/* ---------- single central state object ---------- */
const S = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  composer: null as EffectComposer | null,
  bloom: null as UnrealBloomPass | null,
  rocket: null as ReturnType<typeof createRocketSim> | null,
  rocketGroup: null as THREE.Group | null,
  flameGroup: null as THREE.Group | null,
  flameLight: null as THREE.PointLight | null,
  flameCore: null as THREE.Sprite | null,
  flamePlume: null as THREE.Sprite | null,
  machSprites: [] as THREE.Sprite[],
  smoke: null as ReturnType<typeof createSmokeSystem> | null,
  trailLine: null as THREE.Line | null,
  trailPos: null as Float32Array | null,
  sky: null as THREE.Mesh | null,
  cloudSea: null as THREE.Mesh | null,
  sunDir: new THREE.Vector3(0.55, 0.62, 0.45).normalize(),
  wind: new THREE.Vector3(7, 0, 2.5),
  clock: null as THREE.Clock | null,
  camBlend: 0,
  camPos: new THREE.Vector3(120, 6, 170),
  camLook: new THREE.Vector3(0, 30, 0),
  tmpV1: new THREE.Vector3(),
  tmpV2: new THREE.Vector3(),
  ui: null as { t: HTMLElement; alt: HTMLElement; vel: HTMLElement; spd: HTMLElement } | null,
  speedChoice: 0, // 0 = auto
};

/* ---------- the simulated flight (exposed as window.__rocket) ---------- */
interface TrailPoint { x: number; y: number; z: number }
interface RocketSim {
  trail: TrailPoint[];
  paused: boolean;
  reset(): void;
  step(dt: number): void;
  state(): { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number };
}

function createRocketSim(): RocketSim {
  const trail: TrailPoint[] = [];
  let t = 0, h = 0, vx = 0, vy = 0, acc = 0, pitch = 0;

  const sim: RocketSim = {
    trail,
    paused: false,
    reset() {
      t = 0; h = 0; vx = 0; vy = 0; acc = 0; pitch = 0;
      trail.length = 0; // same array object, emptied
    },
    step(dt: number) {
      if (dt <= 0) return;
      const n = Math.max(1, Math.ceil(dt / 0.02)); // fixed substep <= 0.02 s
      const sdt = dt / n;
      for (let i = 0; i < n; i++) {
        const m = massAt(t);
        const T = thrustAt(t, m);
        const g = G0 * (R_EARTH / (R_EARTH + h)) ** 2;
        pitch = pitchAt(t);
        const ay = (T * Math.cos(pitch)) / m - g; // net vertical acceleration
        const ax = (T * Math.sin(pitch)) / m;     // horizontal
        vy += ay * sdt;
        vx += ax * sdt;
        h += vy * sdt;
        // integrate horizontally with updated vertical? semi-implicit ok
        sim_x += vx * sdt;
        if (h < 0) { h = 0; if (vy < 0) vy = 0; } // cannot go below the pad
        t += sdt;
        acc = ay;
      }
      trail.push({ x: sim_x, y: BASE_REST + h, z: 0 });
      if (trail.length > MAX_TRAIL) trail.splice(0, trail.length - MAX_TRAIL);
    },
    state() {
      return { t, alt: h, vel: vy, acc, pitch, speed: Math.hypot(vx, vy) };
    },
  };
  let sim_x = 0;
  // closure fix: use internal x
  const simRef = sim as RocketSim & { _x?: number };
  // redefine step to use local x properly
  sim.step = (dt: number) => {
    if (dt <= 0) return;
    const n = Math.max(1, Math.ceil(dt / 0.02));
    const sdt = dt / n;
    for (let i = 0; i < n; i++) {
      const m = massAt(t);
      const T = thrustAt(t, m);
      const g = G0 * (R_EARTH / (R_EARTH + h)) ** 2;
      pitch = pitchAt(t);
      const ay = (T * Math.cos(pitch)) / m - g;
      const ax = (T * Math.sin(pitch)) / m;
      vy += ay * sdt;
      vx += ax * sdt;
      h += vy * sdt;
      sim_x += vx * sdt;
      if (h < 0) { h = 0; if (vy < 0) vy = 0; }
      t += sdt;
      acc = ay;
    }
    trail.push({ x: sim_x, y: BASE_REST + h, z: 0 });
    if (trail.length > MAX_TRAIL) trail.splice(0, trail.length - MAX_TRAIL);
  };
  void simRef;
  return sim;
}

/* ============================================================
   2. PROCEDURAL TEXTURES (canvas)
   ============================================================ */

function makeCanvas(w: number, h: number): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return [c, c.getContext('2d')!];
}
function toTexture(c: HTMLCanvasElement, repeat = false): THREE.CanvasTexture {
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  if (repeat) { tex.wrapS = tex.wrapT = THREE.RepeatWrapping; }
  return tex;
}
function hashNoise(x: number, y: number, seed: number): number {
  let h = Math.sin(x * 127.1 + y * 311.7 + seed * 74.7) * 43758.5453;
  return h - Math.floor(h);
}
function valueNoise(x: number, y: number, seed: number): number {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hashNoise(xi, yi, seed), b = hashNoise(xi + 1, yi, seed);
  const c = hashNoise(xi, yi + 1, seed), d = hashNoise(xi + 1, yi + 1, seed);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm(x: number, y: number, seed: number, oct = 4): number {
  let s = 0, amp = 0.5, f = 1;
  for (let i = 0; i < oct; i++) { s += amp * valueNoise(x * f, y * f, seed + i * 13.7); amp *= 0.5; f *= 2.03; }
  return s;
}

function concreteTexture(): THREE.CanvasTexture {
  const [c, g] = makeCanvas(512, 512);
  g.fillStyle = '#8f8d88'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) {
    const x = Math.random() * 512, y = Math.random() * 512;
    const v = 120 + Math.random() * 60;
    g.fillStyle = `rgba(${v},${v},${v - 6},${0.08 + Math.random() * 0.12})`;
    g.fillRect(x, y, 1 + Math.random() * 3, 1 + Math.random() * 3);
  }
  for (let i = 0; i < 26; i++) { // stains
    const x = Math.random() * 512, y = Math.random() * 512, r = 20 + Math.random() * 70;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(60,58,52,0.16)'); gr.addColorStop(1, 'rgba(60,58,52,0)');
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  }
  g.strokeStyle = 'rgba(50,48,44,0.55)'; g.lineWidth = 2;
  for (let i = 0; i <= 4; i++) {
    g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, 512); g.stroke();
    g.beginPath(); g.moveTo(0, i * 128); g.lineTo(512, i * 128); g.stroke();
  }
  return toTexture(c, true);
}

function groundTexture(): THREE.CanvasTexture {
  const [c, g] = makeCanvas(1024, 1024);
  g.fillStyle = '#4a6b35'; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 2600; i++) { // scrub patches
    const x = Math.random() * 1024, y = Math.random() * 1024, r = 4 + Math.random() * 30;
    const green = 70 + Math.random() * 60;
    g.fillStyle = `rgba(${green * 0.55 | 0},${green + 30 | 0},${green * 0.45 | 0},${0.10 + Math.random() * 0.2})`;
    g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  }
  for (let i = 0; i < 5200; i++) { // speckle
    const x = Math.random() * 1024, y = Math.random() * 1024;
    g.fillStyle = `rgba(${30 + Math.random() * 60 | 0},${70 + Math.random() * 60 | 0},30,0.25)`;
    g.fillRect(x, y, 2, 2);
  }
  for (let i = 0; i < 40; i++) { // sandy patches
    const x = Math.random() * 1024, y = Math.random() * 1024, r = 10 + Math.random() * 50;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(150,135,100,0.20)'); gr.addColorStop(1, 'rgba(150,135,100,0)');
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  }
  // radial alpha fade at rim (coast dissolve)
  const fade = g.createRadialGradient(512, 512, 380, 512, 512, 512);
  fade.addColorStop(0, 'rgba(0,0,0,0)'); fade.addColorStop(0.85, 'rgba(0,0,0,0.55)'); fade.addColorStop(1, 'rgba(0,0,0,1)');
  g.globalCompositeOperation = 'destination-out';
  g.fillStyle = fade; g.fillRect(0, 0, 1024, 1024);
  g.globalCompositeOperation = 'source-over';
  return toTexture(c);
}

function apronTexture(): THREE.CanvasTexture {
  const [c, g] = makeCanvas(512, 512);
  g.fillStyle = '#5d7042'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5000; i++) {
    const x = Math.random() * 512, y = Math.random() * 512;
    const green = 60 + Math.random() * 70;
    g.fillStyle = `rgba(${green * 0.5 | 0},${green + 25 | 0},${green * 0.4 | 0},0.5)`;
    g.fillRect(x, y, 2 + Math.random() * 4, 2 + Math.random() * 4);
  }
  return toTexture(c, true);
}

function rocketBodyTexture(): THREE.CanvasTexture {
  const [c, g] = makeCanvas(2048, 512);
  g.fillStyle = '#f2f3f5'; g.fillRect(0, 0, 2048, 512);
  // subtle panel lines & grime
  for (let i = 0; i < 240; i++) {
    g.fillStyle = `rgba(120,125,130,${0.03 + Math.random() * 0.05})`;
    g.fillRect(Math.random() * 2048, 0, 1 + Math.random() * 2, 512);
  }
  for (let i = 0; i < 1600; i++) {
    g.fillStyle = `rgba(90,95,100,${Math.random() * 0.06})`;
    g.fillRect(Math.random() * 2048, Math.random() * 512, 3, 1 + Math.random() * 8);
  }
  // US flag
  const fx = 260, fy = 120, fw = 180, fh = 96;
  g.fillStyle = '#fff'; g.fillRect(fx - 4, fy - 4, fw + 8, fh + 8);
  for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? '#fff' : '#b22234'; g.fillRect(fx, fy + i * fh / 13, fw, fh / 13 + 1); }
  g.fillStyle = '#3c3b6e'; g.fillRect(fx, fy, fw * 0.42, fh * 7 / 13);
  g.fillStyle = '#fff';
  for (let r = 0; r < 5; r++) for (let s = 0; s < 6; s++) g.fillRect(fx + 6 + s * fw * 0.07, fy + 6 + r * fh * 0.1, 3, 3);
  // lettering
  g.fillStyle = '#1a1a1c';
  g.font = 'bold 92px Arial, sans-serif';
  g.textBaseline = 'middle';
  g.fillText('FALCON 9', 560, 170);
  g.font = 'bold 34px Arial, sans-serif';
  g.fillStyle = '#555';
  g.fillText('SPACEX', 560, 240);
  g.fillText('▼', 1850, 165);
  // small roundel
  g.strokeStyle = '#b00'; g.lineWidth = 6;
  g.beginPath(); g.arc(1050, 380, 44, 0, 7); g.stroke();
  g.fillStyle = '#2266aa'; g.beginPath(); g.arc(1050, 380, 34, 0, 7); g.fill();
  g.fillStyle = '#fff'; g.beginPath(); g.arc(1050, 380, 12, 0, 7); g.fill();
  return toTexture(c);
}

function softCircleTexture(inner: string, outer: string): THREE.CanvasTexture {
  const [c, g] = makeCanvas(128, 128);
  const gr = g.createRadialGradient(64, 64, 2, 64, 64, 62);
  gr.addColorStop(0, inner); gr.addColorStop(1, outer);
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  return toTexture(c);
}

function cloudTexture(): THREE.CanvasTexture {
  const [c, g] = makeCanvas(1024, 512);
  g.clearRect(0, 0, 1024, 512);
  for (let i = 0; i < 900; i++) {
    const x = Math.random() * 1024, y = 60 + Math.random() * 392;
    const r = 8 + Math.random() * 46;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    const a = 0.05 + Math.random() * 0.16;
    gr.addColorStop(0, `rgba(255,255,255,${a})`); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  }
  // band it into bands (weather systems)
  const tex = toTexture(c, true);
  return tex;
}

/* ============================================================
   3. RENDERER / SCENE / CAMERA / POST
   ============================================================ */

function initRenderer() {
  const r = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  r.setSize(window.innerWidth, window.innerHeight);
  r.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  r.shadowMap.enabled = true;
  r.shadowMap.type = THREE.PCFSoftShadowMap;
  r.toneMapping = THREE.ACESFilmicToneMapping;
  r.toneMappingExposure = 1.12;
  document.body.appendChild(r.domElement);
  S.renderer = r;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xd7e0ea, 1500, 260000);
  S.scene = scene;

  const cam = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.5, 2.2e7);
  cam.position.copy(S.camPos);
  cam.lookAt(S.camLook);
  S.camera = cam;

  const composer = new EffectComposer(r);
  composer.addPass(new RenderPass(scene, cam));
  const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.55, 0.55, 0.72);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  S.composer = composer;
  S.bloom = bloom;

  S.clock = new THREE.Clock();
}

/* ============================================================
   4. LIGHTS + SKY
   ============================================================ */

function initLights() {
  const sun = new THREE.DirectionalLight(0xfff1dd, 3.2);
  sun.position.copy(S.sunDir).multiplyScalar(4000).add(new THREE.Vector3(0, 20, 0));
  sun.target.position.set(0, 10, 0);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -160; sun.shadow.camera.right = 160;
  sun.shadow.camera.top = 160; sun.shadow.camera.bottom = -160;
  sun.shadow.camera.near = 100; sun.shadow.camera.far = 9000;
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.6;
  S.scene!.add(sun); S.scene!.add(sun.target);

  const hemi = new THREE.HemisphereLight(0xbdd4ee, 0x4a5a3a, 0.85);
  S.scene!.add(hemi);
  const amb = new THREE.AmbientLight(0xffffff, 0.12);
  S.scene!.add(amb);
}

const SKY_VERT = /* glsl */`
  varying vec3 vDir;
  void main() {
    vec4 wp = modelMatrix * vec4(position, 1.0);
    vDir = wp.xyz - cameraPosition;
    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;
const SKY_FRAG = /* glsl */`
  uniform vec3 uSunDir;
  uniform float uAltitude;
  uniform float uTime;
  varying vec3 vDir;
  float hash13(vec3 p){ p = fract(p*0.1031); p += dot(p, p.zyx+31.32); return fract((p.x+p.y)*p.z); }
  void main() {
    vec3 d = normalize(vDir);
    float h = uAltitude;
    float exo = exp(-h / 30000.0);            // atmosphere column above viewer
    float sunDot = max(dot(d, uSunDir), 0.0);
    // base sky
    vec3 dayBlue = vec3(0.24, 0.47, 0.92);
    vec3 col = dayBlue * exo * (0.12 + 0.88 * pow(clamp(d.y, 0.0, 1.0), 0.55));
    // horizon haze band (pale, matches fog)
    float hazeBand = exp(-abs(d.y) * 14.0);
    vec3 hazeCol = vec3(0.80, 0.86, 0.93);
    col = mix(col, hazeCol, hazeBand * clamp(0.35 + 0.65 * exo, 0.0, 1.0));
    // sun disc + glow
    float glow = pow(sunDot, 900.0) * 5.0 + pow(sunDot, 18.0) * 0.22 + pow(sunDot, 3.0) * 0.06;
    col += vec3(1.0, 0.86, 0.62) * glow * (0.25 + 0.75 * exo);
    // below-horizon: pale earth atmosphere fallback
    col = mix(col, hazeCol * 0.92, smoothstep(0.015, -0.06, d.y));
    // stars
    float starVis = smoothstep(62000.0, 95000.0, h);
    if (starVis > 0.001) {
      vec3 sp = d * 220.0;
      vec3 cell = floor(sp);
      float star = hash13(cell);
      float bright = smoothstep(0.9975, 1.0, star);
      float tw = 0.75 + 0.25 * sin(uTime * 2.0 + star * 40.0);
      // point-like: use distance to cell center
      vec3 f = fract(sp) - 0.5;
      float core = smoothstep(0.28, 0.0, length(f));
      col += vec3(0.9, 0.95, 1.0) * bright * core * starVis * tw * 1.6;
    }
    gl_FragColor = vec4(col, 1.0);
  }
`;

function initSky() {
  const geo = new THREE.SphereGeometry(1.6e7, 48, 24);
  const mat = new THREE.ShaderMaterial({
    vertexShader: SKY_VERT,
    fragmentShader: SKY_FRAG,
    uniforms: {
      uSunDir: { value: S.sunDir.clone() },
      uAltitude: { value: 0 },
      uTime: { value: 0 },
    },
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
  });
  const sky = new THREE.Mesh(geo, mat);
  sky.frustumCulled = false;
  sky.renderOrder = -10;
  S.scene!.add(sky);
  S.sky = sky;
}

/* ============================================================
   5. TERRAIN / OCEAN / CLOUDS / PAD / TOWERS / PROPS
   ============================================================ */

function buildTerrain() {
  const scene = S.scene!;
  // land: spherical cap of the real Earth (top at y=0), radius ~120 km
  const landGeo = new THREE.SphereGeometry(R_EARTH, 96, 6, 0, Math.PI * 2, 0, 120000 / R_EARTH);
  const landMat = new THREE.MeshStandardMaterial({ color: 0x55703c, roughness: 1, metalness: 0 });
  const land = new THREE.Mesh(landGeo, landMat);
  land.position.set(0, -R_EARTH, 0);
  land.receiveShadow = true;
  scene.add(land);

  // detailed apron around the pad
  const apronGeo = new THREE.CircleGeometry(3200, 48);
  const apronTex = apronTexture();
  apronTex.repeat.set(10, 10);
  const apron = new THREE.Mesh(apronGeo, new THREE.MeshStandardMaterial({ map: apronTex, roughness: 1 }));
  apron.rotation.x = -Math.PI / 2;
  apron.position.y = 0.06;
  apron.receiveShadow = true;
  scene.add(apron);

  // large ground texture disc (visual interest out to the coast)
  const gtex = groundTexture();
  const gtex2 = gtex.clone(); gtex2.needsUpdate = true;
  const gdisc = new THREE.Mesh(
    new THREE.CircleGeometry(119000, 64),
    new THREE.MeshStandardMaterial({ map: gtex2, roughness: 1, transparent: true, depthWrite: true })
  );
  gdisc.rotation.x = -Math.PI / 2;
  gdisc.position.y = 0.12;
  gdisc.receiveShadow = true;
  scene.add(gdisc);

  // ocean: spherical cap, radius R, 6 m below datum, out to 5000 km
  const oceanGeo = new THREE.SphereGeometry(R_EARTH, 128, 8, 0, Math.PI * 2, 0, 5000000 / R_EARTH);
  const oceanMat = new THREE.MeshStandardMaterial({ color: 0x1d4e79, roughness: 0.35, metalness: 0.05 });
  const ocean = new THREE.Mesh(oceanGeo, oceanMat);
  ocean.position.set(0, -R_EARTH - 6, 0);
  scene.add(ocean);

  // cloud sea at ~3.5 km
  const cTex = cloudTexture();
  cTex.repeat.set(5, 3);
  const cloudGeo = new THREE.SphereGeometry(R_EARTH + 3500, 96, 8, 0, Math.PI * 2, 0, Math.PI);
  const cloudMat = new THREE.MeshLambertMaterial({
    map: cTex, transparent: true, depthWrite: false, fog: false, opacity: 0.95,
  });
  // only upper hemisphere visible from below anyway
  const clouds = new THREE.Mesh(cloudGeo, cloudMat);
  clouds.position.set(0, -R_EARTH, 0);
  clouds.renderOrder = 5;
  scene.add(clouds);
  S.cloudSea = clouds;

  // roads
  const roadMat = new THREE.MeshStandardMaterial({ color: 0x3c3c40, roughness: 0.95 });
  const roadData: [number, number, number, number, number][] = [
    [0, 900, 0, 14000, 14], [8000, 3000, 9000, 26000, 12], [-6000, 5000, -26000, 5000, 12],
  ];
  for (const [x, z, x2, z2, w] of roadData) {
    const len = Math.hypot(x2 - x, z2 - z);
    const road = new THREE.Mesh(new THREE.PlaneGeometry(w, len), roadMat);
    road.rotation.x = -Math.PI / 2;
    road.rotation.z = -Math.atan2(x2 - x, z2 - z);
    road.position.set((x + x2) / 2, 0.15, (z + z2) / 2);
    road.receiveShadow = true;
    scene.add(road);
  }

  // low buildings + fuel spheres + small structures
  const bMat = new THREE.MeshStandardMaterial({ color: 0xb9b4a8, roughness: 0.9 });
  const bMat2 = new THREE.MeshStandardMaterial({ color: 0x8d9299, roughness: 0.9 });
  const winMat = new THREE.MeshStandardMaterial({ color: 0x2c3844, roughness: 0.4, metalness: 0.3 });
  const buildingDefs: [number, number, number, number, number][] = [
    [2600, 1800, 60, 26, 30], [-3200, 2400, 48, 18, 22], [4200, -2600, 80, 20, 34],
    [-5200, -3600, 40, 14, 18], [7000, 5200, 55, 16, 26], [-8200, 1200, 44, 12, 20],
  ];
  for (const [x, z, w, h, d] of buildingDefs) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), Math.random() > 0.5 ? bMat : bMat2);
    b.position.set(x, h / 2, z);
    b.castShadow = true; b.receiveShadow = true;
    scene.add(b);
    const win = new THREE.Mesh(new THREE.BoxGeometry(w * 0.7, h * 0.3, d + 0.4), winMat);
    win.position.set(x, h * 0.6, z);
    scene.add(win);
  }
  const tankMat = new THREE.MeshStandardMaterial({ color: 0xe8e8e6, roughness: 0.5, metalness: 0.2 });
  for (const [x, z] of [[1800, -2200], [2300, -1900], [-2600, -1800]] as const) {
    const t = new THREE.Mesh(new THREE.SphereGeometry(14, 24, 16), tankMat);
    t.position.set(x, 12, z);
    t.castShadow = true;
    scene.add(t);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(15, 16, 4, 20), bMat2);
    base.position.set(x, 2, z);
    scene.add(base);
  }

  // scattered scrub bushes (instanced)
  const bushGeo = new THREE.IcosahedronGeometry(1, 0);
  const bushMat = new THREE.MeshStandardMaterial({ color: 0x3d5c2a, roughness: 1, flatShading: true });
  const bushes = new THREE.InstancedMesh(bushGeo, bushMat, 900);
  const dummy = new THREE.Object3D();
  let placed = 0, guard = 0;
  while (placed < 900 && guard++ < 8000) {
    const a = Math.random() * Math.PI * 2;
    const r = 1500 + Math.random() * 100000;
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.hypot(x, z) < 900) continue;
    const s = 1.5 + Math.random() * 4.5;
    dummy.position.set(x, s * 0.35, z);
    dummy.scale.set(s, s * 0.7, s);
    dummy.rotation.y = Math.random() * Math.PI;
    dummy.updateMatrix();
    bushes.setMatrixAt(placed++, dummy.matrix);
  }
  bushes.count = placed;
  bushes.instanceMatrix.needsUpdate = true;
  scene.add(bushes);
}

function latticeCell(g: THREE.Group, w: number, h: number, d: number, mat: THREE.Material, cell: number) {
  // 4 columns
  const colGeo = new THREE.BoxGeometry(0.5, h, 0.5);
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
    const c = new THREE.Mesh(colGeo, mat);
    c.position.set(sx * w / 2, h / 2, sz * d / 2);
    c.castShadow = true;
    g.add(c);
  }
  // horizontals + diagonals
  const n = Math.max(1, Math.round(h / cell));
  const hb = new THREE.BoxGeometry(w, 0.28, d);
  const dvGeo = new THREE.BoxGeometry(0.18, Math.hypot(cell, Math.max(w, d)), 0.18);
  for (let i = 1; i <= n; i++) {
    const y = (i / n) * h;
    const bar = new THREE.Mesh(hb, mat);
    bar.position.y = y;
    bar.castShadow = true;
    g.add(bar);
  }
  for (let i = 0; i < n; i++) {
    const y0 = (i / n) * h, y1 = ((i + 1) / n) * h;
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
      const len = Math.hypot(cell, w, d);
      const diag = new THREE.Mesh(new THREE.BoxGeometry(0.16, len, 0.16), mat);
      diag.position.set(sx * w / 2, (y0 + y1) / 2, sz * d / 2);
      diag.rotation.x = sz * Math.atan2(cell, Math.hypot(w, d));
      diag.rotation.z = -sx * Math.atan2(cell, Math.hypot(w, d)) * 0.5;
      g.add(diag);
    }
  }
}

function buildPadAndTowers() {
  const scene = S.scene!;
  const conc = concreteTexture();
  conc.repeat.set(4, 4);
  const concMat = new THREE.MeshStandardMaterial({ map: conc, roughness: 0.95 });
  const steel = new THREE.MeshStandardMaterial({ color: 0x6a6f75, roughness: 0.6, metalness: 0.6 });
  const steelDark = new THREE.MeshStandardMaterial({ color: 0x4a4e54, roughness: 0.65, metalness: 0.55 });
  const red = new THREE.MeshStandardMaterial({ color: 0xa03028, roughness: 0.6, metalness: 0.3 });

  // main concrete pad (two slabs leaving a flame trench along z)
  const slabGeo = new THREE.BoxGeometry(34, PAD_TOP, 60);
  for (const sx of [-1, 1]) {
    const slab = new THREE.Mesh(slabGeo, concMat);
    slab.position.set(sx * (17 + 4), PAD_TOP / 2, 0);
    slab.receiveShadow = true; slab.castShadow = true;
    scene.add(slab);
  }
  // trench walls + floor
  const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(8, 1, 60), new THREE.MeshStandardMaterial({ color: 0x2a2723, roughness: 1 }));
  trenchFloor.position.set(0, 0.5, 0);
  scene.add(trenchFloor);
  for (const sx of [-1, 1]) {
    const wall = new THREE.Mesh(new THREE.BoxGeometry(1, PAD_TOP, 60), concMat);
    wall.position.set(sx * 4.5, PAD_TOP / 2, 0);
    scene.add(wall);
  }
  // pad apron skirt
  const skirt = new THREE.Mesh(new THREE.CylinderGeometry(30, 34, PAD_TOP, 8, 1, true), concMat);
  skirt.position.y = PAD_TOP / 2;
  scene.add(skirt);

  // hold-down pedestal
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(3.4, 4.2, 1.6, 20), steelDark);
  ped.position.set(0, PAD_TOP + 0.8, 0);
  ped.castShadow = true;
  scene.add(ped);

  // launch / umbilical tower (lattice) beside the rocket
  const tower = new THREE.Group();
  latticeCell(tower, 7, TOWER_H, 7, steel, 6);
  tower.position.set(-13, PAD_TOP, 0);
  scene.add(tower);
  // tower top crane arm + moon crane
  const crane = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 16), steel);
  crane.position.set(-13, PAD_TOP + TOWER_H + 4, 0);
  crane.castShadow = true;
  scene.add(crane);
  const craneTop = new THREE.Mesh(new THREE.BoxGeometry(0.8, 5, 0.8), steel);
  craneTop.position.set(-13, PAD_TOP + TOWER_H + 6, -7);
  scene.add(craneTop);
  // umbilical arm toward rocket
  const arm = new THREE.Mesh(new THREE.BoxGeometry(9, 1.2, 1.6), steelDark);
  arm.position.set(-9, PAD_TOP + 58, 0);
  arm.castShadow = true;
  scene.add(arm);
  const arm2 = arm.clone();
  arm2.position.y = PAD_TOP + 66;
  scene.add(arm2);
  // red-white warning bands on tower
  for (let i = 0; i < 4; i++) {
    const band = new THREE.Mesh(new THREE.BoxGeometry(7.6, 1.6, 7.6), i % 2 ? red : steel);
    band.position.set(-13, PAD_TOP + 10 + i * 3, 0);
    scene.add(band);
  }

  // lightning protection masts (3, tall lattice)
  const mastPositions: [number, number][] = [[34, 26], [-38, -18], [10, -42]];
  for (const [mx, mz] of mastPositions) {
    const mast = new THREE.Group();
    latticeCell(mast, 2.4, 78, 2.4, steelDark, 6);
    mast.position.set(mx, PAD_TOP, mz);
    scene.add(mast);
    const tip = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 14), new THREE.MeshStandardMaterial({ color: 0xd8b25a, metalness: 0.8, roughness: 0.3 }));
    tip.position.set(mx, PAD_TOP + 84, mz);
    scene.add(tip);
    const cross = new THREE.Mesh(new THREE.BoxGeometry(6, 0.3, 0.3), steelDark);
    cross.position.set(mx, PAD_TOP + 76, mz);
    scene.add(cross);
  }

  // perimeter fence posts + floodlight poles
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x555a60, roughness: 0.7, metalness: 0.4 });
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2 + 0.3;
    const r = 90 + (i % 3) * 30;
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.35, 16, 8), poleMat);
    pole.position.set(x, 8, z);
    pole.castShadow = true;
    scene.add(pole);
    const head = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1, 1), new THREE.MeshStandardMaterial({ color: 0x222, emissive: 0xfff2c8, emissiveIntensity: 0.6 }));
    head.position.set(x, 16.4, z);
    scene.add(head);
  }
}

/* ============================================================
   6. ROCKET MODEL
   ============================================================ */

function buildRocket() {
  const g = new THREE.Group();
  const bodyTex = rocketBodyTexture();
  const white = new THREE.MeshStandardMaterial({ map: bodyTex, roughness: 0.32, metalness: 0.12 });
  const whitePlain = new THREE.MeshStandardMaterial({ color: 0xf2f3f5, roughness: 0.32, metalness: 0.12 });
  const darkBand = new THREE.MeshStandardMaterial({ color: 0x2b2e33, roughness: 0.55, metalness: 0.4 });
  const engineMat = new THREE.MeshStandardMaterial({ color: 0x8a8f96, roughness: 0.35, metalness: 0.85, side: THREE.DoubleSide });

  const R = 1.85;
  // engine nozzles (9): 1 center + 8 outer
  const nozzleGeo = new THREE.CylinderGeometry(0.30, 0.85, 2.6, 14, 1, true);
  const addNozzle = (x: number, z: number) => {
    const n = new THREE.Mesh(nozzleGeo, engineMat);
    n.position.set(x, 1.3, z);
    g.add(n);
  };
  addNozzle(0, 0);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + Math.PI / 8;
    addNozzle(Math.cos(a) * 1.15, Math.sin(a) * 1.15);
  }
  // engine skirt (dark band at base)
  const skirt = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 2.6, 32), darkBand);
  skirt.position.y = 2.6 + 1.0;
  skirt.castShadow = true;
  g.add(skirt);
  // stage 1 body
  const s1 = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 38, 32), white);
  s1.position.y = 4 + 19;
  s1.castShadow = true;
  g.add(s1);
  // interstage (darker, slightly wider)
  const inter = new THREE.Mesh(new THREE.CylinderGeometry(R + 0.04, R + 0.04, 4.2, 32), darkBand);
  inter.position.y = 42 + 2.1;
  inter.castShadow = true;
  g.add(inter);
  // stage 2
  const s2 = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 12, 32), white);
  s2.position.y = 46.2 + 6;
  s2.castShadow = true;
  g.add(s2);
  // fairing (lathe ogive)
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i <= 16; i++) {
    const t = i / 16;
    const r = R * Math.cos(t * Math.PI * 0.5) ** 0.8;
    pts.push(new THREE.Vector2(Math.max(r, 0.001), 58.2 + t * 11.5));
  }
  const fairing = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), whitePlain);
  fairing.castShadow = true;
  g.add(fairing);
  // grid fins (4) at top of stage 1
  const finGeo = new THREE.BoxGeometry(0.12, 2.2, 3.2);
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
    const fin = new THREE.Mesh(finGeo, darkBand);
    fin.position.set(Math.cos(a) * (R + 0.4), 39.5, Math.sin(a) * (R + 0.4));
    fin.rotation.y = -a + Math.PI / 2;
    fin.castShadow = true;
    g.add(fin);
  }
  // small raceway stripe
  const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.3, 74, 0.3), new THREE.MeshStandardMaterial({ color: 0x33363b, roughness: 0.6 }));
  stripe.position.set(R + 0.05, 40, 0);
  g.add(stripe);

  g.position.set(0, BASE_REST, 0);
  S.scene!.add(g);
  S.rocketGroup = g;

  // ---- flame ----
  const flameTex = softCircleTexture('rgba(255,255,240,1)', 'rgba(255,140,20,0)');
  const fg = new THREE.Group();
  const coreMat = new THREE.SpriteMaterial({ map: flameTex, color: 0xffe9b0, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true });
  const core = new THREE.Sprite(coreMat);
  core.scale.set(9, 11, 1);
  core.position.y = -3;
  fg.add(core);
  const plumeMat = new THREE.SpriteMaterial({ map: flameTex, color: 0xff9a3c, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.75 });
  const plume = new THREE.Sprite(plumeMat);
  plume.scale.set(7, 30, 1);
  plume.position.y = -18;
  fg.add(plume);
  for (let i = 0; i < 3; i++) { // mach diamonds
    const m = new THREE.Sprite(coreMat.clone());
    m.material.color.set(0xffffff);
    m.scale.set(2.4, 2.4, 1);
    m.position.y = -6 - i * 4;
    fg.add(m);
    S.machSprites.push(m);
  }
  const light = new THREE.PointLight(0xffb36b, 40000, 500, 2);
  light.position.y = -4;
  fg.add(light);
  g.add(fg);
  S.flameGroup = fg;
  S.flameCore = core;
  S.flamePlume = plume;
  S.flameLight = light;
}

/* ============================================================
   7. SMOKE / STEAM PARTICLES
   ============================================================ */

function createSmokeSystem(count: number) {
  const geo = new THREE.BufferGeometry();
  const pos = new Float32Array(count * 3);
  const col = new Float32Array(count * 3);
  const size = new Float32Array(count);
  const alpha = new Float32Array(count);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute('aColor', new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute('aSize', new THREE.BufferAttribute(size, 1).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute('aAlpha', new THREE.BufferAttribute(alpha, 1).setUsage(THREE.DynamicDrawUsage));
  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    uniforms: { uScale: { value: 600 } },
    vertexShader: /* glsl */`
      attribute float aSize; attribute float aAlpha; attribute vec3 aColor;
      uniform float uScale;
      varying float vA; varying vec3 vC;
      void main() {
        vA = aAlpha; vC = aColor;
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        gl_PointSize = aSize * uScale / max(-mv.z, 1.0);
        gl_Position = projectionMatrix * mv;
      }
    `,
    fragmentShader: /* glsl */`
      varying float vA; varying vec3 vC;
      void main() {
        vec2 uv = gl_PointCoord - 0.5;
        float d = length(uv);
        float a = smoothstep(0.5, 0.08, d) * vA;
        if (a < 0.004) discard;
        gl_FragColor = vec4(vC, a);
      }
    `,
  });
  const points = new THREE.Points(geo, mat);
  points.frustumCulled = false;
  points.renderOrder = 8;
  S.scene!.add(points);

  interface P {
    x: number; y: number; z: number;
    vx: number; vy: number; vz: number;
    life: number; maxLife: number;
    s0: number; s1: number;
    r: number; g: number; b: number;
    active: boolean;
  }
  const parts: P[] = [];
  for (let i = 0; i < count; i++) parts.push({ x: 0, y: -9999, z: 0, vx: 0, vy: 0, vz: 0, life: 0, maxLife: 1, s0: 1, s1: 2, r: 1, g: 1, b: 1, active: false });

  let cursor = 0;
  const spawn = (x: number, y: number, z: number, vx: number, vy: number, vz: number, life: number, s0: number, s1: number, warm: number) => {
    const p = parts[cursor];
    cursor = (cursor + 1) % count;
    p.x = x; p.y = y; p.z = z; p.vx = vx; p.vy = vy; p.vz = vz;
    p.life = 0; p.maxLife = life; p.s0 = s0; p.s1 = s1; p.active = true;
    p.r = 1; p.g = 1 - warm * 0.15; p.b = 1 - warm * 0.35;
  };

  const update = (dt: number, tSim: number, rocketX: number, rocketY: number, thrustOn: boolean, pitch: number, rocketVy: number) => {
    // spawn: trench blowout at liftoff, exhaust puffs during ascent
    if (tSim < 45 && thrustOn) {
      const rate = 380;
      let n = Math.ceil(rate * dt);
      while (n-- > 0) {
        const z = (Math.random() - 0.5) * 36;
        const side = Math.random() > 0.5 ? 1 : -1;
        spawn(
          (Math.random() - 0.5) * 5, 3 + Math.random() * 3, z,
          (Math.random() - 0.5) * 6 + S.wind.x * 0.4, 2 + Math.random() * 5, side * (12 + Math.random() * 18),
          6 + Math.random() * 6, 6 + Math.random() * 8, 34 + Math.random() * 30, Math.random() * 0.8
        );
      }
    }
    if (thrustOn && rocketY > 6) {
      let n = Math.ceil(120 * dt);
      const dirx = Math.sin(pitch), diry = Math.cos(pitch);
      while (n-- > 0) {
        spawn(
          rocketX + (Math.random() - 0.5) * 3, rocketY - 1, (Math.random() - 0.5) * 3,
          -dirx * (20 + Math.random() * 20) + (Math.random() - 0.5) * 8 + S.wind.x * 0.3,
          -diry * (20 + Math.random() * 20) - 4,
          (Math.random() - 0.5) * 8,
          3 + Math.random() * 3, 2 + Math.random() * 3, 14 + Math.random() * 10, 0.25
        );
      }
    }
    const pa = geo.getAttribute('position') as THREE.BufferAttribute;
    const ca = geo.getAttribute('aColor') as THREE.BufferAttribute;
    const sa = geo.getAttribute('aSize') as THREE.BufferAttribute;
    const aa = geo.getAttribute('aAlpha') as THREE.BufferAttribute;
    for (let i = 0; i < count; i++) {
      const p = parts[i];
      if (!p.active) { aa.setX(i, 0); pa.setY(i, -9999); continue; }
      p.life += dt;
      if (p.life >= p.maxLife) { p.active = false; aa.setX(i, 0); pa.setY(i, -9999); continue; }
      p.vy += 1.6 * dt;              // buoyancy
      p.vx += (S.wind.x - p.vx) * 0.25 * dt;
      p.vz += (S.wind.z - p.vz) * 0.25 * dt;
      p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt;
      if (p.y < 1.5) p.y = 1.5;      // roll along the ground
      const lt = p.life / p.maxLife;
      const sc = p.s0 + (p.s1 - p.s0) * lt;
      pa.setXYZ(i, p.x, p.y, p.z);
      sa.setX(i, sc);
      // warm near birth, cool after
      const warm = Math.max(0, 1 - p.life * 1.2);
      ca.setXYZ(i, p.r + warm * 0.15, p.g + warm * 0.05, p.b);
      const fadeIn = smoothstep(0, 0.12, lt);
      const fadeOut = 1 - smoothstep(0.55, 1, lt);
      aa.setX(i, 0.55 * fadeIn * fadeOut);
    }
    pa.needsUpdate = true; ca.needsUpdate = true; sa.needsUpdate = true; aa.needsUpdate = true;
  };

  return { update, mesh: points };
}

/* ============================================================
   8. TRAIL (CONTRAIL)
   ============================================================ */

function buildTrail() {
  const geo = new THREE.BufferGeometry();
  const pos = new Float32Array(MAX_TRAIL * 3);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
  geo.setDrawRange(0, 0);
  const mat = new THREE.LineBasicMaterial({
    color: 0xffffff, transparent: true, opacity: 0.8,
    blending: THREE.AdditiveBlending, depthWrite: false,
  });
  const line = new THREE.Line(geo, mat);
  line.frustumCulled = false;
  line.renderOrder = 6;
  S.scene!.add(line);
  S.trailLine = line;
  S.trailPos = pos;
}

function updateTrail() {
  const trail = S.rocket!.trail;
  const n = Math.min(trail.length, MAX_TRAIL);
  const pos = S.trailPos!;
  for (let i = 0; i < n; i++) {
    const p = trail[i];
    pos[i * 3] = p.x; pos[i * 3 + 1] = p.y; pos[i * 3 + 2] = p.z;
  }
  const geo = S.trailLine!.geometry;
  (geo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
  geo.setDrawRange(0, n);
}

/* ============================================================
   9. UI OVERLAY
   ============================================================ */

function buildUI() {
  const div = document.createElement('div');
  div.style.cssText = `
    position: fixed; top: 10px; left: 10px; z-index: 10;
    font: 12px/1.5 ui-monospace, Menlo, Consolas, monospace;
    color: #eaf2ff; background: rgba(8,12,20,0.55);
    padding: 8px 12px; border-radius: 6px; pointer-events: none;
    text-shadow: 0 1px 2px #000; white-space: pre;
  `;
  div.innerHTML = `<span id="ui-t">T+ 0.0 s</span>\n<span id="ui-alt">ALT 0.0 km</span>\n<span id="ui-vel">VEL 0 m/s</span>\n<span id="ui-spd">SPEED x1</span>`;
  document.body.appendChild(div);
  S.ui = {
    t: div.querySelector('#ui-t') as HTMLElement,
    alt: div.querySelector('#ui-alt') as HTMLElement,
    vel: div.querySelector('#ui-vel') as HTMLElement,
    spd: div.querySelector('#ui-spd') as HTMLElement,
  };

  const bar = document.createElement('div');
  bar.style.cssText = 'position:fixed;bottom:14px;left:50%;transform:translateX(-50%);z-index:10;display:flex;gap:8px;';
  const labels = [['1', 'x1'], ['2', 'x10'], ['3', 'x30']];
  const speedVals = [1, 10, 30];
  (bar as HTMLBarElement)._speeds = speedVals;
  for (let i = 0; i < 3; i++) {
    const b = document.createElement('button');
    b.textContent = labels[i][1];
    b.style.cssText = 'font:13px ui-monospace,monospace;padding:6px 16px;border-radius:6px;border:1px solid #5a6a80;background:rgba(10,16,26,0.6);color:#cfe0f5;cursor:pointer;';
    b.addEventListener('click', () => setSpeed(speedVals[i]));
    bar.appendChild(b);
  }
  document.body.appendChild(bar);
}

function setSpeed(v: number) {
  S.speedChoice = v;
}
function clearSpeed() {
  S.speedChoice = 0;
}
function currentSpeed(t: number): number {
  if (S.speedChoice) return S.speedChoice;
  return t < 10 ? 1 : 10;
}

/* ============================================================
   10. CAMERA
   ============================================================ */

function updateCamera(dt: number) {
  const st = S.rocket!.state();
  const rocketPos = S.tmpV1.set(st.x ?? 0, 0, 0); // placeholder, replaced below
  void rocketPos;
  const rx = S.rocketGroup!.position.x;
  const ry = S.rocketGroup!.position.y;

  // blend to chase once the rocket clears the tower
  const targetBlend = smoothstep(TOWER_H + 30, TOWER_H + 160, st.alt);
  S.camBlend += (targetBlend - S.camBlend) * (1 - Math.exp(-dt * 1.4));

  // fixed low camera near the pad
  const fixedPos = S.tmpV1.set(120, 7, 175);
  const fixedLook = S.tmpV2.set(0, 34, 0);

  // chase camera: behind & below the velocity vector, ~80 m
  const vx = S.rocket ? (S.rocket.state().speed > 1 ? undefined : undefined) : undefined;
  void vx;
  const st2 = S.rocket!.state();
  // recover horizontal velocity from pitch & speed: vx = speed*sin(pitch)
  const sp = Math.max(st2.speed, 0.001);
  const sinP = Math.sin(st2.pitch);
  const dirx = sinP, diry = Math.sqrt(Math.max(0, 1 - sinP * sinP));
  const chasePos = new THREE.Vector3(
    rx - dirx * 85 + 26,
    ry - diry * 85 + 14,
    34
  );
  const chaseLook = new THREE.Vector3(rx + dirx * 26, ry + diry * 26, 0);

  const px = fixedPos.x + (chasePos.x - fixedPos.x) * S.camBlend;
  const py = Math.max(fixedPos.y + (chasePos.y - fixedPos.y) * S.camBlend, 3.5);
  const pz = fixedPos.z + (chasePos.z - fixedPos.z) * S.camBlend;
  const lx = fixedLook.x + (chaseLook.x - fixedLook.x) * S.camBlend;
  const ly = fixedLook.y + (chaseLook.y - fixedLook.y) * S.camBlend;
  const lz = fixedLook.z + (chaseLook.z - fixedLook.z) * S.camBlend;

  const k = 1 - Math.exp(-dt * 5);
  S.camPos.x += (px - S.camPos.x) * k;
  S.camPos.y += (py - S.camPos.y) * k;
  S.camPos.z += (pz - S.camPos.z) * k;
  S.camLook.x += (lx - S.camLook.x) * k;
  S.camLook.y += (ly - S.camLook.y) * k;
  S.camLook.z += (lz - S.camLook.z) * k;

  S.camera!.position.copy(S.camPos);
  S.camera!.lookAt(S.camLook);
}

/* ============================================================
   11. VISUAL SYNC (flame, smoke spawn context, sky, rocket pose)
   ============================================================ */

function syncVisuals(dt: number, tSim: number) {
  const st = S.rocket!.state();
  const g = S.rocketGroup!;
  g.position.set(S.rocket!.trail.length ? 0 : 0, BASE_REST + st.alt, 0);
  // horizontal position: track via trail's last point x
  const trail = S.rocket!.trail;
  const lastX = trail.length ? trail[trail.length - 1].x : 0;
  g.position.x = lastX;
  g.rotation.z = -st.pitch;

  const burning = tSim < BURN_TIME;
  const flick = 0.82 + Math.random() * 0.36;
  if (burning) {
    S.flameGroup!.visible = true;
    S.flameCore!.scale.set(9 * flick, 11 * (0.9 + Math.random() * 0.3), 1);
    const plumeLen = 30 + st.alt * 0.12;
    const plumeW = 7 + st.alt * 0.03;
    S.flamePlume!.scale.set(plumeW, plumeLen, 1);
    S.flameLight!.intensity = 30000 * flick + 20000;
    for (let i = 0; i < S.machSprites.length; i++) {
      const m = S.machSprites[i];
      const s = 1.6 + Math.random() * 1.6;
      m.scale.set(s, s, 1);
      m.visible = Math.random() > 0.3;
    }
  } else {
    S.flameGroup!.visible = false;
  }

  // sky driven by altitude
  const skyMat = S.sky!.material as THREE.ShaderMaterial;
  skyMat.uniforms.uAltitude.value = st.alt;
  skyMat.uniforms.uTime.value = S.clock!.elapsedTime;

  updateTrail();
}

/* ============================================================
   12. MAIN LOOP
   ============================================================ */

function animate() {
  const dt = Math.min(S.clock!.getDelta(), 1 / 30);
  const rocket = S.rocket!;
  if (!rocket.paused) {
    rocket.step(dt * currentSpeed(rocket.state().t));
  }
  const tSim = rocket.state().t;

  syncVisuals(dt, tSim);
  S.smoke!.update(
    rocket.paused ? 0 : dt * currentSpeed(tSim),
    tSim,
    S.rocketGroup!.position.x,
    S.rocketGroup!.position.y,
    tSim < BURN_TIME,
    rocket.state().pitch,
    rocket.state().vel
  );
  updateCamera(dt);

  // UI
  if (S.ui) {
    const st = rocket.state();
    S.ui.t.textContent = `T+ ${st.t.toFixed(1)} s`;
    S.ui.alt.textContent = `ALT ${(st.alt / 1000).toFixed(1)} km`;
    S.ui.vel.textContent = `VEL ${st.speed.toFixed(0)} m/s`;
    S.ui.spd.textContent = `SPEED x${currentSpeed(st.t)}`;
  }

  S.composer!.render();

  if (!(window as any).__ready) (window as any).__ready = true;
}

/* ============================================================
   13. EVENTS
   ============================================================ */

function onResize() {
  const w = window.innerWidth, h = window.innerHeight;
  S.camera!.aspect = w / h;
  S.camera!.updateProjectionMatrix();
  S.renderer!.setSize(w, h);
  S.composer!.setSize(w, h);
  const smokeMat = S.smoke!.mesh.material as THREE.ShaderMaterial;
  smokeMat.uniforms.uScale.value = h / (2 * Math.tan(THREE.MathUtils.degToRad(S.camera!.fov / 2)));
}

function onKey(e: KeyboardEvent) {
  if (e.code === 'Digit1') setSpeed(1);
  else if (e.code === 'Digit2') setSpeed(10);
  else if (e.code === 'Digit3') setSpeed(30);
  else if (e.code === 'Space') {
    e.preventDefault();
    S.rocket!.paused = !S.rocket!.paused;
  }
}

/* ============================================================
   14. INIT (called last, after all definitions)
   ============================================================ */

function init() {
  initRenderer();
  initLights();
  initSky();
  buildTerrain();
  buildPadAndTowers();
  buildRocket();
  S.smoke = createSmokeSystem(2600);
  buildTrail();
  buildUI();

  const sim = createRocketSim();
  S.rocket = sim;
  (window as any).__rocket = sim;
  (window as any).__scene = S.scene;
  (window as any).__camera = S.camera;
  (window as any).__renderer = S.renderer;

  window.addEventListener('resize', onResize);
  window.addEventListener('keydown', onKey);
  onResize();

  S.renderer!.setAnimationLoop(animate);
}

init();
```