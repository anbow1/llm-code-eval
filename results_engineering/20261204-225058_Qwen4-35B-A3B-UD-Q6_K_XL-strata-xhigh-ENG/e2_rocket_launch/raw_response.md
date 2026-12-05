```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/* =============================== helpers =============================== */

const clamp01 = (x: number): number => (x < 0 ? 0 : x > 1 ? 1 : x);
const smooth01 = (x: number): number => { const u = clamp01(x); return u * u * (3 - 2 * u); };
const p2 = (n: number): string => (n < 10 ? '0' + n : '' + n);

interface Canvas2 { c: HTMLCanvasElement; ctx: CanvasRenderingContext2D }
function makeCanvas(w: number, h: number): Canvas2 {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');
  return { c, ctx };
}

interface TrailPoint { x: number; y: number; z: number }
interface RocketState { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number }

/* ============================ physics model ============================ */

function createSim() {
  const G0 = 9.81;
  const RE = 6371000;
  const M0 = 550000;
  const MD = 220000;
  const TFULL = 1.3 * M0 * G0;
  const BURN = 200;

  let t = 0, px = 0, py = 0, pvx = 0, pvy = 0, pitch = 0;
  let viewerSpeed: number | null = null;

  const trail: TrailPoint[] = [];

  const massAt = (time: number): number => {
    const u = clamp01(time / BURN);
    return M0 + (MD - M0) * u;
  };
  const pitchAt = (time: number): number => {
    if (time <= 10) return 0;
    const u = Math.min((time - 10) / 140, 1);
    const s = u * u * (3 - 2 * u);
    const extra = time > 150 ? (time - 150) * 0.004 : 0;
    return 0.5 * s + extra;
  };
  const gAt = (alt: number): number => {
    const h = Math.max(alt, 0);
    const f = RE / (RE + h);
    return G0 * f * f;
  };
  const thrustAt = (time: number, m: number): number => {
    if (time >= BURN) return 0;
    return Math.min(TFULL, 3 * m * G0);
  };

  function substep(h: number): void {
    const m = massAt(t);
    const T = thrustAt(t, m);
    const g = gAt(py);
    const ax = (T * Math.sin(pitch)) / m;
    const ay = (T * Math.cos(pitch)) / m - g;
    pvx += ax * h;
    pvy += ay * h;
    px += pvx * h;
    py += pvy * h;
    if (py < 0) { py = 0; if (pvy < 0) pvy = 0; }
    t += h;
    const p = pitchAt(t);
    if (p > pitch) pitch = p;
  }

  return {
    trail,
    paused: false,
    reset(): void {
      t = 0; px = 0; py = 0; pvx = 0; pvy = 0; pitch = 0;
      viewerSpeed = null;
      trail.length = 0;
    },
    step(dt: number): void {
      if (!(dt > 0)) { trail.push({ x: px, y: py, z: 0 }); return; }
      const n = Math.max(1, Math.min(Math.ceil(dt / 0.02), 100000));
      const h = dt / n;
      for (let i = 0; i < n; i++) substep(h);
      trail.push({ x: px, y: py, z: 0 });
    },
    state(): RocketState {
      const m = massAt(t);
      const T = thrustAt(t, m);
      const acc = (T * Math.cos(pitch)) / m - gAt(py);
      return { t, alt: py, vel: pvy, acc, pitch, speed: Math.sqrt(pvx * pvx + pvy * pvy) };
    },
    playbackSpeed(): number {
      if (viewerSpeed !== null) return viewerSpeed;
      return t < 10 ? 1 : 10;
    },
    setViewerSpeed(s: number | null): void { viewerSpeed = s; },
    get posX(): number { return px; },
    get posY(): number { return py; },
    get velX(): number { return pvx; },
    get velY(): number { return pvy; },
  };
}

const sim = createSim();
(window as any).__rocket = sim;

/* ============================ page / renderer ========================== */

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.72;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const maxAniso = renderer.capabilities.getMaxAnisotropy();

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.6, 2.4e6);
camera.position.set(-46, 7, 132);

const fog = new THREE.Fog(0xc9daea, 3000, 230000);
scene.fog = fog;

/* ============================== textures =============================== */

function groundTexture(): THREE.CanvasTexture {
  const { c, ctx } = makeCanvas(2048, 2048);
  ctx.fillStyle = '#5c6b3e';
  ctx.fillRect(0, 0, 2048, 2048);
  const cols = ['#4d5c33', '#66763f', '#71804b', '#7f8757', '#59643c', '#8b8b60', '#6b7a45'];
  for (let i = 0; i < 9000; i++) {
    ctx.globalAlpha = 0.16 + Math.random() * 0.2;
    ctx.fillStyle = cols[(Math.random() * cols.length) | 0];
    const r = 2 + Math.random() * 8;
    ctx.beginPath();
    ctx.ellipse(Math.random() * 2048, Math.random() * 2048, r, r * (0.5 + Math.random()), Math.random() * 3.14, 0, 6.3);
    ctx.fill();
  }
  ctx.globalAlpha = 0.13;
  ctx.fillStyle = '#a89a6b';
  for (let i = 0; i < 40; i++) {
    const r = 12 + Math.random() * 34;
    ctx.beginPath();
    ctx.ellipse(Math.random() * 2048, Math.random() * 2048, r, r * 0.7, 0, 0, 6.3);
    ctx.fill();
  }
  const g = ctx.createLinearGradient(1860, 0, 2048, 0);
  g.addColorStop(0, 'rgba(203,185,141,0)');
  g.addColorStop(1, 'rgba(203,185,141,1)');
  ctx.globalAlpha = 1;
  ctx.fillStyle = g;
  ctx.fillRect(1860, 0, 188, 2048);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAniso;
  return tex;
}

function landTexture(): THREE.CanvasTexture {
  const { c, ctx } = makeCanvas(512, 512);
  ctx.fillStyle = '#57663c';
  ctx.fillRect(0, 0, 512, 512);
  const cols = ['#4a5831', '#637244', '#6f7c4a', '#7c8455'];
  for (let i = 0; i < 2600; i++) {
    ctx.globalAlpha = 0.2;
    ctx.fillStyle = cols[(Math.random() * cols.length) | 0];
    const r = 3 + Math.random() * 14;
    ctx.beginPath();
    ctx.ellipse(Math.random() * 512, Math.random() * 512, r, r * 0.7, 0, 0, 6.3);
    ctx.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(320, 320);
  tex.anisotropy = maxAniso;
  return tex;
}

function concreteTexture(): THREE.CanvasTexture {
  const { c, ctx } = makeCanvas(512, 512);
  ctx.fillStyle = '#989c9e';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5000; i++) {
    const gv = (140 + Math.random() * 60) | 0;
    ctx.fillStyle = 'rgba(' + gv + ',' + gv + ',' + (gv + 4) + ',0.18)';
    ctx.fillRect(Math.random() * 512, Math.random() * 512, 2 + Math.random() * 3, 2 + Math.random() * 3);
  }
  ctx.strokeStyle = 'rgba(60,64,66,0.5)';
  ctx.lineWidth = 3;
  for (let i = 0; i <= 4; i++) {
    ctx.beginPath(); ctx.moveTo(i * 128, 0); ctx.lineTo(i * 128, 512); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i * 128); ctx.lineTo(512, i * 128); ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(3, 3);
  tex.anisotropy = maxAniso;
  return tex;
}

function drawFlag(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number): void {
  const stripes = 13;
  for (let i = 0; i < stripes; i++) {
    ctx.fillStyle = i % 2 ? '#ffffff' : '#b22234';
    ctx.fillRect(x, y + (i * h) / stripes, w, h / stripes + 1);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(x, y, w * 0.42, (h * 7) / 13);
  ctx.fillStyle = '#ffffff';
  for (let r = 0; r < 5; r++) {
    for (let cIdx = 0; cIdx < 6; cIdx++) {
      ctx.fillRect(x + 5 + (cIdx * (w * 0.42 - 10)) / 5, y + 5 + (r * ((h * 7) / 13 - 10)) / 4, 4, 4);
    }
  }
}

function rocketTexture(): THREE.CanvasTexture {
  const { c, ctx } = makeCanvas(1024, 2048);
  const g = ctx.createLinearGradient(0, 0, 1024, 0);
  g.addColorStop(0, '#e9edf1');
  g.addColorStop(0.5, '#ffffff');
  g.addColorStop(1, '#e6eaee');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1024, 2048);
  ctx.strokeStyle = 'rgba(130,140,150,0.3)';
  ctx.lineWidth = 3;
  for (let i = 1; i < 8; i++) {
    ctx.beginPath(); ctx.moveTo(i * 128, 0); ctx.lineTo(i * 128, 2048); ctx.stroke();
  }
  ctx.save();
  ctx.translate(470, 1860);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = '#161a20';
  ctx.font = '900 165px Arial, sans-serif';
  ctx.fillText('FALCON 9', 0, 0);
  ctx.restore();
  drawFlag(ctx, 600, 130, 250, 155);
  ctx.fillStyle = '#20242a';
  ctx.font = '700 62px Arial, sans-serif';
  ctx.fillText('USA', 640, 360);
  const soot = ctx.createLinearGradient(0, 2048, 0, 1830);
  soot.addColorStop(0, 'rgba(35,35,40,0.85)');
  soot.addColorStop(1, 'rgba(35,35,40,0)');
  ctx.fillStyle = soot;
  ctx.fillRect(0, 1830, 1024, 218);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAniso;
  return tex;
}

function smokeTexture(): THREE.CanvasTexture {
  const { c, ctx } = makeCanvas(256, 256);
  const g = ctx.createRadialGradient(128, 128, 8, 128, 128, 126);
  g.addColorStop(0, 'rgba(255,255,255,0.9)');
  g.addColorStop(0.45, 'rgba(255,255,255,0.42)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 14; i++) {
    const a = Math.random() * 6.28;
    const d = 30 + Math.random() * 60;
    const x = 128 + Math.cos(a) * d;
    const y = 128 + Math.sin(a) * d;
    const r = 18 + Math.random() * 30;
    const gg = ctx.createRadialGradient(x, y, 2, x, y, r);
    gg.addColorStop(0, 'rgba(255,255,255,0.28)');
    gg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = gg;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function glowTexture(): THREE.CanvasTexture {
  const { c, ctx } = makeCanvas(128, 128);
  const g = ctx.createRadialGradient(64, 64, 2, 64, 64, 62);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.3, 'rgba(255,240,210,0.7)');
  g.addColorStop(1, 'rgba(255,200,120,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function scorchTexture(): THREE.CanvasTexture {
  const { c, ctx } = makeCanvas(256, 256);
  const g = ctx.createRadialGradient(128, 128, 10, 128, 128, 126);
  g.addColorStop(0, 'rgba(15,13,12,0.9)');
  g.addColorStop(0.55, 'rgba(25,22,20,0.5)');
  g.addColorStop(1, 'rgba(25,22,20,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const groundTex = groundTexture();
const landTex = landTexture();
const concreteTex = concreteTexture();
const rocketTex = rocketTexture();
const smokeTex = smokeTexture();
const glowTex = glowTexture();
const scorchTex = scorchTexture();

/* ========================= sky, stars, lights ========================== */

const SUN_DIR = new THREE.Vector3(0.55, 0.6, 0.58).normalize();

const sunLight = new THREE.DirectionalLight(0xffefd8, 3.2);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -280;
sunLight.shadow.camera.right = 280;
sunLight.shadow.camera.top = 280;
sunLight.shadow.camera.bottom = -280;
sunLight.shadow.camera.near = 100;
sunLight.shadow.camera.far = 1400;
sunLight.shadow.bias = -0.0004;
sunLight.shadow.normalBias = 0.9;
scene.add(sunLight);
const sunTarget = new THREE.Object3D();
scene.add(sunTarget);
sunLight.target = sunTarget;

scene.add(new THREE.HemisphereLight(0x9db8d9, 0x4a5138, 0.55));

const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  fog: false,
  uniforms: {
    uSun: { value: SUN_DIR.clone() },
    uCamAlt: { value: 0 },
  },
  vertexShader: [
    'varying vec3 vDir;',
    'void main() {',
    '  vDir = position;',
    '  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);',
    '}',
  ].join('\n'),
  fragmentShader: [
    'varying vec3 vDir;',
    'uniform vec3 uSun;',
    'uniform float uCamAlt;',
    'void main() {',
    '  vec3 d = normalize(vDir);',
    '  float h = d.y;',
    '  float tt = pow(clamp(1.0 - max(h, 0.0), 0.0, 1.0), 3.2);',
    '  vec3 zenith = vec3(0.10, 0.30, 0.68);',
    '  vec3 horizon = vec3(0.68, 0.80, 0.93);',
    '  vec3 col = mix(zenith, horizon, tt);',
    '  col = mix(col, horizon * 0.92, smoothstep(0.0, -0.12, h));',
    '  float sd = clamp(dot(d, uSun), 0.0, 1.0);',
    '  col += vec3(1.0, 0.92, 0.78) * pow(sd, 900.0) * 18.0;',
    '  col += vec3(1.0, 0.78, 0.52) * pow(sd, 20.0) * 0.22;',
    '  float s = smoothstep(25000.0, 125000.0, uCamAlt);',
    '  vec3 space = vec3(0.0015, 0.002, 0.006);',
    '  float limb = pow(clamp(1.0 - abs(h) * 3.5, 0.0, 1.0), 3.0);',
    '  space += vec3(0.10, 0.28, 0.70) * limb * 0.85;',
    '  space += vec3(1.0, 0.95, 0.85) * pow(sd, 300.0) * 10.0;',
    '  col = mix(col, space, s);',
    '  gl_FragColor = vec4(col, 1.0);',
    '}',
  ].join('\n'),
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(1.8e6, 40, 20), skyMat);
sky.renderOrder = -10;
sky.frustumCulled = false;
scene.add(sky);

const starMat = new THREE.PointsMaterial({
  size: 2.6,
  sizeAttenuation: false,
  vertexColors: true,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  depthTest: false,
  fog: false,
});
const stars = (() => {
  const N = 2600;
  const pos = new Float32Array(N * 3);
  const col = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    const z = Math.random() * 2 - 1;
    const ph = Math.random() * Math.PI * 2;
    const rxy = Math.sqrt(Math.max(0, 1 - z * z));
    pos[i * 3] = Math.cos(ph) * rxy * 1.7e6;
    pos[i * 3 + 1] = z * 1.7e6;
    pos[i * 3 + 2] = Math.sin(ph) * rxy * 1.7e6;
    const b = 0.3 + 0.7 * Math.random() * Math.random();
    const warm = Math.random();
    col[i * 3] = b * (0.8 + 0.2 * warm);
    col[i * 3 + 1] = b * 0.92;
    col[i * 3 + 2] = b * (1.0 - 0.15 * warm);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const pts = new THREE.Points(g, starMat);
  pts.renderOrder = -9;
  pts.frustumCulled = false;
  scene.add(pts);
  return pts;
})();

/* ============================ postprocessing =========================== */

const composer = new EffectComposer(
  renderer,
  new THREE.WebGLRenderTarget(window.innerWidth, window.innerHeight, { type: THREE.HalfFloatType, samples: 4 })
);
composer.setPixelRatio(renderer.getPixelRatio());
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.5, 0.45, 0.85);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

/* ============================== terrain ================================ */

const GROUND_Y = -0.62;
const COAST_X = 2600;
const RB = 6371000;

function bendGeometry(geo: THREE.BufferGeometry, offX: number, offZ: number): void {
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const wx = pos.getX(i) + offX;
    const wz = pos.getZ(i) + offZ;
    pos.setY(i, pos.getY(i) - (wx * wx + wz * wz) / (2 * RB));
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
}

const landMat = new THREE.MeshStandardMaterial({ map: landTex, roughness: 1, metalness: 0 });
const oceanMat = new THREE.MeshStandardMaterial({ color: 0x16456b, roughness: 0.38, metalness: 0.02 });

function bigPlane(size: number, segs: number, offX: number, mat: THREE.Material, baseY: number, receive: boolean): THREE.Mesh {
  const geo = new THREE.PlaneGeometry(size, size, segs, segs);
  geo.rotateX(-Math.PI / 2);
  bendGeometry(geo, offX, 0);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(offX, baseY, 0);
  mesh.receiveShadow = receive;
  scene.add(mesh);
  return mesh;
}

bigPlane(3.2e6, 200, COAST_X - 1.6e6, landMat, -0.7, true);
const oceanMesh = bigPlane(3.2e6, 200, COAST_X + 1.6e6, oceanMat, -1.9, false);
oceanMesh.receiveShadow = false;

const diskMat = new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1, metalness: 0 });
const diskGeo = new THREE.RingGeometry(0.6, 2600, 120, 26);
diskGeo.rotateX(-Math.PI / 2);
bendGeometry(diskGeo, 0, 0);
const disk = new THREE.Mesh(diskGeo, diskMat);
disk.position.y = GROUND_Y;
disk.receiveShadow = true;
scene.add(disk);

const roadMat = new THREE.MeshStandardMaterial({ color: 0x2e2f31, roughness: 0.92, metalness: 0 });
function addRoad(offX: number, offZ: number, w: number, l: number, alongZ: boolean): void {
  const geo = new THREE.PlaneGeometry(alongZ ? w : l, alongZ ? l : w, 24, 24);
  geo.rotateX(-Math.PI / 2);
  bendGeometry(geo, offX, offZ);
  const mesh = new THREE.Mesh(geo, roadMat);
  mesh.position.set(offX, GROUND_Y + 0.06, offZ);
  mesh.receiveShadow = true;
  scene.add(mesh);
}
addRoad(-70, 0, 12, 3600, true);
addRoad(-140, 55, 9, 240, false);

function addBuilding(x: number, z: number, w: number, d: number, h: number, color: number, rotY: number): void {
  const mesh = new THREE.Mesh(
    new THREE.BoxGeometry(w, h, d),
    new THREE.MeshStandardMaterial({ color, roughness: 0.85, metalness: 0.05 })
  );
  mesh.position.set(x, GROUND_Y + h / 2, z);
  mesh.rotation.y = rotY;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);
}
addBuilding(-240, -160, 55, 24, 12, 0xd8dade, 0.2);
addBuilding(-330, 70, 42, 30, 10, 0xcfd3d6, -0.4);
addBuilding(-190, 280, 36, 20, 9, 0xe2e4e6, 0.9);
addBuilding(90, -430, 46, 26, 11, 0xd4d7da, 0.5);
addBuilding(420, 340, 38, 22, 10, 0xdadde0, -0.2);
addBuilding(-520, -420, 60, 28, 13, 0xc9cdd1, 0.1);
addBuilding(760, -180, 34, 20, 9, 0xe0e2e4, 1.2);
addBuilding(-700, 300, 48, 24, 11, 0xd6d9dc, 0.7);

const tankMat = new THREE.MeshStandardMaterial({ color: 0xf2f4f5, roughness: 0.5, metalness: 0.15 });
function addTank(x: number, z: number, r: number, h: number): void {
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 24), tankMat);
  mesh.position.set(x, GROUND_Y + h / 2, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);
}
addTank(170, -230, 9, 26);
addTank(-300, -350, 8, 22);

const bushGeo = new THREE.IcosahedronGeometry(1, 0);
const bushMat = new THREE.MeshStandardMaterial({ color: 0x3f5228, roughness: 1, flatShading: true });
const bushes = new THREE.InstancedMesh(bushGeo, bushMat, 140);
{
  const m4 = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const e = new THREE.Euler();
  const p = new THREE.Vector3();
  const s = new THREE.Vector3();
  for (let i = 0; i < 140; i++) {
    const a = Math.random() * Math.PI * 2;
    const r = 70 + Math.random() * 950;
    p.set(Math.cos(a) * r, GROUND_Y + 0.35, Math.sin(a) * r);
    const sc = 0.8 + Math.random() * 1.9;
    s.set(sc, sc * 0.65, sc);
    e.set(0, Math.random() * Math.PI, 0);
    q.setFromEuler(e);
    m4.compose(p, q, s);
    bushes.setMatrixAt(i, m4);
  }
  bushes.instanceMatrix.needsUpdate = true;
  bushes.castShadow = true;
  scene.add(bushes);
}

/* =============================== launch pad ============================ */

const slabMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.95, metalness: 0.02 });
function slabBox(w: number, h: number, d: number, x: number, y: number, z: number, mat: THREE.Material): void {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);
}
slabBox(36, 3, 12, 0, -1.5, -12, slabMat);
slabBox(36, 3, 12, 0, -1.5, 12, slabMat);
slabBox(12, 3, 12, -12, -1.5, 0, slabMat);
slabBox(12, 3, 12, 12, -1.5, 0, slabMat);

const trenchMat = new THREE.MeshStandardMaterial({ color: 0x0d0e10, roughness: 1 });
slabBox(13, 6, 13, 0, -3.2, 0, trenchMat);
slabBox(16, 0.8, 10, 26, -0.45, 0, trenchMat);
slabBox(16, 0.8, 10, -26, -0.45, 0, trenchMat);
const steelMat = new THREE.MeshStandardMaterial({ color: 0x4a4f55, roughness: 0.55, metalness: 0.6 });
slabBox(16, 1.2, 0.6, 26, 0.35, -5.3, steelMat);
slabBox(16, 1.2, 0.6, 26, 0.35, 5.3, steelMat);
slabBox(16, 1.2, 0.6, -26, 0.35, -5.3, steelMat);
slabBox(16, 1.2, 0.6, -26, 0.35, 5.3, steelMat);

const scorch = new THREE.Mesh(
  new THREE.RingGeometry(8.8, 16, 40, 1),
  new THREE.MeshBasicMaterial({ map: scorchTex, transparent: true, depthWrite: false })
);
scorch.rotation.x = -Math.PI / 2;
scorch.position.y = 0.03;
scene.add(scorch);

for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
  slabBox(0.6, 2.6, 0.6, Math.cos(a) * 2.3, 1.3, Math.sin(a) * 2.3, steelMat);
}

/* ============================ launch tower ============================= */

const towerGeos: THREE.BufferGeometry[] = [];
{
  const W = 7, D = 7, H = 84;
  const legs = [[-1, -1], [1, -1], [-1, 1], [1, 1]];
  for (let i = 0; i < 4; i++) {
    const g = new THREE.BoxGeometry(0.9, H, 0.9);
    g.translate(legs[i][0] * W / 2, H / 2, legs[i][1] * D / 2);
    towerGeos.push(g);
  }
  for (let y = 7; y <= H; y += 7) {
    const g1 = new THREE.BoxGeometry(W, 0.35, 0.35); g1.translate(0, y, -D / 2); towerGeos.push(g1);
    const g2 = new THREE.BoxGeometry(W, 0.35, 0.35); g2.translate(0, y, D / 2); towerGeos.push(g2);
    const g3 = new THREE.BoxGeometry(0.35, 0.35, D); g3.translate(-W / 2, y, 0); towerGeos.push(g3);
    const g4 = new THREE.BoxGeometry(0.35, 0.35, D); g4.translate(W / 2, y, 0); towerGeos.push(g4);
  }
  for (let y = 0; y < H - 0.1; y += 7) {
    for (let sIdx = 0; sIdx < 2; sIdx++) {
      const s = sIdx === 0 ? 1 : -1;
      const len = Math.sqrt(W * W + 49);
      const g = new THREE.BoxGeometry(len, 0.25, 0.25);
      g.rotateZ(s * Math.atan2(7, W));
      g.translate(0, y + 3.5, s * D / 2);
      towerGeos.push(g);
    }
  }
  const p1 = new THREE.BoxGeometry(W + 5, 0.5, D + 5); p1.translate(0, 60, 0); towerGeos.push(p1);
  const p2 = new THREE.BoxGeometry(W + 5, 0.5, D + 5); p2.translate(0, 76, 0); towerGeos.push(p2);
  const p3 = new THREE.BoxGeometry(W + 3, 0.5, D + 3); p3.translate(0, H, 0); towerGeos.push(p3);
  const crane = new THREE.BoxGeometry(14, 0.8, 0.8); crane.translate(5, H + 2.5, 0); towerGeos.push(crane);
}
const towerMesh = new THREE.Mesh(mergeGeometries(towerGeos), steelMat);
towerMesh.position.set(-17, GROUND_Y, 0);
towerMesh.castShadow = true;
towerMesh.receiveShadow = true;
scene.add(towerMesh);

const armMat = new THREE.MeshStandardMaterial({ color: 0x8a8f94, roughness: 0.6, metalness: 0.4 });
const arms: THREE.Group[] = [];
for (let i = 0; i < 2; i++) {
  const grp = new THREE.Group();
  grp.position.set(-13.5, i === 0 ? 50 : 28, 0);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(11.6, 0.7, 1.4), armMat);
  arm.position.x = 5.8;
  arm.castShadow = true;
  grp.add(arm);
  scene.add(grp);
  arms.push(grp);
}

const UP = new THREE.Vector3(0, 1, 0);
function addStrut(parent: THREE.Object3D, ax: number, ay: number, az: number, bx: number, by: number, bz: number, r: number, mat: THREE.Material): void {
  const a = new THREE.Vector3(ax, ay, az);
  const b = new THREE.Vector3(bx, by, bz);
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 6), mat);
  mesh.position.copy(a).addScaledVector(dir, 0.5);
  mesh.quaternion.setFromUnitVectors(UP, dir.normalize());
  mesh.castShadow = true;
  parent.add(mesh);
}

const beaconMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 0.25, 0.25) });
const beaconGeo = new THREE.SphereGeometry(0.7, 8, 8);
const mastAngles = [0.3, 2.4, 4.5];
for (let mi = 0; mi < 4; mi++) {
  const mx = mi < 2 ? -85 : 85;
  const mz = mi % 2 === 0 ? -85 : 85;
  const grp = new THREE.Group();
  grp.position.set(mx, GROUND_Y, mz);
  const tops: number[][] = [];
  for (let i = 0; i < 3; i++) {
    const a = mastAngles[i];
    const bx = Math.cos(a) * 5, bz = Math.sin(a) * 5;
    addStrut(grp, bx, 0, bz, 0, 112, 0, 0.45, steelMat);
    tops.push([bx * 0.125, 98, bz * 0.125]);
  }
  for (let i = 0; i < 3; i++) {
    const j = (i + 1) % 3;
    addStrut(grp, tops[i][0], 98, tops[i][2], tops[j][0], 98, tops[j][2], 0.18, steelMat);
  }
  addStrut(grp, -7, 104, 0, 7, 104, 0, 0.22, steelMat);
  const beacon = new THREE.Mesh(beaconGeo, beaconMat);
  beacon.position.set(0, 113.2, 0);
  grp.add(beacon);
  scene.add(grp);
}

/* ================================ rocket =============================== */

const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

const whiteMat = new THREE.MeshStandardMaterial({ map: rocketTex, roughness: 0.42, metalness: 0.12 });
const plainWhiteMat = new THREE.MeshStandardMaterial({ color: 0xf2f4f6, roughness: 0.45, metalness: 0.1 });
const darkMat = new THREE.MeshStandardMaterial({ color: 0x17181c, roughness: 0.55, metalness: 0.3 });
const nozzleMat = new THREE.MeshStandardMaterial({
  color: 0x2a2c30, metalness: 0.85, roughness: 0.4,
  emissive: 0xff5a00, emissiveIntensity: 0.04, side: THREE.DoubleSide,
});

const stage1 = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 39.5, 48), whiteMat);
stage1.position.y = 24.25;
rocketGroup.add(stage1);

const engSec = new THREE.Mesh(new THREE.CylinderGeometry(1.75, 1.55, 2.6, 32), darkMat);
engSec.position.y = 3.3;
rocketGroup.add(engSec);

const interstage = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 6, 48), darkMat);
interstage.position.y = 47;
rocketGroup.add(interstage);

const stage2 = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 7, 48), plainWhiteMat);
stage2.position.y = 53.5;
rocketGroup.add(stage2);

const band = new THREE.Mesh(new THREE.TorusGeometry(1.87, 0.1, 8, 48), darkMat);
band.rotation.x = Math.PI / 2;
band.position.y = 44.2;
rocketGroup.add(band);

const fairingPts: THREE.Vector2[] = [];
for (let i = 0; i <= 16; i++) {
  const tt = i / 16;
  fairingPts.push(new THREE.Vector2(Math.max(1.85 * Math.sqrt(Math.max(0, 1 - tt * tt)), 0.001), tt * 12.5));
}
const fairing = new THREE.Mesh(new THREE.LatheGeometry(fairingPts, 48), plainWhiteMat);
fairing.position.y = 57;
rocketGroup.add(fairing);

const seam = new THREE.Mesh(new THREE.TorusGeometry(1.86, 0.04, 8, 48), darkMat);
seam.rotation.x = Math.PI / 2;
seam.position.y = 57.05;
rocketGroup.add(seam);

const finGeo = new THREE.BoxGeometry(1.5, 1.1, 0.14);
const finMat = new THREE.MeshStandardMaterial({ color: 0x555a60, roughness: 0.5, metalness: 0.6 });
for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
  const fin = new THREE.Mesh(finGeo, finMat);
  fin.position.set(Math.cos(a) * 2.45, 41.5, Math.sin(a) * 2.45);
  fin.rotation.y = -a;
  rocketGroup.add(fin);
}

const nozPts = [
  new THREE.Vector2(0.52, 0), new THREE.Vector2(0.5, 0.08), new THREE.Vector2(0.38, 0.45),
  new THREE.Vector2(0.26, 1.0), new THREE.Vector2(0.19, 1.5), new THREE.Vector2(0.16, 1.9),
];
const nozGeo = new THREE.LatheGeometry(nozPts, 16);
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2;
  const noz = new THREE.Mesh(nozGeo, nozzleMat);
  noz.position.set(Math.cos(a) * 1.12, 0, Math.sin(a) * 1.12);
  rocketGroup.add(noz);
}
const centerNoz = new THREE.Mesh(nozGeo, nozzleMat);
rocketGroup.add(centerNoz);

rocketGroup.traverse((o) => {
  const m = o as THREE.Mesh;
  if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; }
});

/* ================================ plume ================================ */

const plumeVert = [
  'varying float v;',
  'void main() {',
  '  v = clamp(0.5 - position.y, 0.0, 1.0);',
  '  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);',
  '}',
].join('\n');
const plumeFrag = [
  'uniform float uTime;',
  'uniform float uIntensity;',
  'uniform float uDiamonds;',
  'uniform vec3 uCore;',
  'uniform vec3 uTail;',
  'varying float v;',
  'void main() {',
  '  vec3 col = mix(uCore, uTail, smoothstep(0.02, 0.75, v));',
  '  float dia = (0.5 + 0.5 * sin(v * 42.0 - uTime * 6.0)) * exp(-v * 4.5);',
  '  col *= 1.0 + dia * uDiamonds;',
  '  float a = (1.0 - smoothstep(0.62, 1.0, v)) * uIntensity;',
  '  gl_FragColor = vec4(col, a);',
  '}',
].join('\n');

function makePlumeMaterial(core: THREE.Color, tail: THREE.Color, diamonds: number): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    vertexShader: plumeVert,
    fragmentShader: plumeFrag,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: { value: 0 },
      uIntensity: { value: 0.8 },
      uDiamonds: { value: diamonds },
      uCore: { value: core },
      uTail: { value: tail },
    },
  });
}

const plumeGroup = new THREE.Group();
rocketGroup.add(plumeGroup);

const plumeOuterMat = makePlumeMaterial(new THREE.Color(3.2, 2.6, 2.0), new THREE.Color(1.4, 0.5, 0.15), 0.35);
const plumeInnerMat = makePlumeMaterial(new THREE.Color(7, 6.5, 5.5), new THREE.Color(2.5, 0.9, 0.25), 1.0);
const plumeGeo = new THREE.CylinderGeometry(0.35, 1.0, 1, 20, 8, true);
const plumeOuter = new THREE.Mesh(plumeGeo, plumeOuterMat);
const plumeInner = new THREE.Mesh(plumeGeo, plumeInnerMat);
plumeOuter.castShadow = false;
plumeInner.castShadow = false;
plumeGroup.add(plumeOuter);
plumeGroup.add(plumeInner);

const glowMat = new THREE.SpriteMaterial({
  map: glowTex, color: 0xffc27a, transparent: true,
  blending: THREE.AdditiveBlending, depthWrite: false,
});
const glow = new THREE.Sprite(glowMat);
glow.position.set(0, 0.5, 0);
rocketGroup.add(glow);

const engineLight = new THREE.PointLight(0xffb060, 0, 0, 2);
scene.add(engineLight);
const padGlow = new THREE.PointLight(0xff9540, 0, 0, 2);
padGlow.position.set(0, 1.5, 0);
scene.add(padGlow);

/* ============================ smoke particles ========================== */

interface Puff {
  sprite: THREE.Sprite;
  mat: THREE.SpriteMaterial;
  vel: THREE.Vector3;
  age: number;
  life: number;
  size: number;
  grow: number;
  peak: number;
  alive: boolean;
}
const puffs: Puff[] = [];
for (let i = 0; i < 400; i++) {
  const mat = new THREE.SpriteMaterial({
    map: smokeTex, transparent: true, depthWrite: false, opacity: 0,
  });
  const sprite = new THREE.Sprite(mat);
  sprite.visible = false;
  scene.add(sprite);
  puffs.push({ sprite, mat, vel: new THREE.Vector3(), age: 0, life: 1, size: 10, grow: 2, peak: 0.8, alive: false });
}
let smokeAcc = 0;

function spawnPuff(): void {
  for (let i = 0; i < puffs.length; i++) {
    const p = puffs[i];
    if (p.alive) continue;
    p.alive = true;
    p.age = 0;
    p.life = 12 + Math.random() * 16;
    p.size = 9 + Math.random() * 13;
    p.grow = 2.2 + Math.random() * 2.4;
    p.peak = 0.55 + Math.random() * 0.35;
    const a = Math.random() * Math.PI * 2;
    const sp = 16 + Math.random() * 36;
    p.sprite.position.set((Math.random() - 0.5) * 8, -0.6 + Math.random() * 1.2, (Math.random() - 0.5) * 8);
    p.vel.set(Math.cos(a) * sp, 0.5 + Math.random() * 2.5, Math.sin(a) * sp);
    p.sprite.visible = true;
    p.mat.rotation = Math.random() * Math.PI;
    return;
  }
}

function updateSmoke(dt: number, simDt: number, st: RocketState): void {
  const thrustOn = st.t < 200;
  const groundF = Math.max(0, 1 - st.alt / 240);
  const rate = thrustOn ? 150 * (0.22 + groundF) : 0;
  smokeAcc += rate * simDt;
  if (smokeAcc > 90) smokeAcc = 90;
  while (smokeAcc >= 1) { smokeAcc -= 1; spawnPuff(); }
  const drag = Math.exp(-dt * 1.1);
  for (let i = 0; i < puffs.length; i++) {
    const p = puffs[i];
    if (!p.alive) continue;
    p.age += dt;
    if (p.age >= p.life) { p.alive = false; p.sprite.visible = false; continue; }
    p.vel.multiplyScalar(drag);
    if (p.age > p.life * 0.3) p.vel.y += 2.4 * dt;
    p.sprite.position.addScaledVector(p.vel, dt);
    if (p.sprite.position.y < -0.4) p.sprite.position.y = -0.4;
    const u = p.age / p.life;
    const s = p.size * (1 + u * p.grow);
    p.sprite.scale.set(s, s, 1);
    const fade = smooth01(u / 0.1) * (1 - smooth01((u - 0.5) / 0.5));
    p.mat.opacity = 0.55 * fade * p.peak;
    const warm = Math.max(0, 1 - u * 3.5);
    p.mat.color.setRGB(1, 1 - 0.3 * warm, 1 - 0.6 * warm);
  }
}

/* ============================== contrail =============================== */

const MAXP = 9000;
const trailArr = new Float32Array(MAXP * 3);
const trailGeo = new THREE.BufferGeometry();
const trailPos = new THREE.BufferAttribute(trailArr, 3);
trailPos.setUsage(THREE.DynamicDrawUsage);
trailGeo.setAttribute('position', trailPos);
trailGeo.setDrawRange(0, 0);
trailGeo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 200000, 0), 4e6);
const trailMat = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.6 });
const trailLine = new THREE.Line(trailGeo, trailMat);
trailLine.frustumCulled = false;
scene.add(trailLine);

let drawnStart = -1;
let drawnCount = 0;
function updateTrail(dt: number): void {
  const n = sim.trail.length;
  const start = Math.max(0, n - MAXP);
  const count = n - start;
  if (start !== drawnStart || count !== drawnCount) {
    for (let i = 0; i < count; i++) {
      const p = sim.trail[start + i];
      trailArr[i * 3] = p.x;
      trailArr[i * 3 + 1] = p.y;
      trailArr[i * 3 + 2] = p.z;
    }
    drawnStart = start;
    drawnCount = count;
    trailGeo.setDrawRange(0, count);
  }
  for (let i = 0; i < count; i++) {
    if (trailArr[i * 3 + 1] > 5000) {
      trailArr[i * 3 + 1] += dt * 0.55;
      trailArr[i * 3 + 2] += dt * 0.45;
    }
  }
  trailPos.needsUpdate = true;
}

/* ================================= HUD ================================= */

const hud = document.createElement('div');
hud.style.cssText = 'position:fixed;top:10px;left:10px;padding:10px 12px;background:rgba(8,12,18,0.55);' +
  'color:#dfe9f2;font:12px/1.55 monospace;border-radius:8px;user-select:none;pointer-events:none;z-index:10;';
const titleEl = document.createElement('div');
titleEl.textContent = 'FALCON 9 — CAPE CANAVERAL';
titleEl.style.cssText = 'color:#8fc3e8;letter-spacing:1px;';
hud.appendChild(titleEl);
const timeEl = document.createElement('div');
const altEl = document.createElement('div');
const velEl = document.createElement('div');
const spdEl = document.createElement('div');
hud.appendChild(timeEl);
hud.appendChild(altEl);
hud.appendChild(velEl);
hud.appendChild(spdEl);
const btnRow = document.createElement('div');
btnRow.style.cssText = 'margin-top:6px;pointer-events:auto;';
hud.appendChild(btnRow);
const buttons: HTMLButtonElement[] = [];
function makeBtn(label: string, v: number): void {
  const b = document.createElement('button');
  b.textContent = label;
  b.dataset.v = '' + v;
  b.style.cssText = 'margin-right:4px;padding:2px 9px;background:#20242a;color:#cfe3f2;border:1px solid #56788f;' +
    'border-radius:4px;cursor:pointer;font:12px monospace;';
  b.addEventListener('click', () => { sim.setViewerSpeed(v); b.blur(); });
  btnRow.appendChild(b);
  buttons.push(b);
}
makeBtn('×1', 1);
makeBtn('×10', 10);
makeBtn('×30', 30);
const pauseBtn = document.createElement('button');
pauseBtn.textContent = '⏸ pause';
pauseBtn.style.cssText = 'padding:2px 9px;background:#20242a;color:#cfe3f2;border:1px solid #56788f;border-radius:4px;cursor:pointer;font:12px monospace;';
pauseBtn.addEventListener('click', () => { sim.paused = !sim.paused; pauseBtn.blur(); });
btnRow.appendChild(pauseBtn);
const hintEl = document.createElement('div');
hintEl.textContent = 'keys 1/2/3 speed · space pause · R reset';
hintEl.style.cssText = 'margin-top:5px;color:#7d8ea0;font-size:10px;';
hud.appendChild(hintEl);
document.body.appendChild(hud);

function fmtT(t: number): string {
  const h = Math.floor(t / 3600);
  const m = Math.floor((t % 3600) / 60);
  const s = t % 60;
  return 'T+' + p2(h) + ':' + p2(m) + ':' + (s < 10 ? '0' : '') + s.toFixed(1);
}
function updateHud(st: RocketState): void {
  timeEl.textContent = fmtT(st.t);
  altEl.textContent = 'ALT ' + (st.alt / 1000).toFixed(3) + ' km';
  velEl.textContent = 'VEL ' + Math.round(st.speed) + ' m/s  ·  PITCH ' + Math.round((st.pitch * 180) / Math.PI) + '°';
  const cur = sim.playbackSpeed();
  spdEl.textContent = 'SPEED ×' + cur + (sim.paused ? '  (paused)' : '');
  for (let i = 0; i < buttons.length; i++) {
    buttons[i].style.background = parseFloat(buttons[i].dataset.v ?? '0') === cur ? '#155a74' : '#20242a';
  }
  pauseBtn.textContent = sim.paused ? '▶ resume' : '⏸ pause';
}

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === '1') sim.setViewerSpeed(1);
  else if (e.key === '2') sim.setViewerSpeed(10);
  else if (e.key === '3') sim.setViewerSpeed(30);
  else if (e.key === ' ') { sim.paused = !sim.paused; e.preventDefault(); }
  else if (e.key === 'r' || e.key === 'R') sim.reset();
});

/* ================================ camera =============================== */

const lookCur = new THREE.Vector3(0, 42, 0);
const desired = new THREE.Vector3();
const lookT = new THREE.Vector3();
camera.lookAt(lookCur);

function updateCamera(dt: number, st: RocketState): void {
  const x = sim.posX;
  const y = sim.posY;
  if (st.alt > 95) {
    const sp = Math.max(st.speed, 0.001);
    const vdx = sim.velX / sp;
    const vdy = sim.velY / sp;
    desired.set(x - vdx * 62 - vdy * 30, y - vdy * 62 + vdx * 30, 30);
    lookT.set(x + vdx * 22, y + vdy * 22, 0);
  } else {
    desired.set(-46, 7, 132);
    lookT.set(0, 42, 0);
  }
  if (desired.y < 2.5) desired.y = 2.5;
  camera.position.lerp(desired, 1 - Math.exp(-2.6 * dt));
  lookCur.lerp(lookT, 1 - Math.exp(-3.6 * dt));
  camera.lookAt(lookCur);
}

/* ============================ per-frame updates ======================== */

function updatePlume(st: RocketState, elapsed: number): void {
  const thrustOn = st.t < 200;
  const flick = 0.8 + 0.14 * Math.sin(elapsed * 43.7) + 0.09 * Math.sin(elapsed * 89.3 + 2.1);
  const thin = 1 - Math.exp(-Math.max(st.alt, 0) / 9000);
  plumeGroup.visible = thrustOn;
  glow.visible = thrustOn;
  if (thrustOn) {
    const L = (15 + 150 * thin) * (0.92 + 0.1 * flick);
    const wO = 2.3 + 6.2 * thin;
    plumeOuter.scale.set(wO, L, wO);
    plumeOuter.position.y = 0.9 - L / 2;
    const wI = 1.05 + 1.9 * thin;
    plumeInner.scale.set(wI, L * 0.52, wI);
    plumeInner.position.y = 0.9 - L * 0.26;
    glow.scale.setScalar(6.5 * (0.9 + 0.25 * flick));
    plumeOuterMat.uniforms.uTime.value = elapsed;
    plumeInnerMat.uniforms.uTime.value = elapsed;
    plumeOuterMat.uniforms.uIntensity.value = 0.5 * (0.85 + 0.3 * flick);
    plumeInnerMat.uniforms.uIntensity.value = 0.9 * (0.85 + 0.3 * flick);
  }
  engineLight.intensity = thrustOn ? 90000 * flick : 0;
  engineLight.position.set(sim.posX, sim.posY - 2, 0);
  padGlow.intensity = thrustOn ? 80000 * flick * Math.max(0, 1 - st.alt / 260) : 0;
  nozzleMat.emissiveIntensity = thrustOn ? 2.6 * flick : 0.04;
}

function updateSky(st: RocketState, elapsed: number): void {
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  skyMat.uniforms.uCamAlt.value = st.alt;
  const so = smooth01((st.alt - 68000) / 32000);
  starMat.opacity = so * (0.85 + 0.1 * Math.sin(elapsed * 2.7));
  stars.visible = so > 0.01;
  const k = smooth01((camera.position.y - 25000) / 130000);
  fog.near = 3000 + k * 4e6;
  fog.far = 230000 + k * 8e6;
  sunLight.position.set(sim.posX + SUN_DIR.x * 700, sim.posY + SUN_DIR.y * 700, SUN_DIR.z * 700);
  sunTarget.position.set(sim.posX, sim.posY, 0);
  const b = 0.5 + 0.5 * Math.sin(elapsed * 3.1);
  beaconMat.color.setRGB(1.5 + 2.5 * b, 0.2, 0.2);
}

function updateArms(st: RocketState): void {
  const a = smooth01((st.t - 0.3) / 2.5) * 1.25;
  arms[0].rotation.y = -a;
  arms[1].rotation.y = -a * 0.85;
}

/* ============================== render loop ============================ */

const clock = new THREE.Clock();
let elapsed = 0;
let readyFlag = false;

renderer.setAnimationLoop(() => {
  const delta = clock.getDelta();
  elapsed += delta;
  const simDt = sim.paused ? 0 : Math.min(delta, 1 / 30) * sim.playbackSpeed();
  if (!sim.paused && simDt > 0) sim.step(simDt);
  const st = sim.state();

  rocketGroup.position.set(sim.posX, sim.posY, 0);
  rocketGroup.rotation.z = -st.pitch;

  updatePlume(st, elapsed);
  updateSmoke(delta, simDt, st);
  updateTrail(delta);
  updateSky(st, elapsed);
  updateCamera(delta, st);
  updateArms(st);
  updateHud(st);

  composer.render();

  if (!readyFlag) {
    readyFlag = true;
    (window as any).__ready = true;
  }
});

window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
});

/* ================================ exports ============================== */

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```