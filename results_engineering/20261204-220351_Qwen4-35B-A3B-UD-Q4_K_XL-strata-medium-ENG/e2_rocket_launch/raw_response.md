```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';

// ============================ PHYSICS ============================
const G0 = 9.81;
const REARTH = 6371000;
const M0 = 550000;
const DRYMASS = 220000;
const T0 = 1.3 * M0 * G0;   // liftoff thrust
const BURN = 200;           // s

function massAt(t: number): number {
  return t >= BURN ? DRYMASS : M0 - (M0 - DRYMASS) * (t / BURN);
}
function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t <= 150) return 0.5 * Math.pow((t - 10) / 140, 1.15);
  return Math.min(1.45, 0.5 + (t - 150) * 0.004);
}
function gravityAt(h: number): number {
  const r = REARTH / (REARTH + Math.max(h, 0));
  return G0 * r * r;
}

let pt = 0, px = 0, py = 0, pvx = 0, pvy = 0, pPitch = 0, pThrust = T0;
let userSpeed: number | null = null;

function innerStep(dt: number): void {
  if (!(dt > 0)) { pThrust = pt < BURN ? Math.min(T0, 3 * massAt(pt) * gravityAt(py)) : 0; return; }
  const n = Math.max(1, Math.ceil(dt / 0.02));
  const h = dt / n;
  for (let i = 0; i < n; i++) {
    const m = massAt(pt);
    const g = gravityAt(py);
    pThrust = pt < BURN ? Math.min(T0, 3 * m * g) : 0;
    pPitch = pitchAt(pt);
    const av = pThrust * Math.cos(pPitch) / m - g;
    const ah = pThrust * Math.sin(pPitch) / m;
    pvy += av * h;
    pvx += ah * h;
    py += pvy * h;
    px += pvx * h;
    if (py <= 0) { py = 0; if (pvy < 0) pvy = 0; }
    if (px < 0) { px = 0; if (pvx < 0) pvx = 0; }
    pt += h;
  }
}

function currentSpeed(): number {
  return userSpeed !== null ? userSpeed : (pt < 10 ? 1 : 10);
}

const rocketTrail: { x: number; y: number; z: number }[] = [];
const trailTimes: number[] = [];

const rocketApi = {
  trail: rocketTrail,
  paused: false,
  reset(): void {
    pt = 0; px = 0; py = 0; pvx = 0; pvy = 0; pPitch = 0; pThrust = T0;
    userSpeed = null;
    rocketTrail.length = 0;
    trailTimes.length = 0;
    camPhase = 'pad';
    camPos.set(70, 4, 95);
    camTarget.set(0, 35, 0);
  },
  step(dt: number): void {
    innerStep(dt);
    rocketTrail.push({ x: px, y: py, z: 0 });
    trailTimes.push(pt);
  },
  state(): { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number } {
    const m = massAt(pt);
    const g = gravityAt(py);
    const acc = pThrust * Math.cos(pPitch) / m - g;
    return {
      t: pt,
      alt: py,
      vel: pvy,
      acc,
      pitch: pPitch,
      speed: Math.hypot(pvx, pvy),
    };
  },
};

(window as any).__rocket = rocketApi;

// ============================ RENDERER / SCENE ============================
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.5, 8e6);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const rt = new THREE.WebGLRenderTarget(window.innerWidth, window.innerHeight, {
  samples: 4, type: THREE.HalfFloatType,
});
const composer = new EffectComposer(renderer, rt);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight), 0.85, 0.55, 1.0);
composer.addPass(bloom);
composer.addPass(new OutputPass());

scene.fog = new THREE.FogExp2(0xbcc9d6, 2.2e-4);

const sunDir = new THREE.Vector3(0.45, 0.6, 0.35).normalize();
const sun = new THREE.DirectionalLight(0xfff1dd, 3.0);
sun.position.copy(sunDir).multiplyScalar(2000);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -260; sun.shadow.camera.right = 260;
sun.shadow.camera.top = 260; sun.shadow.camera.bottom = -260;
sun.shadow.camera.near = 800; sun.shadow.camera.far = 3600;
sun.shadow.bias = -0.0006;
scene.add(sun);
scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0x9db8d8, 0x4a5240, 0.7);
scene.add(hemi);

// ============================ PROCEDURAL TEXTURES ============================
function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d')!;
  draw(g);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

const concreteTex = canvasTex(512, 512, (g) => {
  g.fillStyle = '#9b9b96'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) {
    const v = 140 + Math.random() * 50;
    g.fillStyle = `rgba(${v},${v},${v - 4},0.25)`;
    g.fillRect(Math.random() * 512, Math.random() * 512, 2, 2);
  }
  g.strokeStyle = 'rgba(70,70,68,0.55)'; g.lineWidth = 3;
  for (let i = 0; i <= 4; i++) {
    g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, 512); g.stroke();
    g.beginPath(); g.moveTo(0, i * 128); g.lineTo(512, i * 128); g.stroke();
  }
});
concreteTex.wrapS = concreteTex.wrapT = THREE.RepeatWrapping;
concreteTex.repeat.set(6, 6);

const groundTex = canvasTex(512, 512, (g) => {
  g.fillStyle = '#556236'; g.fillRect(0, 0, 512, 512);
  const cols = ['#5d6b39', '#6b7a44', '#4a5a2e', '#77804d', '#8a7a55'];
  for (let i = 0; i < 260; i++) {
    g.fillStyle = cols[(Math.random() * cols.length) | 0];
    g.globalAlpha = 0.35;
    const r = 6 + Math.random() * 30;
    g.beginPath();
    g.ellipse(Math.random() * 512, Math.random() * 512, r, r * (0.5 + Math.random()), Math.random() * 3, 0, 7);
    g.fill();
  }
  g.globalAlpha = 0.5;
  for (let i = 0; i < 2500; i++) {
    g.fillStyle = Math.random() < 0.5 ? '#3a4a26' : '#66713c';
    g.fillRect(Math.random() * 512, Math.random() * 512, 2, 2);
  }
  g.globalAlpha = 1;
});
groundTex.wrapS = groundTex.wrapT = THREE.RepeatWrapping;
groundTex.repeat.set(120, 120);

const markingsTex = canvasTex(512, 1024, (g) => {
  g.fillStyle = '#f4f4f2'; g.fillRect(0, 0, 512, 1024);
  g.fillStyle = '#111';
  g.save();
  g.translate(150, 930);
  g.rotate(-Math.PI / 2);
  g.font = 'bold 92px Arial, sans-serif';
  g.fillText('FALCON 9', 0, 0);
  g.restore();
  // flag
  const fx = 330, fy = 90, fw = 120, fh = 70;
  for (let i = 0; i < 7; i++) {
    g.fillStyle = i % 2 === 0 ? '#b22234' : '#ffffff';
    g.fillRect(fx, fy + i * fh / 7, fw, fh / 7 + 1);
  }
  g.fillStyle = '#3c3b6e'; g.fillRect(fx, fy, fw * 0.42, fh * 0.54);
  g.fillStyle = '#fff';
  for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) {
    g.fillRect(fx + 5 + c * 9, fy + 5 + r * 9, 3, 3);
  }
  g.strokeStyle = '#222'; g.lineWidth = 4;
  g.beginPath(); g.moveTo(0, 1000); g.lineTo(512, 1000); g.stroke();
});

const earthTex = canvasTex(1024, 512, (g) => {
  g.fillStyle = '#14456b'; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 160; i++) {
    g.fillStyle = Math.random() < 0.5 ? '#1a5580' : '#103a5c';
    g.globalAlpha = 0.3;
    g.beginPath();
    g.ellipse(Math.random() * 1024, Math.random() * 512, 20 + Math.random() * 90, 10 + Math.random() * 40, 0, 0, 7);
    g.fill();
  }
  g.globalAlpha = 0.9;
  for (let i = 0; i < 26; i++) {
    g.fillStyle = Math.random() < 0.6 ? '#57663c' : '#7d7452';
    g.beginPath();
    g.ellipse(Math.random() * 1024, 60 + Math.random() * 380, 25 + Math.random() * 80, 15 + Math.random() * 50, Math.random() * 3, 0, 7);
    g.fill();
  }
  g.globalAlpha = 0.35;
  g.fillStyle = '#ffffff';
  for (let i = 0; i < 90; i++) {
    g.beginPath();
    g.ellipse(Math.random() * 1024, Math.random() * 512, 30 + Math.random() * 110, 5 + Math.random() * 14, 0, 0, 7);
    g.fill();
  }
  g.globalAlpha = 1;
});

const softTex = canvasTex(128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 2, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,0.95)');
  gr.addColorStop(0.35, 'rgba(255,255,255,0.5)');
  gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
}, false);

// ============================ SKY / STARS / EARTH ============================
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: {
    uTop: { value: new THREE.Color(0.11, 0.28, 0.72) },
    uHorizon: { value: new THREE.Color(0.66, 0.75, 0.84) },
    uSunDir: { value: sunDir.clone() },
    uDark: { value: 0 },
  },
  vertexShader: `
    varying vec3 vDir;
    void main(){
      vDir = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: `
    varying vec3 vDir;
    uniform vec3 uTop; uniform vec3 uHorizon; uniform vec3 uSunDir; uniform float uDark;
    void main(){
      vec3 d = normalize(vDir);
      float h = max(d.y, 0.0);
      vec3 col = mix(uHorizon, uTop, pow(h, 0.42));
      float below = smoothstep(0.0, -0.25, d.y);
      col = mix(col, uHorizon * 0.5, below);
      float s = max(dot(d, uSunDir), 0.0);
      col += vec3(1.0, 0.86, 0.62) * (pow(s, 400.0) * 4.0 + pow(s, 18.0) * 0.16);
      col *= (1.0 - uDark);
      gl_FragColor = vec4(col, 1.0);
    }`,
});
const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(4.2e6, 32, 16), skyMat);
skyMesh.renderOrder = -10;
scene.add(skyMesh);

const starGeo = new THREE.BufferGeometry();
{
  const N = 2600, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    const u = Math.random() * 2 - 1, a = Math.random() * Math.PI * 2;
    const r = Math.sqrt(1 - u * u);
    pos[i * 3] = r * Math.cos(a) * 3.9e6;
    pos[i * 3 + 1] = Math.abs(u) * 3.9e6 * (Math.random() < 0.9 ? 1 : -0.2);
    pos[i * 3 + 2] = r * Math.sin(a) * 3.9e6;
  }
  starGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
}
const starMat = new THREE.PointsMaterial({
  color: 0xffffff, size: 2.2, sizeAttenuation: false,
  transparent: true, opacity: 0, depthWrite: false, fog: false,
});
const stars = new THREE.Points(starGeo, starMat);
scene.add(stars);

const earth = new THREE.Mesh(
  new THREE.SphereGeometry(REARTH, 96, 64),
  new THREE.MeshStandardMaterial({ map: earthTex, roughness: 1, metalness: 0 }));
earth.position.set(0, -REARTH, 0);
scene.add(earth);

// ============================ TERRAIN ============================
const ground = new THREE.Mesh(
  new THREE.CircleGeometry(26000, 96),
  new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1, metalness: 0 }));
ground.rotation.x = -Math.PI / 2;
ground.position.y = -0.05;
ground.receiveShadow = true;
scene.add(ground);

const roadMat = new THREE.MeshStandardMaterial({ color: 0x33343a, roughness: 0.95 });
for (const [w, l, x, z, rot] of [[14, 9000, 0, 0, 0], [12, 7000, -900, 300, Math.PI / 2], [12, 5000, 400, -1200, Math.PI / 2]] as const) {
  const road = new THREE.Mesh(new THREE.PlaneGeometry(w, l), roadMat);
  road.rotation.x = -Math.PI / 2;
  road.rotation.z = rot;
  road.position.set(x, 0.02, z);
  road.receiveShadow = true;
  scene.add(road);
}

const bldgCols = [0xd8d4cc, 0xbfc4c9, 0xc9b8a4, 0x9fb0bd];
for (let i = 0; i < 26; i++) {
  const a = Math.random() * Math.PI * 2;
  const d = 350 + Math.random() * 1400;
  const w = 12 + Math.random() * 30, h = 5 + Math.random() * 14, dp = 12 + Math.random() * 25;
  const b = new THREE.Mesh(
    new THREE.BoxGeometry(w, h, dp),
    new THREE.MeshStandardMaterial({ color: bldgCols[i % bldgCols.length], roughness: 0.9 }));
  b.position.set(Math.cos(a) * d, h / 2, Math.sin(a) * d);
  b.rotation.y = Math.random() * Math.PI;
  b.castShadow = true; b.receiveShadow = true;
  scene.add(b);
}

// ============================ LAUNCH PAD ============================
const padGroup = new THREE.Group();
const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.95, metalness: 0 });
for (const sx of [-1, 1]) {
  const slab = new THREE.Mesh(new THREE.BoxGeometry(31, 4, 70), concreteMat);
  slab.position.set(sx * 19.5, -2, 0);
  slab.receiveShadow = true; slab.castShadow = true;
  padGroup.add(slab);
}
const pit = new THREE.Mesh(new THREE.BoxGeometry(9, 3.4, 70),
  new THREE.MeshStandardMaterial({ color: 0x0d0d0f, roughness: 1 }));
pit.position.set(0, -2.2, 0);
padGroup.add(pit);
const deflector = new THREE.Mesh(new THREE.BoxGeometry(8, 1.6, 12),
  new THREE.MeshStandardMaterial({ color: 0x232326, roughness: 0.8, metalness: 0.4 }));
deflector.position.set(0, -1.4, 8);
deflector.rotation.x = -0.5;
padGroup.add(deflector);
for (const sz of [-1, 1]) {
  const port = new THREE.Mesh(new THREE.BoxGeometry(10, 2.5, 1.5),
    new THREE.MeshStandardMaterial({ color: 0x101012, roughness: 1 }));
  port.position.set(0, -1.6, sz * 35.2);
  padGroup.add(port);
}
scene.add(padGroup);

// lattice tower
const tower = new THREE.Group();
const towerMat = new THREE.MeshStandardMaterial({ color: 0xd7dbdf, roughness: 0.6, metalness: 0.5 });
const legGeo = new THREE.BoxGeometry(0.6, 88, 0.6);
for (const lx of [-3.4, 3.4]) for (const lz of [-3.4, 3.4]) {
  const leg = new THREE.Mesh(legGeo, towerMat);
  leg.position.set(lx, 44, lz);
  leg.castShadow = true;
  tower.add(leg);
}
const rungX = new THREE.BoxGeometry(7.4, 0.28, 0.28);
const rungZ = new THREE.BoxGeometry(0.28, 0.28, 7.4);
for (let y = 5; y < 88; y += 7) {
  for (const lz of [-3.4, 3.4]) {
    const r = new THREE.Mesh(rungX, towerMat); r.position.set(0, y, lz); tower.add(r);
  }
  for (const lx of [-3.4, 3.4]) {
    const r = new THREE.Mesh(rungZ, towerMat); r.position.set(lx, y, 0); tower.add(r);
  }
}
const platform = new THREE.Mesh(new THREE.BoxGeometry(9, 1.2, 9), towerMat);
platform.position.set(0, 88, 0); platform.castShadow = true;
tower.add(platform);
const arm = new THREE.Mesh(new THREE.BoxGeometry(9, 1.2, 1.6), towerMat);
arm.position.set(7.5, 60, 0); arm.castShadow = true;
tower.add(arm);
tower.position.set(-17, 0, 0);
scene.add(tower);

// lightning masts
const mastMat = new THREE.MeshStandardMaterial({ color: 0x5a5f66, roughness: 0.7, metalness: 0.6 });
for (const [mx, mz] of [[-170, -170], [170, -170], [-170, 170], [170, 170]] as const) {
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 1.8, 105, 8), mastMat);
  mast.position.set(mx, 52.5, mz);
  mast.castShadow = true;
  scene.add(mast);
  for (const ay of [70, 88, 102]) {
    const armM = new THREE.Mesh(new THREE.BoxGeometry(6, 0.3, 0.3), mastMat);
    armM.position.set(mx, ay, mz);
    scene.add(armM);
  }
}

// ============================ ROCKET ============================
const rocket = new THREE.Group();
const whiteMat = new THREE.MeshStandardMaterial({ map: markingsTex, roughness: 0.38, metalness: 0.25 });
const plainWhite = new THREE.MeshStandardMaterial({ color: 0xf2f2f0, roughness: 0.38, metalness: 0.25 });
const darkMat = new THREE.MeshStandardMaterial({ color: 0x16161a, roughness: 0.55, metalness: 0.4 });
const engineMat = new THREE.MeshStandardMaterial({ color: 0x35373c, roughness: 0.35, metalness: 0.9, side: THREE.DoubleSide });

const body = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 46, 48), whiteMat);
body.position.y = 27;
rocket.add(body);
const interstage = new THREE.Mesh(new THREE.CylinderGeometry(1.87, 1.87, 6, 48), darkMat);
interstage.position.y = 53;
rocket.add(interstage);
const engineSection = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 4, 48), darkMat);
engineSection.position.y = 2;
rocket.add(engineSection);
const baseShield = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 0.3, 48),
  new THREE.MeshStandardMaterial({ color: 0x1c1c1e, roughness: 0.9, metalness: 0.3 }));
baseShield.position.y = 0.15;
rocket.add(baseShield);

const fairingPts: THREE.Vector2[] = [
  new THREE.Vector2(1.85, 0), new THREE.Vector2(1.85, 3), new THREE.Vector2(1.8, 5.5),
  new THREE.Vector2(1.62, 8), new THREE.Vector2(1.3, 10.2), new THREE.Vector2(0.85, 12),
  new THREE.Vector2(0.4, 13.2), new THREE.Vector2(0.02, 14),
];
const fairing = new THREE.Mesh(new THREE.LatheGeometry(fairingPts, 48), plainWhite);
fairing.position.y = 56;
rocket.add(fairing);

const nozzleGeo = new THREE.CylinderGeometry(0.22, 0.42, 0.95, 12, 1, true);
const centerNozzle = new THREE.Mesh(nozzleGeo, engineMat);
centerNozzle.position.set(0, 0.5, 0);
rocket.add(centerNozzle);
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2;
  const nz = new THREE.Mesh(nozzleGeo, engineMat);
  nz.position.set(Math.cos(a) * 1.05, 0.5, Math.sin(a) * 1.05);
  rocket.add(nz);
}
const legGeoR = new THREE.BoxGeometry(0.35, 18, 1.4);
for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
  const leg = new THREE.Mesh(legGeoR, plainWhite);
  leg.position.set(Math.cos(a) * 1.95, 13, Math.sin(a) * 1.95);
  leg.rotation.y = -a;
  rocket.add(leg);
}
const finGeo = new THREE.BoxGeometry(0.14, 1.6, 1.1);
const finMat = new THREE.MeshStandardMaterial({ color: 0x6a6d72, roughness: 0.5, metalness: 0.8 });
for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2;
  const fin = new THREE.Mesh(finGeo, finMat);
  fin.position.set(Math.cos(a) * 2.05, 48.5, Math.sin(a) * 2.05);
  fin.rotation.y = -a;
  rocket.add(fin);
}
rocket.traverse((o) => { o.castShadow = true; });
scene.add(rocket);

// ============================ PLUME ============================
const plumeUniforms = {
  uGlow: { value: 3.0 },
  uDiamond: { value: 1.0 },
  uTime: { value: 0 },
};
const plumeMat = new THREE.ShaderMaterial({
  uniforms: plumeUniforms,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  vertexShader: `
    varying vec2 vUv;
    void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `
    varying vec2 vUv;
    uniform float uGlow; uniform float uDiamond; uniform float uTime;
    void main(){
      float v = vUv.y; // 1 = nozzle, 0 = tail
      float core = pow(clamp(v, 0.0, 1.0), 2.0);
      vec3 col = mix(vec3(1.0, 0.42, 0.08), vec3(1.0, 0.96, 0.88), pow(v, 4.0));
      float dia = 1.0 + uDiamond * 0.55 * sin(v * 55.0 - uTime * 30.0) * smoothstep(0.15, 0.85, v);
      float edge = smoothstep(0.0, 0.25, v);
      float a = core * edge * uGlow * dia;
      gl_FragColor = vec4(col * a, 1.0);
    }`,
});
const plumeGeo = new THREE.CylinderGeometry(1.25, 2.0, 1, 24, 1, true);
plumeGeo.translate(0, -0.5, 0);
const plume = new THREE.Mesh(plumeGeo, plumeMat);
plume.position.y = 0.4;
rocket.add(plume);

const glowSprites: THREE.Sprite[] = [];
for (let i = 0; i < 3; i++) {
  const m = new THREE.SpriteMaterial({
    map: softTex, color: 0xffe0b0, transparent: true,
    blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.9,
  });
  const s = new THREE.Sprite(m);
  s.position.set(0, 1.2, 0);
  s.scale.set(10, 10, 1);
  rocket.add(s);
  glowSprites.push(s);
}
const plumeLight = new THREE.PointLight(0xffc37a, 0, 900, 2);
plumeLight.position.set(0, 5, 0);
rocket.add(plumeLight);

// ============================ SMOKE PARTICLES ============================
interface SmokeP {
  sprite: THREE.Sprite; mat: THREE.SpriteMaterial;
  vx: number; vy: number; vz: number;
  life: number; max: number; grow: number; start: number; peak: number;
  active: boolean;
}
const smokePool: SmokeP[] = [];
for (let i = 0; i < 420; i++) {
  const mat = new THREE.SpriteMaterial({
    map: softTex, transparent: true, depthWrite: false, opacity: 0,
  });
  const sprite = new THREE.Sprite(mat);
  sprite.visible = false;
  scene.add(sprite);
  smokePool.push({
    sprite, mat, vx: 0, vy: 0, vz: 0, life: 0, max: 1, grow: 1, start: 1, peak: 0, active: false,
  });
}
let spawnAcc = 0;

function spawnSmoke(): void {
  for (const p of smokePool) {
    if (p.active) continue;
    const a = Math.random() * Math.PI * 2;
    const sp = 16 + Math.random() * 30;
    p.vx = Math.cos(a) * sp; p.vz = Math.sin(a) * sp; p.vy = Math.random() * 4;
    p.sprite.position.set(Math.cos(a) * 4, 1 + Math.random() * 2.5, Math.sin(a) * 4);
    p.life = 0;
    p.max = 7 + Math.random() * 8;
    p.grow = 5 + Math.random() * 8;
    p.start = 6 + Math.random() * 7;
    p.peak = 0.32 + Math.random() * 0.3;
    const v = 0.78 + Math.random() * 0.22;
    p.mat.color.setRGB(v, v, v * 1.03);
    p.sprite.scale.setScalar(p.start);
    p.sprite.visible = true;
    p.active = true;
    return;
  }
}

function updateSmoke(dt: number): void {
  for (const p of smokePool) {
    if (!p.active) continue;
    p.life += dt;
    if (p.life >= p.max) { p.active = false; p.sprite.visible = false; continue; }
    const drag = Math.exp(-0.55 * dt);
    p.vx *= drag; p.vz *= drag;
    p.vy += (p.life > 2.2 ? 2.4 : -0.6) * dt;
    p.vy *= Math.exp(-0.35 * dt);
    const pos = p.sprite.position;
    pos.x += p.vx * dt; pos.y += p.vy * dt; pos.z += p.vz * dt;
    if (pos.y < 1) pos.y = 1;
    p.sprite.scale.setScalar(p.start + p.grow * p.life);
    p.mat.opacity = p.peak * Math.min(1, p.life * 2.5) * (1 - p.life / p.max);
  }
}

// ============================ CONTRAIL ============================
const trailGeo = new LineGeometry();
const trailMat = new LineMaterial({
  color: 0xffffff, linewidth: 3.5, transparent: true, opacity: 0.8, depthWrite: false,
});
trailMat.resolution.set(window.innerWidth, window.innerHeight);
const trailLine = new Line2(trailGeo, trailMat);
trailLine.frustumCulled = false;
trailLine.visible = false;
scene.add(trailLine);

// ============================ CAMERA ============================
let camPhase: 'pad' | 'chase' = 'pad';
const camPos = new THREE.Vector3(70, 4, 95);
const camTarget = new THREE.Vector3(0, 35, 0);
const desiredPos = new THREE.Vector3();
const desiredTarget = new THREE.Vector3();

// ============================ UI ============================
const ui = document.createElement('div');
ui.style.cssText = 'position:fixed;top:10px;left:10px;z-index:10;font:12px/1.5 monospace;color:#d8e6f0;background:rgba(6,10,16,0.55);padding:8px 12px;border-radius:6px;user-select:none;';
ui.innerHTML =
  '<div style="font-weight:bold;letter-spacing:1px;">FALCON 9 &mdash; ASCENT</div>' +
  '<div>T+ <span id="hud-t">00:00.0</span></div>' +
  '<div>ALT <span id="hud-alt">0.00</span> km</div>' +
  '<div>VEL <span id="hud-vel">0</span> m/s</div>' +
  '<div>SPEED <span id="hud-spd">x1</span> <span id="hud-pause"></span></div>' +
  '<div style="margin-top:4px;">' +
  '<button data-s="1">x1</button> <button data-s="10">x10</button> <button data-s="30">x30</button>' +
  '</div>' +
  '<div style="opacity:0.6;margin-top:4px;">keys 1/2/3 speed &middot; P pause &middot; R reset</div>';
document.body.appendChild(ui);
const hudT = ui.querySelector('#hud-t') as HTMLSpanElement;
const hudAlt = ui.querySelector('#hud-alt') as HTMLSpanElement;
const hudVel = ui.querySelector('#hud-vel') as HTMLSpanElement;
const hudSpd = ui.querySelector('#hud-spd') as HTMLSpanElement;
const hudPause = ui.querySelector('#hud-pause') as HTMLSpanElement;
ui.querySelectorAll('button').forEach((b) => {
  b.addEventListener('click', () => { userSpeed = parseFloat((b as HTMLElement).dataset.s!); });
});
window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === '1') userSpeed = 1;
  else if (e.key === '2') userSpeed = 10;
  else if (e.key === '3') userSpeed = 30;
  else if (e.key === 'p' || e.key === 'P') rocketApi.paused = !rocketApi.paused;
  else if (e.key === 'r' || e.key === 'R') rocketApi.reset();
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
  trailMat.resolution.set(window.innerWidth, window.innerHeight);
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

// ============================ MAIN LOOP ============================
const clock = new THREE.Clock();
const fogColorDay = new THREE.Color(0.66, 0.75, 0.84);
const fogColorNight = new THREE.Color(0.008, 0.01, 0.02);
let ready = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.1);
  const el = clock.elapsedTime;

  if (!rocketApi.paused) {
    rocketApi.step(Math.min(dt, 1 / 30) * currentSpeed());
  }
  const st = rocketApi.state();

  // rocket transform
  rocket.position.set(px, py, 0);
  rocket.rotation.z = -pPitch;

  // plume
  const atm = Math.exp(-py / 8500);
  const thrusting = pThrust > 0;
  const flick = 0.85 + 0.15 * Math.sin(el * 47) * Math.sin(el * 31.7 + 1.3) + 0.08 * Math.sin(el * 91);
  plume.visible = thrusting;
  const plumeLen = (16 + 95 * (1 - atm)) * (0.9 + 0.15 * flick);
  const plumeW = 1.5 * (1 + 2.4 * (1 - atm));
  plume.scale.set(plumeW, plumeLen, plumeW);
  plumeUniforms.uTime.value = el;
  plumeUniforms.uDiamond.value = atm;
  plumeUniforms.uGlow.value = 2.6 * (0.85 + 0.3 * flick);
  for (const s of glowSprites) {
    s.visible = thrusting;
    const sc = (7 + 4 * atm) * (0.9 + 0.25 * flick);
    s.scale.set(sc, sc, 1);
  }
  plumeLight.intensity = thrusting ? 4200 * flick * Math.exp(-py / 260) : 0;

  // smoke
  if (thrusting && py < 400) {
    const rate = py < 150 ? 130 : 45;
    spawnAcc += rate * dt;
    while (spawnAcc >= 1) { spawnAcc -= 1; spawnSmoke(); }
  } else {
    spawnAcc = 0;
  }
  updateSmoke(dt);

  // contrail (with slow drift)
  const n = rocketTrail.length;
  if (n > 1) {
    const arr = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const age = Math.max(0, pt - (trailTimes[i] !== undefined ? trailTimes[i] : pt));
      arr[i * 3] = rocketTrail[i].x + age * 0.45;
      arr[i * 3 + 1] = rocketTrail[i].y + age * 0.05;
      arr[i * 3 + 2] = rocketTrail[i].z + age * 0.12;
    }
    trailGeo.setPositions(arr);
    trailLine.visible = true;
  } else {
    trailLine.visible = false;
  }

  // camera
  if (camPhase === 'pad') {
    desiredPos.set(70, 4, 95);
    desiredTarget.set(px * 0.25, Math.max(20, py + 15), 0);
    if (py > 85) camPhase = 'chase';
  } else {
    const sp = Math.hypot(pvx, pvy) || 1;
    const dx = pvx / sp, dy = pvy / sp;
    desiredPos.set(
      px - dx * 55 + dy * 38,
      Math.max(py - dy * 55 - dx * 38 + 6, 2),
      30,
    );
    desiredTarget.set(px + dx * 12, py + dy * 12, 0);
  }
  const kp = 1 - Math.exp(-2.2 * dt);
  const kt = 1 - Math.exp(-3.5 * dt);
  camPos.lerp(desiredPos, kp);
  camTarget.lerp(desiredTarget, kt);
  camera.position.copy(camPos);
  if (camera.position.y < 1.2) camera.position.y = 1.2;
  camera.lookAt(camTarget);

  // atmosphere / sky driven by altitude
  const dark = THREE.MathUtils.smoothstep(py, 50000, 100000);
  skyMat.uniforms.uDark.value = dark;
  skyMesh.position.copy(camera.position);
  starMat.opacity = THREE.MathUtils.smoothstep(py, 70000, 100000);
  stars.position.copy(camera.position);
  const fogC = fogColorNight.clone().lerp(fogColorDay, 1 - dark);
  (scene.fog as THREE.FogExp2).color.copy(fogC);
  (scene.fog as THREE.FogExp2).density = 2.2e-4 * (1 - dark) + 1e-6;
  hemi.intensity = 0.7 * (1 - 0.75 * dark);

  // HUD
  const mm = Math.floor(st.t / 60);
  const ss = st.t - mm * 60;
  hudT.textContent = `${String(mm).padStart(2, '0')}:${ss < 10 ? '0' : ''}${ss.toFixed(1)}`;
  hudAlt.textContent = (st.alt / 1000).toFixed(2);
  hudVel.textContent = st.speed.toFixed(0);
  hudSpd.textContent = 'x' + currentSpeed();
  hudPause.textContent = rocketApi.paused ? '[PAUSED]' : '';

  composer.render();

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```