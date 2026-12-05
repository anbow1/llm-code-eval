```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* =========================================================================
   FALCON-9 LIKE LAUNCH  ·  CAPE CANAVERAL  ·  PHYSICS DRIVEN ASCENT
   1 unit = 1 metre
   ========================================================================= */

/* ------------------------------ helpers -------------------------------- */

const clamp = (v: number, a: number, b: number): number => (v < a ? a : v > b ? b : v);
const smoothstep = (a: number, b: number, x: number): number => {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};
const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;
const pad2 = (n: number): string => (n < 10 ? '0' + n : '' + n);

/* ------------------------------ physics -------------------------------- */

const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const THRUST_FULL = 1.3 * M0 * G0;
const BURN_TIME = 200;
const THROTTLE_G = 3.0;
const SUBSTEP = 0.02;

interface TrailPoint { x: number; y: number; z: number; }

const S = { t: 0, x: 0, y: 0, vx: 0, vy: 0 };
const trailPoints: TrailPoint[] = [];
let viewerSpeed: number | null = null;

function massAt(t: number): number {
  if (t <= 0) return M0;
  if (t >= BURN_TIME) return M_DRY;
  return M0 - (M0 - M_DRY) * (t / BURN_TIME);
}
function gravityAt(h: number): number {
  const r = R_EARTH + Math.max(0, h);
  return G0 * (R_EARTH * R_EARTH) / (r * r);
}
function thrustAt(t: number): number {
  if (t >= BURN_TIME) return 0;
  return Math.min(THRUST_FULL, THROTTLE_G * massAt(t) * G0);
}
/** pitch = angle of thrust away from vertical; 0 at liftoff, ~0.5 rad @150 s, never decreasing */
function pitchAt(t: number): number {
  if (t <= 10) return 0;
  const u = Math.min((t - 10) / 140, 1);
  const p = 0.5 * (u * u * (3 - 2 * u));
  if (t > 150) return Math.min(1.45, p + (t - 150) * 0.0035);
  return p;
}
function currentSpeed(): number {
  if (viewerSpeed !== null) return viewerSpeed;
  return S.t < 10 ? 1 : 10;
}
function integrate(h: number): void {
  const m = massAt(S.t);
  const T = thrustAt(S.t);
  const p = pitchAt(S.t);
  const g = gravityAt(S.y);
  const ay = (T * Math.cos(p)) / m - g;
  const ax = (T * Math.sin(p)) / m;
  S.vx += ax * h;
  S.vy += ay * h;
  S.x += S.vx * h;
  S.y += S.vy * h;
  if (S.y <= 0) { S.y = 0; if (S.vy < 0) S.vy = 0; }
  S.t += h;
}
function resetSim(): void {
  S.t = 0; S.x = 0; S.y = 0; S.vx = 0; S.vy = 0;
  trailPoints.length = 0;
  viewerSpeed = null;
}
function stepSim(dt: number): void {
  let rem = dt;
  if (!isFinite(rem) || rem < 0) rem = 0;
  while (rem > 1e-9) {
    const h = Math.min(SUBSTEP, rem);
    integrate(h);
    rem -= h;
  }
  trailPoints.push({ x: S.x, y: S.y, z: 0 });
}
function simState(): { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number } {
  const m = massAt(S.t);
  const T = thrustAt(S.t);
  const p = pitchAt(S.t);
  let ay = (T * Math.cos(p)) / m - gravityAt(S.y);
  if (S.y <= 0 && S.vy <= 0 && ay < 0) ay = 0;
  return {
    t: S.t,
    alt: Math.max(0, S.y),
    vel: Math.hypot(S.vx, S.vy),
    acc: ay,
    pitch: p,
    speed: currentSpeed(),
  };
}
const rocketApi = {
  reset: resetSim,
  step: stepSim,
  state: simState,
  trail: trailPoints,
  paused: false,
};
(window as any).__rocket = rocketApi;

/* --------------------------- noise utilities ---------------------------- */

function hash2f(x: number, y: number): number {
  let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h = h ^ (h >>> 16);
  return (h >>> 0) / 4294967295;
}
function vnoise(x: number, y: number): number {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2f(xi, yi), b = hash2f(xi + 1, yi), c = hash2f(xi, yi + 1), d = hash2f(xi + 1, yi + 1);
  return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}
function fbm2(x: number, y: number, oct: number): number {
  let s = 0, a = 0.5, f = 1;
  for (let i = 0; i < oct; i++) { s += a * vnoise(x * f, y * f); f *= 2.03; a *= 0.5; }
  return s;
}

/* ------------------------------ renderer -------------------------------- */

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.6));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.95;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const maxAniso = renderer.capabilities.getMaxAnisotropy();

const scene = new THREE.Scene();
const HAZE = new THREE.Color(0.55, 0.66, 0.80);
const HIGHFOG = new THREE.Color(0.02, 0.035, 0.07);
const fogCol = HAZE.clone();
scene.fog = new THREE.FogExp2(fogCol.getHex(), 1.5e-5);

const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.5, 4.2e6);
camera.position.set(-165, 7, -62);
camera.lookAt(0, 45, 0);

/* --------------------------------- sun ---------------------------------- */

const sunDir = new THREE.Vector3(0.38, 0.50, -0.78).normalize();
const sun = new THREE.DirectionalLight(0xfff3e2, 3.1);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -170;
sun.shadow.camera.right = 170;
sun.shadow.camera.top = 170;
sun.shadow.camera.bottom = -170;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 2600;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.7;
scene.add(sun);
scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0x9dc0ea, 0x4a4634, 0.75);
scene.add(hemi);

/* ------------------------------- sky dome -------------------------------- */

const skyUniforms = {
  uSunDir: { value: sunDir.clone() },
  uAltN: { value: 0 },
  uStarN: { value: 0 },
};
const skyMat = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  fog: false,
  vertexShader: `
    varying vec3 vDir;
    void main(){
      vDir = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: `
    varying vec3 vDir;
    uniform vec3 uSunDir;
    uniform float uAltN;
    uniform float uStarN;

    float hash31(vec3 p){
      p = fract(p * 0.1031 + vec3(0.11, 0.17, 0.13));
      float d = dot(p, p.yzx + 33.33);
      return fract((p.x + d) * (p.y + d));
    }
    vec3 hash33(vec3 p){
      return vec3(hash31(p), hash31(p + 19.19), hash31(p + 47.47));
    }
    float starField(vec3 dir){
      vec3 p = dir * 130.0;
      vec3 ip = floor(p);
      vec3 fp = fract(p);
      float m = 1e9;
      for (int x = -1; x <= 1; x++) {
        for (int y = -1; y <= 1; y++) {
          for (int z = -1; z <= 1; z++) {
            vec3 g = vec3(float(x), float(y), float(z));
            vec3 o = hash33(ip + g);
            m = min(m, length(g + o - fp));
          }
        }
      }
      float b = smoothstep(0.045, 0.0, m);
      float r = hash31(ip * 1.7 + 3.3);
      return b * (0.12 + 0.88 * r * r * r);
    }
    void main(){
      vec3 d = normalize(vDir);
      float up = clamp(d.y, -1.0, 1.0);
      float h = max(up, 0.0);
      float hz = pow(1.0 - h, 6.0);
      vec3 zenith = vec3(0.055, 0.155, 0.545);
      vec3 horiz  = vec3(0.60, 0.72, 0.88);
      vec3 col = mix(zenith, horiz, hz);
      col = mix(col, vec3(0.26, 0.32, 0.38), smoothstep(0.02, -0.22, up));
      float cd = max(dot(d, uSunDir), 0.0);
      col += vec3(1.0, 0.78, 0.55) * pow(cd, 6.0) * 0.30;
      float a1 = clamp(1.0 - uAltN, 0.0, 1.0);
      float atmo = a1 * a1 * (3.0 - 2.0 * a1);
      col *= atmo;
      float disc = smoothstep(0.999955, 0.99999, cd);
      col += vec3(1.0, 0.95, 0.86) * disc * 16.0 * max(atmo, 0.22);
      if (uStarN > 0.002) {
        float s = starField(d);
        col += vec3(0.92, 0.95, 1.0) * s * uStarN * 1.7;
      }
      gl_FragColor = vec4(col, 1.0);
    }`,
});
const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 20), skyMat);
skyMesh.frustumCulled = false;
skyMesh.renderOrder = -1000;
scene.add(skyMesh);

/* --------------------------- procedural textures ------------------------ */

function makeGroundTexture(): THREE.Texture {
  const N = 512;
  const cv = document.createElement('canvas');
  cv.width = N; cv.height = N;
  const ctx = cv.getContext('2d')!;
  const img = ctx.createImageData(N, N);
  const d = img.data;
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      const i = (y * N + x) * 4;
      const n1 = fbm2(x * 0.018, y * 0.018, 3);
      const n2 = fbm2(x * 0.09 + 21.3, y * 0.09 + 7.7, 2);
      const n3 = fbm2(x * 0.42 + 91.1, y * 0.42 + 13.7, 2);
      let r = 0.085 + 0.16 * n1;
      let g = 0.125 + 0.19 * n1;
      let b = 0.045 + 0.075 * n1;
      const sand = clamp((n2 - 0.52) * 2.6, 0, 1);
      r = lerp(r, 0.46, sand * 0.8); g = lerp(g, 0.42, sand * 0.8); b = lerp(b, 0.30, sand * 0.8);
      const tree = clamp((n3 - 0.55) * 3.2, 0, 1);
      r *= 1 - 0.55 * tree; g *= 1 - 0.45 * tree; b *= 1 - 0.5 * tree;
      d[i] = clamp(r, 0, 1) * 255;
      d[i + 1] = clamp(g, 0, 1) * 255;
      d[i + 2] = clamp(b, 0, 1) * 255;
      d[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(cv);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAniso;
  return tex;
}

function makeConcreteTexture(): THREE.Texture {
  const N = 256;
  const cv = document.createElement('canvas');
  cv.width = N; cv.height = N;
  const ctx = cv.getContext('2d')!;
  const img = ctx.createImageData(N, N);
  const d = img.data;
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      const i = (y * N + x) * 4;
      const n = fbm2(x * 0.07, y * 0.07, 3);
      const s = fbm2(x * 0.6 + 5, y * 0.6 + 9, 2);
      let v = 0.42 + 0.2 * n - 0.12 * (s - 0.5);
      const stain = clamp((fbm2(x * 0.02 + 40, y * 0.02 + 3, 2) - 0.55) * 3.0, 0, 1);
      v *= 1 - 0.35 * stain;
      d[i] = clamp(v * 1.02, 0, 1) * 255;
      d[i + 1] = clamp(v, 0, 1) * 255;
      d[i + 2] = clamp(v * 0.96, 0, 1) * 255;
      d[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  ctx.strokeStyle = 'rgba(30,30,30,0.35)';
  ctx.lineWidth = 1.5;
  for (let i = 0; i <= 4; i++) {
    const p = (i / 4) * N;
    ctx.beginPath(); ctx.moveTo(p, 0); ctx.lineTo(p, N); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, p); ctx.lineTo(N, p); ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAniso;
  return tex;
}

function makePuffTexture(): THREE.Texture {
  const N = 128;
  const cv = document.createElement('canvas');
  cv.width = N; cv.height = N;
  const ctx = cv.getContext('2d')!;
  ctx.clearRect(0, 0, N, N);
  for (let i = 0; i < 24; i++) {
    const a = hash2f(i, 3) * Math.PI * 2;
    const rr = hash2f(i, 11) * 0.28;
    const cx = N / 2 + Math.cos(a) * rr * N;
    const cy = N / 2 + Math.sin(a) * rr * N;
    const rad = N * (0.11 + hash2f(i, 23) * 0.16);
    const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, rad);
    g.addColorStop(0, 'rgba(255,255,255,0.45)');
    g.addColorStop(0.6, 'rgba(255,255,255,0.20)');
    g.addColorStop(1, 'rgba(255,255,255,0.0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.fill();
  }
  const gg = ctx.createRadialGradient(N / 2, N / 2, N * 0.16, N / 2, N / 2, N * 0.5);
  gg.addColorStop(0, 'rgba(0,0,0,0)');
  gg.addColorStop(1, 'rgba(0,0,0,1)');
  ctx.globalCompositeOperation = 'destination-out';
  ctx.fillStyle = gg;
  ctx.fillRect(0, 0, N, N);
  ctx.globalCompositeOperation = 'source-over';
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeGlowTexture(): THREE.Texture {
  const N = 128;
  const cv = document.createElement('canvas');
  cv.width = N; cv.height = N;
  const ctx = cv.getContext('2d')!;
  const g = ctx.createRadialGradient(N / 2, N / 2, 0, N / 2, N / 2, N / 2);
  g.addColorStop(0.0, 'rgba(255,255,255,1)');
  g.addColorStop(0.18, 'rgba(255,244,214,0.85)');
  g.addColorStop(0.45, 'rgba(255,180,90,0.35)');
  g.addColorStop(1.0, 'rgba(255,120,40,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, N, N);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const groundTex = makeGroundTexture();
const concreteTex = makeConcreteTexture();
const puffTex = makePuffTexture();
const glowTex = makeGlowTexture();

/* ------------------------------- terrain -------------------------------- */

function terrainY(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const ang = Math.min(r / R_EARTH, 1.2);
  const drop = R_EARTH * (1 - Math.cos(ang));
  const pit = 9 * (1 - smoothstep(40, 74, r));
  return -drop - pit;
}

function buildGroundGeometry(rings: number, seg: number): THREE.BufferGeometry {
  const RMAX = 3.0e6;
  const r0 = 18;
  const growth = Math.pow(RMAX / r0, 1 / rings);
  const radii: number[] = [];
  for (let i = 0; i <= rings; i++) radii.push(i === rings ? RMAX : r0 * Math.pow(growth, i));

  const pos: number[] = [];
  const uvs: number[] = [];
  const idx: number[] = [];
  pos.push(0, terrainY(0, 0), 0); uvs.push(0, 0);
  for (let i = 1; i <= rings; i++) {
    const arc = radii[i];
    const a = arc / R_EARTH;
    const hor = R_EARTH * Math.sin(a);
    const y = terrainY(hor, 0) - (R_EARTH * (1 - Math.cos(a)) - (radii.length ? 0 : 0));
    for (let j = 0; j < seg; j++) {
      const th = (j / seg) * Math.PI * 2;
      const x = hor * Math.cos(th);
      const z = hor * Math.sin(th);
      pos.push(x, terrainY(x, z), z);
      uvs.push(x / 700, z / 700);
    }
    void y;
  }
  for (let j = 0; j < seg; j++) {
    const a = 1 + j, b = 1 + ((j + 1) % seg);
    idx.push(0, b, a);
  }
  for (let i = 0; i < rings; i++) {
    const base = 1 + i * seg;
    const nxt = 1 + (i + 1) * seg;
    for (let j = 0; j < seg; j++) {
      const j2 = (j + 1) % seg;
      const A = base + j, B = base + j2, C = nxt + j, D = nxt + j2;
      idx.push(A, B, D);
      idx.push(A, D, C);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  g.computeBoundingSphere();
  return g;
}

const groundUniforms = { uTime: { value: 0 } };
const groundMat = new THREE.MeshStandardMaterial({
  map: groundTex, roughness: 1.0, metalness: 0.0, color: 0xffffff,
});
groundMat.onBeforeCompile = (shader: any) => {
  shader.uniforms.uTime = groundUniforms.uTime;
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vWPos;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWPos = (modelMatrix * vec4(transformed,1.0)).xyz;');
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', `#include <common>
      varying vec3 vWPos;
      uniform float uTime;
      float gHash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453123); }
      float gNoise(vec2 p){
        vec2 i = floor(p); vec2 f = fract(p);
        f = f*f*(3.0-2.0*f);
        float a = gHash(i), b = gHash(i+vec2(1.0,0.0)), c = gHash(i+vec2(0.0,1.0)), e = gHash(i+vec2(1.0,1.0));
        return mix(mix(a,b,f.x), mix(c,e,f.x), f.y);
      }
      float gFbm(vec2 p){
        float s = 0.0, a = 0.5;
        for (int i = 0; i < 4; i++) { s += a*gNoise(p); p = p*2.07 + 11.3; a *= 0.5; }
        return s;
      }
      float coastLine(float z){
        return 12500.0 + 3800.0*sin(z*0.00031) + 1500.0*sin(z*0.00093+1.7) + 650.0*gFbm(vec2(z*0.0013, 3.1));
      }`)
    .replace('#include <map_fragment>', `#include <map_fragment>
      float gD = length(vWPos.xz);
      float gCoast = coastLine(vWPos.z);
      float gOcean = smoothstep(gCoast - 30.0, gCoast + 90.0, vWPos.x);
      float gShore = smoothstep(gCoast - 1100.0, gCoast - 40.0, vWPos.x) * (1.0 - gOcean);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.40,0.36,0.26), gShore*0.85);
      float gShallow = smoothstep(gCoast + 2800.0, gCoast + 60.0, vWPos.x) * gOcean;
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.045,0.15,0.17), gShallow*0.85);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.012,0.045,0.075), gOcean);
      if (gD < 3200.0) {
        float cm = smoothstep(3000.0, 1300.0, gD);
        vec3 cc = mix(vec3(0.155,0.150,0.135), vec3(0.25,0.24,0.21), gFbm(vWPos.xz*0.03));
        diffuseColor.rgb = mix(diffuseColor.rgb, cc, cm);
      }
      if (gD < 32000.0) {
        float rf = 1.0 - smoothstep(15000.0, 30000.0, gD);
        float r1 = 1.0 - smoothstep(8.0, 14.0, abs(vWPos.z - (300.0 + 140.0*sin(vWPos.x*0.0007))));
        float r2 = 1.0 - smoothstep(7.0, 12.0, abs(vWPos.x - (-980.0 + 220.0*sin(vWPos.z*0.0005))));
        float road = max(r1, r2) * rf * (1.0 - gOcean);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.05,0.05,0.055), road);
      }`)
    .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      roughnessFactor = mix(roughnessFactor, 0.07, gOcean);`);
};
const ground = new THREE.Mesh(buildGroundGeometry(110, 256), groundMat);
ground.receiveShadow = true;
ground.frustumCulled = false;
scene.add(ground);

/* ------------------------------ geometry kit ---------------------------- */

class GeoBuilder {
  pos: number[] = [];
  nor: number[] = [];
  idx: number[] = [];
  private v = new THREE.Vector3();
  private n = new THREE.Vector3();

  add(g: THREE.BufferGeometry, m: THREE.Matrix4): void {
    const p = g.getAttribute('position');
    const nn = g.getAttribute('normal');
    const index = g.getIndex();
    const nm = new THREE.Matrix3().getNormalMatrix(m);
    const off = this.pos.length / 3;
    for (let i = 0; i < p.count; i++) {
      this.v.fromBufferAttribute(p as THREE.BufferAttribute, i).applyMatrix4(m);
      this.pos.push(this.v.x, this.v.y, this.v.z);
      this.n.fromBufferAttribute(nn as THREE.BufferAttribute, i).applyMatrix3(nm).normalize();
      this.nor.push(this.n.x, this.n.y, this.n.z);
    }
    if (index) for (let i = 0; i < index.count; i++) this.idx.push(off + index.getX(i));
    else for (let i = 0; i < p.count; i++) this.idx.push(off + i);
  }
  box(cx: number, cy: number, cz: number, sx: number, sy: number, sz: number): void {
    const g = new THREE.BoxGeometry(sx, sy, sz);
    g.translate(cx, cy, cz);
    this.add(g, new THREE.Matrix4());
    g.dispose();
  }
  beam(ax: number, ay: number, az: number, bx: number, by: number, bz: number, w: number): void {
    const a = new THREE.Vector3(ax, ay, az);
    const b = new THREE.Vector3(bx, by, bz);
    const dir = new THREE.Vector3().subVectors(b, a);
    const len = dir.length();
    if (len < 1e-6) return;
    const g = new THREE.BoxGeometry(w, len, w);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
    const m = new THREE.Matrix4().compose(
      new THREE.Vector3().addVectors(a, b).multiplyScalar(0.5), q, new THREE.Vector3(1, 1, 1));
    this.add(g, m);
    g.dispose();
  }
  build(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3));
    g.setIndex(this.idx);
    g.computeBoundingSphere();
    return g;
  }
}

const steelMat = new THREE.MeshStandardMaterial({ color: 0x8b9096, roughness: 0.62, metalness: 0.75 });
const darkSteel = new THREE.MeshStandardMaterial({ color: 0x3a3d42, roughness: 0.55, metalness: 0.7 });

/* ------------------------------- launch pad ----------------------------- */

const padGroup = new THREE.Group();
scene.add(padGroup);

{
  const shape = new THREE.Shape();
  shape.moveTo(-50, -50); shape.lineTo(50, -50); shape.lineTo(50, 50); shape.lineTo(-50, 50); shape.lineTo(-50, -50);
  const hole = new THREE.Path();
  hole.moveTo(-9, -9); hole.lineTo(-9, 9); hole.lineTo(9, 9); hole.lineTo(9, -9); hole.lineTo(-9, -9);
  shape.holes.push(hole);
  const g = new THREE.ExtrudeGeometry(shape, { depth: 10.4, bevelEnabled: false });
  g.rotateX(-Math.PI / 2);
  g.translate(0, -10, 0);
  const m = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.95, metalness: 0.0 });
  m.map!.repeat.set(1 / 9, 1 / 9);
  const pad = new THREE.Mesh(g, m);
  pad.position.y = 0.4;
  pad.castShadow = true;
  pad.receiveShadow = true;
  padGroup.add(pad);

  // flame trench interior
  const trench = new THREE.Mesh(
    new THREE.BoxGeometry(18, 9, 18),
    new THREE.MeshStandardMaterial({ color: 0x23252a, roughness: 0.8, metalness: 0.4, side: THREE.BackSide }));
  trench.position.set(0, -4.1, 0);
  trench.receiveShadow = true;
  padGroup.add(trench);

  // flame deflector
  const defl = new THREE.Mesh(new THREE.BoxGeometry(17, 0.8, 13), darkSteel);
  defl.position.set(3.2, -4.6, 0);
  defl.rotation.z = -0.42;
  defl.castShadow = true;
  defl.receiveShadow = true;
  padGroup.add(defl);

  // hold-down skirt
  const skirt = new THREE.Mesh(new THREE.CylinderGeometry(6.5, 7.5, 1.2, 24), darkSteel);
  skirt.position.y = 0.9;
  skirt.castShadow = true;
  padGroup.add(skirt);
}

/* -------------------------------- tower --------------------------------- */

function buildTower(cx: number, cz: number, half: number, height: number, bays: number): THREE.BufferGeometry {
  const b = new GeoBuilder();
  const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  for (const c of corners) b.beam(cx + c[0] * half, 0.4, cz + c[1] * half, cx + c[0] * half, height, cz + c[1] * half, 0.7);
  const dy = height / bays;
  for (let i = 0; i <= bays; i++) {
    const y = 0.4 + i * dy;
    for (let k = 0; k < 4; k++) {
      const a = corners[k], c2 = corners[(k + 1) % 4];
      b.beam(cx + a[0] * half, y, cz + a[1] * half, cx + c2[0] * half, y, cz + c2[1] * half, 0.35);
    }
    if (i < bays) {
      const y2 = y + dy;
      for (let k = 0; k < 4; k++) {
        const a = corners[k], c2 = corners[(k + 1) % 4];
        if ((i + k) % 2 === 0) b.beam(cx + a[0] * half, y, cz + a[1] * half, cx + c2[0] * half, y2, cz + c2[1] * half, 0.26);
        else b.beam(cx + c2[0] * half, y, cz + c2[1] * half, cx + a[0] * half, y2, cz + a[1] * half, 0.26);
      }
    }
  }
  for (let i = 1; i <= 3; i++) {
    const y = 0.4 + height * (i / 4);
    b.box(cx, y, cz, half * 2 + 2.4, 0.4, half * 2 + 2.4);
  }
  return b.build();
}

const tower = new THREE.Mesh(buildTower(-26, 0, 4.2, 92, 12), steelMat);
tower.castShadow = true; tower.receiveShadow = true;
scene.add(tower);

// umbilical / crew arms reaching toward the rocket
{
  const b = new GeoBuilder();
  for (const y of [56, 64, 72]) {
    b.beam(-26, y, -2.4, -3.2, y, -2.4, 0.9);
    b.beam(-26, y, 2.4, -3.2, y, 2.4, 0.9);
    b.box(-4.2, y, 0, 2.4, 0.8, 6.0);
  }
  const arms = new THREE.Mesh(b.build(), steelMat);
  arms.castShadow = true;
  scene.add(arms);
}

/* ---------------------------- lightning masts --------------------------- */

function buildMast(cx: number, cz: number, height: number): THREE.BufferGeometry {
  const b = new GeoBuilder();
  const baseY = terrainY(cx, cz);
  const hb = 4.0, ht = 1.1;
  const bays = 10;
  const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  for (const c of corners) {
    b.beam(cx + c[0] * hb, baseY, cz + c[1] * hb, cx + c[0] * ht, baseY + height, cz + c[1] * ht, 0.45);
  }
  for (let i = 0; i < bays; i++) {
    const t0 = i / bays, t1 = (i + 1) / bays;
    const y0 = baseY + height * t0, y1 = baseY + height * t1;
    const w0 = lerp(hb, ht, t0), w1 = lerp(hb, ht, t1);
    for (let k = 0; k < 4; k++) {
      const a = corners[k], c2 = corners[(k + 1) % 4];
      b.beam(cx + a[0] * w1, y1, cz + a[1] * w1, cx + c2[0] * w1, y1, cz + c2[1] * w1, 0.2);
      if ((i + k) % 2 === 0) b.beam(cx + a[0] * w0, y0, cz + a[1] * w0, cx + c2[0] * w1, y1, cz + c2[1] * w1, 0.16);
      else b.beam(cx + c2[0] * w0, y0, cz + c2[1] * w0, cx + a[0] * w1, y1, cz + a[1] * w1, 0.16);
    }
  }
  b.beam(cx, baseY + height, cz, cx, baseY + height + 6, cz, 0.25);
  return b.build();
}
const mastPos: number[][] = [[-95, 95], [-95, -95], [95, 95], [95, -95]];
for (const mp of mastPos) {
  const m = new THREE.Mesh(buildMast(mp[0], mp[1], 108), steelMat);
  m.castShadow = true; m.receiveShadow = true;
  scene.add(m);
}

/* ------------------------- water tower + buildings ---------------------- */

{
  const wx = -150, wz = 130;
  const gy = terrainY(wx, wz);
  const b = new GeoBuilder();
  for (const c of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
    b.beam(wx + c[0] * 7, gy, wz + c[1] * 7, wx + c[0] * 4.5, gy + 26, wz + c[1] * 4.5, 0.6);
  }
  for (let i = 0; i < 4; i++) {
    const y = gy + 6 + i * 5.5, w = lerp(7, 4.6, (y - gy) / 26);
    const cs = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
    for (let k = 0; k < 4; k++) {
      const a = cs[k], c2 = cs[(k + 1) % 4];
      b.beam(wx + a[0] * w, y, wz + a[1] * w, wx + c2[0] * w, y, wz + c2[1] * w, 0.25);
    }
  }
  const legs = new THREE.Mesh(b.build(), steelMat);
  legs.castShadow = true;
  scene.add(legs);
  const tank = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 11, 20),
    new THREE.MeshStandardMaterial({ color: 0xd9dde0, roughness: 0.5, metalness: 0.3 }));
  tank.position.set(wx, gy + 31, wz);
  tank.castShadow = true; tank.receiveShadow = true;
  scene.add(tank);
}

{
  const bmat = new THREE.MeshStandardMaterial({ color: 0xb9b6ad, roughness: 0.85, metalness: 0.05 });
  const spots: number[][] = [[-210, -60, 46, 12, 20], [-170, 40, 26, 9, 16], [120, -170, 34, 10, 18], [190, 60, 22, 8, 14]];
  for (const s of spots) {
    const gy = terrainY(s[0], s[1]);
    const m = new THREE.Mesh(new THREE.BoxGeometry(s[2], s[3], s[4]), bmat);
    m.position.set(s[0], gy + s[3] / 2, s[1]);
    m.castShadow = true; m.receiveShadow = true;
    scene.add(m);
  }
}

/* --------------------------------- trees -------------------------------- */

{
  const count = 700;
  const geo = new THREE.ConeGeometry(1, 1, 6, 1);
  geo.translate(0, 0.5, 0);
  const mat = new THREE.MeshStandardMaterial({ color: 0x2c3a1e, roughness: 1.0, metalness: 0.0, flatShading: true });
  const inst = new THREE.InstancedMesh(geo, mat, count);
  const mtx = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const pv = new THREE.Vector3();
  const sv = new THREE.Vector3();
  let placed = 0;
  for (let i = 0; i < count * 4 && placed < count; i++) {
    const a = hash2f(i, 71) * Math.PI * 2;
    const r = 130 + Math.pow(hash2f(i, 131), 0.7) * 2600;
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (x > 9000) continue;
    const h = 4 + hash2f(i, 17) * 7;
    const w = 1.6 + hash2f(i, 29) * 2.6;
    pv.set(x, terrainY(x, z), z);
    sv.set(w, h, w);
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), hash2f(i, 41) * 6.28);
    mtx.compose(pv, q, sv);
    inst.setMatrixAt(placed, mtx);
    placed++;
  }
  inst.count = placed;
  inst.instanceMatrix.needsUpdate = true;
  inst.castShadow = true;
  inst.frustumCulled = false;
  scene.add(inst);
}

/* --------------------------------- rocket -------------------------------- */

function makeBodyTexture(): THREE.Texture {
  const W = 512, H = 2048;
  const cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const ctx = cv.getContext('2d')!;
  ctx.fillStyle = '#eef0ee';
  ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = 'rgba(150,155,160,0.30)';
  ctx.lineWidth = 2;
  for (let i = 1; i < 8; i++) { ctx.beginPath(); ctx.moveTo((i * W) / 8, 0); ctx.lineTo((i * W) / 8, H); ctx.stroke(); }
  ctx.fillStyle = 'rgba(120,125,130,0.22)';
  ctx.fillRect(0, H * 0.055, W, 7);
  ctx.fillStyle = 'rgba(60,64,70,0.85)';
  ctx.fillRect(0, H * 0.885, W, H * 0.03);
  ctx.fillRect(0, H * 0.012, W, H * 0.012);

  const drawMark = (cx: number, cy: number): void => {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.fillStyle = '#15181c';
    ctx.font = 'bold 74px Helvetica, Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('F A L C O N  9', 0, 0);
    ctx.font = 'bold 34px Helvetica, Arial, sans-serif';
    ctx.fillStyle = '#3a4048';
    ctx.fillText('CAPE CANAVERAL  ·  SLC-40', 0, 62);
    ctx.restore();
  };
  drawMark(W * 0.25, H * 0.30);
  drawMark(W * 0.75, H * 0.30);

  const fw = 96, fh = 52;
  const flagDraw = (fx: number, fy: number): void => {
    ctx.save();
    ctx.translate(fx, fy);
    ctx.fillStyle = '#b22234';
    ctx.fillRect(0, 0, fw, fh);
    ctx.fillStyle = '#ffffff';
    for (let i = 0; i < 6; i++) ctx.fillRect(0, fh * ((i * 2 + 1) / 13), fw, fh / 13);
    ctx.fillStyle = '#3c3b6e';
    ctx.fillRect(0, 0, fw * 0.42, fh * (7 / 13));
    ctx.fillStyle = '#ffffff';
    for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) {
      ctx.beginPath();
      ctx.arc(fw * 0.045 + c * fw * 0.085, fh * 0.055 + r * fh * 0.115, 2.6, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.strokeStyle = 'rgba(0,0,0,0.35)';
    ctx.lineWidth = 1.5;
    ctx.strokeRect(0, 0, fw, fh);
    ctx.restore();
  };
  flagDraw(W * 0.25 - fw / 2, H * 0.115);
  flagDraw(W * 0.75 - fw / 2, H * 0.115);

  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAniso;
  return tex;
}

const rocket = new THREE.Group();
scene.add(rocket);
const PLUME_ROOT_Y = 1.8;

{
  const bodyTex = makeBodyTexture();
  const whiteMat = new THREE.MeshStandardMaterial({ map: bodyTex, color: 0xffffff, roughness: 0.38, metalness: 0.12 });
  const plainWhite = new THREE.MeshStandardMaterial({ color: 0xf2f3f1, roughness: 0.38, metalness: 0.12 });
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x23262b, roughness: 0.5, metalness: 0.35 });
  const metalMat = new THREE.MeshStandardMaterial({ color: 0x6f747a, roughness: 0.35, metalness: 0.9 });

  const bellPts: THREE.Vector2[] = [];
  for (let i = 0; i <= 12; i++) {
    const t = i / 12;
    const r = 0.16 + 0.34 * Math.pow(t, 0.62);
    bellPts.push(new THREE.Vector2(r, -1.8 * t));
  }
  const bellGeo = new THREE.LatheGeometry(bellPts, 18);
  const bellMat = new THREE.MeshStandardMaterial({
    color: 0x2b2b2e, roughness: 0.4, metalness: 0.95, side: THREE.DoubleSide,
  });
  const nozzlePos: number[][] = [[0, 0]];
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    nozzlePos.push([Math.cos(a) * 0.95, Math.sin(a) * 0.95]);
  }
  for (const np of nozzlePos) {
    const bell = new THREE.Mesh(bellGeo, bellMat);
    bell.position.set(np[0], PLUME_ROOT_Y, np[1]);
    bell.castShadow = true;
    rocket.add(bell);
  }

  const engSec = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.62, 3.2, 40, 1, false), darkMat);
  engSec.position.y = PLUME_ROOT_Y + 1.6;
  engSec.castShadow = true; engSec.receiveShadow = true;
  rocket.add(engSec);

  const s1 = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 38.0, 48, 1, false), whiteMat);
  s1.position.y = 5.0 + 19.0;
  s1.castShadow = true; s1.receiveShadow = true;
  rocket.add(s1);

  const inter = new THREE.Mesh(new THREE.CylinderGeometry(1.86, 1.86, 4.5, 48, 1, false), darkMat);
  inter.position.y = 43.0 + 2.25;
  inter.castShadow = true;
  rocket.add(inter);

  const s2 = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 11.0, 48, 1, false), plainWhite);
  s2.position.y = 47.5 + 5.5;
  s2.castShadow = true; s2.receiveShadow = true;
  rocket.add(s2);

  const fairPts: THREE.Vector2[] = [];
  const fTop = 70.0, fBase = 58.5;
  for (let i = 0; i <= 22; i++) {
    const t = i / 22;
    const y = lerp(fBase, fTop, t);
    const r = 1.85 * Math.pow(Math.max(0, 1 - Math.pow(t, 2.35)), 0.52);
    fairPts.push(new THREE.Vector2(Math.max(r, 0.001), y));
  }
  const fairing = new THREE.Mesh(new THREE.LatheGeometry(fairPts, 48), plainWhite);
  fairing.castShadow = true; fairing.receiveShadow = true;
  rocket.add(fairing);

  // grid fins
  const finMat = new THREE.MeshStandardMaterial({ color: 0x5b6066, roughness: 0.5, metalness: 0.85 });
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
    const fin = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.7, 2.4), finMat);
    fin.position.set(Math.cos(a) * 2.5, 41.0, Math.sin(a) * 2.5);
    fin.rotation.y = -a;
    fin.castShadow = true;
    rocket.add(fin);
  }
  // stowed landing legs
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2;
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.55, 15, 0.9), darkMat);
    leg.position.set(Math.cos(a) * 2.0, 12.5, Math.sin(a) * 2.0);
    leg.rotation.y = -a;
    leg.castShadow = true;
    rocket.add(leg);
  }
}

/* --------------------------------- plume --------------------------------- */

const plumeUniformsA = { uTime: { value: 0 }, uInt: { value: 0 }, uDia: { value: 1 } };
const plumeUniformsB = { uTime: { value: 0 }, uInt: { value: 0 }, uDia: { value: 0 } };

function plumeMaterial(u: { uTime: { value: number }; uInt: { value: number }; uDia: { value: number } }): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: u,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    fog: false,
    vertexShader: `
      varying float vT;
      varying vec3 vN;
      varying vec3 vV;
      void main(){
        vT = -position.y;
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vN = normalize(normalMatrix * normal);
        vV = normalize(-mv.xyz);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `
      uniform float uTime;
      uniform float uInt;
      uniform float uDia;
      varying float vT;
      varying vec3 vN;
      varying vec3 vV;
      void main(){
        float f = abs(dot(normalize(vN), normalize(vV)));
        f = pow(clamp(f, 0.0, 1.0), 0.7);
        float along = clamp(vT, 0.0, 1.0);
        vec3 hot = vec3(1.0, 0.97, 0.90);
        vec3 mid = vec3(1.0, 0.60, 0.20);
        vec3 col = mix(hot, mid, smoothstep(0.0, 0.5, along));
        col = mix(col, vec3(0.85, 0.24, 0.07), smoothstep(0.45, 1.0, along));
        float band = 0.5 + 0.5*sin(vT*46.0 - uTime*6.0);
        float dm = uDia * smoothstep(0.62, 0.03, vT) * pow(band, 3.0);
        col += vec3(1.0, 0.92, 0.78) * dm * 2.0;
        float flick = 0.93 + 0.07*sin(uTime*61.0)*sin(uTime*23.7);
        float a = f * (1.0 - smoothstep(0.72, 1.0, along)) * flick;
        gl_FragColor = vec4(col * uInt * (1.0 + dm*0.8), a);
      }`,
  });
}

function plumeGeometry(profile: number[][]): THREE.BufferGeometry {
  const pts = profile.map((p) => new THREE.Vector2(p[0], p[1]));
  const g = new THREE.LatheGeometry(pts, 22);
  g.computeVertexNormals();
  return g;
}

const plumeGroup = new THREE.Group();
plumeGroup.position.y = PLUME_ROOT_Y;
rocket.add(plumeGroup);

const coreProfile = [[0.55, 0.02], [0.78, -0.07], [0.95, -0.20], [1.0, -0.38], [0.92, -0.58], [0.72, -0.78], [0.45, -0.92], [0.16, -1.0]];
const outerProfile = [[0.85, 0.0], [1.15, -0.16], [1.38, -0.40], [1.30, -0.66], [1.00, -0.86], [0.55, -1.0]];
const plumeCore = new THREE.Mesh(plumeGeometry(coreProfile), plumeMaterial(plumeUniformsA));
const plumeOuter = new THREE.Mesh(plumeGeometry(outerProfile), plumeMaterial(plumeUniformsB));
plumeCore.frustumCulled = false;
plumeOuter.frustumCulled = false;
plumeGroup.add(plumeOuter);
plumeGroup.add(plumeCore);

const nozzleGlow = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTex, color: 0xfff2d8, blending: THREE.AdditiveBlending,
  depthWrite: false, transparent: true, fog: false,
}));
nozzleGlow.position.y = PLUME_ROOT_Y - 1.0;
nozzleGlow.scale.set(16, 16, 1);
rocket.add(nozzleGlow);

const plumeLight = new THREE.PointLight(0xffb268, 0, 1200, 2);
scene.add(plumeLight);

/* ---------------------------- particle systems -------------------------- */

const puffFogUniforms = {
  uFogColor: { value: new THREE.Color(0.55, 0.66, 0.8) },
  uFogDensity: { value: 1.5e-5 },
};

function makePuffMaterial(): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: {
      uMap: { value: puffTex },
      uFogColor: puffFogUniforms.uFogColor,
      uFogDensity: puffFogUniforms.uFogDensity,
    },
    transparent: true,
    depthWrite: false,
    fog: false,
    vertexShader: `
      attribute vec3 iPos;
      attribute vec4 iCol;
      attribute float iSize;
      attribute float iRot;
      varying vec2 vUv;
      varying vec4 vCol;
      varying float vDepth;
      void main(){
        vUv = uv;
        vCol = iCol;
        vec4 mv = modelViewMatrix * vec4(iPos, 1.0);
        vDepth = -mv.z;
        float c = cos(iRot), s = sin(iRot);
        vec2 off = position.xy * iSize;
        mv.xy += vec2(off.x*c - off.y*s, off.x*s + off.y*c);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `
      uniform sampler2D uMap;
      uniform vec3 uFogColor;
      uniform float uFogDensity;
      varying vec2 vUv;
      varying vec4 vCol;
      varying float vDepth;
      void main(){
        float a = texture2D(uMap, vUv).a * vCol.a;
        if (a < 0.004) discard;
        float fd = uFogDensity * vDepth;
        float f = 1.0 - exp(-fd*fd);
        vec3 col = mix(vCol.rgb, uFogColor, clamp(f, 0.0, 1.0));
        gl_FragColor = vec4(col, a);
      }`,
  });
}

interface Puff {
  x: number; y: number; z: number;
  vx: number; vy: number; vz: number;
  size: number; grow: number;
  age: number; life: number;
  rot: number; spin: number;
  shade: number; warm: number;
  alive: boolean;
}

class PuffSystem {
  mesh: THREE.Mesh;
  geo: THREE.InstancedBufferGeometry;
  private aPos: THREE.InstancedBufferAttribute;
  private aCol: THREE.InstancedBufferAttribute;
  private aSize: THREE.InstancedBufferAttribute;
  private aRot: THREE.InstancedBufferAttribute;
  private ps: Puff[] = [];
  private cursor = 0;
  private posArr: Float32Array;
  private colArr: Float32Array;
  private sizeArr: Float32Array;
  private rotArr: Float32Array;

  constructor(count: number) {
    const base = new THREE.PlaneGeometry(1, 1);
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', base.getAttribute('position'));
    g.setAttribute('uv', base.getAttribute('uv'));
    g.setIndex(base.getIndex());
    this.posArr = new Float32Array(count * 3);
    this.colArr = new Float32Array(count * 4);
    this.sizeArr = new Float32Array(count);
    this.rotArr = new Float32Array(count);
    this.aPos = new THREE.InstancedBufferAttribute(this.posArr, 3);
    this.aCol = new THREE.InstancedBufferAttribute(this.colArr, 4);
    this.aSize = new THREE.InstancedBufferAttribute(this.sizeArr, 1);
    this.aRot = new THREE.InstancedBufferAttribute(this.rotArr, 1);
    this.aPos.setUsage(THREE.DynamicDrawUsage);
    this.aCol.setUsage(THREE.DynamicDrawUsage);
    this.aSize.setUsage(THREE.DynamicDrawUsage);
    this.aRot.setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('iPos', this.aPos);
    g.setAttribute('iCol', this.aCol);
    g.setAttribute('iSize', this.aSize);
    g.setAttribute('iRot', this.aRot);
    g.instanceCount = count;
    this.geo = g;
    this.mesh = new THREE.Mesh(g, makePuffMaterial());
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 5;
    for (let i = 0; i < count; i++) {
      this.ps.push({
        x: 0, y: -9999, z: 0, vx: 0, vy: 0, vz: 0, size: 1, grow: 0,
        age: 0, life: 1, rot: 0, spin: 0, shade: 1, warm: 0, alive: false,
      });
      this.colArr[i * 4 + 3] = 0;
    }
    scene.add(this.mesh);
  }

  spawn(p: Partial<Puff>): void {
    const q = this.ps[this.cursor];
    this.cursor = (this.cursor + 1) % this.ps.length;
    q.x = p.x || 0; q.y = p.y || 0; q.z = p.z || 0;
    q.vx = p.vx || 0; q.vy = p.vy || 0; q.vz = p.vz || 0;
    q.size = p.size || 10; q.grow = p.grow || 0;
    q.age = 0; q.life = p.life || 10;
    q.rot = p.rot || 0; q.spin = p.spin || 0;
    q.shade = p.shade === undefined ? 1 : p.shade;
    q.warm = p.warm || 0;
    q.alive = true;
  }

  update(dt: number, mode: 'smoke' | 'trail'): void {
    const n = this.ps.length;
    for (let i = 0; i < n; i++) {
      const p = this.ps[i];
      if (!p.alive) { this.colArr[i * 4 + 3] = 0; continue; }
      p.age += dt;
      if (p.age >= p.life) { p.alive = false; this.colArr[i * 4 + 3] = 0; continue; }
      const lt = p.age / p.life;
      if (mode === 'smoke') {
        const buoy = p.age > 1.6 ? 5.2 : 0.9;
        p.vy += buoy * dt;
        const drag = 1 - 0.5 * dt;
        p.vx *= drag; p.vz *= drag;
        p.vy *= 1 - 0.12 * dt;
      } else {
        p.vx += 1.6 * dt; p.vz += 0.9 * dt; p.vy += 0.15 * dt;
      }
      p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt;
      p.size += p.grow * dt;
      p.rot += p.spin * dt;
      const floorY = (mode === 'smoke' ? 1.2 : -1e9) + p.size * 0.05;
      if (p.y < floorY) { p.y = floorY; p.vy = Math.abs(p.vy) * 0.12 + 1.2; }
      let alpha: number;
      if (mode === 'smoke') alpha = Math.min(1, p.age * 2.6) * Math.pow(1 - lt, 1.5) * 0.95;
      else alpha = Math.min(1, p.age * 1.4) * Math.pow(1 - lt, 1.1) * 0.6;
      const warm = p.warm * Math.max(0, 1 - lt * 2.4);
      const base = p.shade;
      const r = lerp(0.20, 0.95, base) * (1 - warm) + 1.7 * warm;
      const gg = lerp(0.23, 0.96, base) * (1 - warm) + 0.95 * warm;
      const bb = lerp(0.30, 1.00, base) * (1 - warm) + 0.42 * warm;
      this.posArr[i * 3] = p.x; this.posArr[i * 3 + 1] = p.y; this.posArr[i * 3 + 2] = p.z;
      this.colArr[i * 4] = r; this.colArr[i * 4 + 1] = gg; this.colArr[i * 4 + 2] = bb; this.colArr[i * 4 + 3] = alpha;
      this.sizeArr[i] = p.size;
      this.rotArr[i] = p.rot;
    }
    this.aPos.needsUpdate = true;
    this.aCol.needsUpdate = true;
    this.aSize.needsUpdate = true;
    this.aRot.needsUpdate = true;
  }
}

const smoke = new PuffSystem(380);
const contrail = new PuffSystem(900);

/* --------------------------------- trail -------------------------------- */

const MAXTRAIL = 900;
const trailGeo = new THREE.BufferGeometry();
const trailPos = new Float32Array(MAXTRAIL * 2 * 3);
const trailAlpha = new Float32Array(MAXTRAIL * 2);
const trailIdx: number[] = [];
for (let i = 0; i < MAXTRAIL - 1; i++) {
  const a = i * 2;
  trailIdx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
}
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPos, 3));
trailGeo.setAttribute('aAlpha', new THREE.BufferAttribute(trailAlpha, 1));
trailGeo.setIndex(trailIdx);
trailGeo.setDrawRange(0, 0);
const trailMat = new THREE.ShaderMaterial({
  uniforms: { uColor: { value: new THREE.Color(0.95, 0.96, 1.0) } },
  transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false,
  vertexShader: `
    attribute float aAlpha;
    varying float vA;
    void main(){
      vA = aAlpha;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: `
    uniform vec3 uColor;
    varying float vA;
    void main(){ gl_FragColor = vec4(uColor, vA); }`,
});
const trailMesh = new THREE.Mesh(trailGeo, trailMat);
trailMesh.frustumCulled = false;
trailMesh.renderOrder = 4;
scene.add(trailMesh);

const _tv = new THREE.Vector3();
function updateTrail(): void {
  const n = trailPoints.length;
  if (n < 2) { trailGeo.setDrawRange(0, 0); return; }
  const start = Math.max(0, n - MAXTRAIL);
  const count = n - start;
  const altFade = smoothstep(1800, 7000, S.y);
  const baseA = 0.12 + 0.72 * altFade;
  for (let k = 0; k < count; k++) {
    const i = start + k;
    const p = trailPoints[i];
    const pPrev = trailPoints[Math.max(start, i - 1)];
    const pNext = trailPoints[Math.min(n - 1, i + 1)];
    _tv.set(pNext.x - pPrev.x, pNext.y - pPrev.y, pNext.z - pPrev.z);
    if (_tv.lengthSq() < 1e-9) _tv.set(0, 1, 0);
    _tv.normalize();
    const vx = p.x - camera.position.x, vy = p.y - camera.position.y, vz = p.z - camera.position.z;
    let sx = _tv.y * vz - _tv.z * vy;
    let sy = _tv.z * vx - _tv.x * vz;
    let sz = _tv.x * vy - _tv.y * vx;
    const sl = Math.hypot(sx, sy, sz);
    if (sl < 1e-9) { sx = 1; sy = 0; sz = 0; } else { sx /= sl; sy /= sl; sz /= sl; }
    const ageIdx = count - 1 - k;
    const w = 2.0 + Math.min(16, ageIdx * 0.06);
    const a = baseA * clamp(1 - ageIdx / (MAXTRAIL * 1.1), 0.05, 1);
    const o = k * 6;
    trailPos[o] = p.x - sx * w; trailPos[o + 1] = p.y - sy * w; trailPos[o + 2] = p.z - sz * w;
    trailPos[o + 3] = p.x + sx * w; trailPos[o + 4] = p.y + sy * w; trailPos[o + 5] = p.z + sz * w;
    trailAlpha[k * 2] = a; trailAlpha[k * 2 + 1] = a;
  }
  (trailGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
  (trailGeo.getAttribute('aAlpha') as THREE.BufferAttribute).needsUpdate = true;
  trailGeo.setDrawRange(0, (count - 1) * 6);
}

/* ------------------------------- composer -------------------------------- */

const composer = new EffectComposer(renderer);
composer.setPixelRatio(renderer.getPixelRatio());
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight), 0.62, 0.62, 1.05);
composer.addPass(bloom);
composer.addPass(new OutputPass());

function onResize(): void {
  const w = window.innerWidth, h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
}
window.addEventListener('resize', onResize);

/* ---------------------------------- HUD ---------------------------------- */

const hud = document.createElement('div');
hud.style.cssText = 'position:fixed;left:14px;top:14px;padding:10px 13px;font:12px/1.5 ui-monospace,Menlo,Consolas,monospace;' +
  'color:#d7e6f2;background:rgba(6,12,20,0.55);border:1px solid rgba(140,180,220,0.25);border-radius:8px;' +
  'user-select:none;pointer-events:none;letter-spacing:0.4px;backdrop-filter:blur(3px);';
const hudData = document.createElement('div');
const hudBtns = document.createElement('div');
hudBtns.style.cssText = 'margin-top:8px;display:flex;gap:6px;pointer-events:auto;';
hud.appendChild(hudData);
hud.appendChild(hudBtns);
document.body.appendChild(hud);

function mkBtn(label: string): HTMLButtonElement {
  const b = document.createElement('button');
  b.textContent = label;
  b.style.cssText = 'font:11px ui-monospace,monospace;color:#d7e6f2;background:rgba(40,70,100,0.6);' +
    'border:1px solid rgba(150,190,230,0.35);border-radius:5px;padding:3px 8px;cursor:pointer;';
  return b;
}
const b1 = mkBtn('×1'), b10 = mkBtn('×10'), b30 = mkBtn('×30');
const bPause = mkBtn('❚❚'), bReset = mkBtn('⟲');
hudBtns.appendChild(b1); hudBtns.appendChild(b10); hudBtns.appendChild(b30);
hudBtns.appendChild(bPause); hudBtns.appendChild(bReset);

function setSpeedChoice(v: number): void { viewerSpeed = v; }
b1.addEventListener('click', () => setSpeedChoice(1));
b10.addEventListener('click', () => setSpeedChoice(10));
b30.addEventListener('click', () => setSpeedChoice(30));
bPause.addEventListener('click', () => { rocketApi.paused = !rocketApi.paused; });
bReset.addEventListener('click', () => {
  resetSim();
  smokeReset();
  contrailReset();
});
function smokeReset(): void {
  for (const p of (smoke as any).ps as Puff[]) { p.alive = false; }
  for (const p of (contrail as any).ps as Puff[]) { p.alive = false; }
  smokeAcc = 0; trailAcc = 0;
}
window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === '1') setSpeedChoice(1);
  else if (e.key === '2') setSpeedChoice(10);
  else if (e.key === '3') setSpeedChoice(30);
  else if (e.key === ' ' || e.key === 'p' || e.key === 'P') { rocketApi.paused = !rocketApi.paused; e.preventDefault(); }
  else if (e.key === 'r' || e.key === 'R') { resetSim(); smokeReset(); }
});

let hudTimer = 0;
function updateHUD(): void {
  const st = simState();
  const t = st.t;
  const hh = Math.floor(t / 3600), mm = Math.floor((t % 3600) / 60), ss = Math.floor(t % 60);
  hudData.innerHTML =
    '<div style="color:#8fd0ff;font-weight:bold">FALCON 9 &nbsp;·&nbsp; CAPE CANAVERAL SLC-40</div>' +
    '<div>T+ ' + pad2(hh) + ':' + pad2(mm) + ':' + pad2(ss) + '</div>' +
    '<div>ALT &nbsp;' + (st.alt / 1000).toFixed(3) + ' km</div>' +
    '<div>VEL &nbsp;' + Math.round(st.vel) + ' m/s &nbsp;(' + Math.round(st.vel * 3.6) + ' km/h)</div>' +
    '<div>PITCH ' + st.pitch.toFixed(3) + ' rad &nbsp; ACC ' + st.acc.toFixed(2) + ' m/s²</div>' +
    '<div style="color:#ffd28a">SPEED ×' + st.speed + (rocketApi.paused ? ' &nbsp;[PAUSED]' : '') + '</div>' +
    '<div style="opacity:0.55">keys 1/2/3 speed · space pause · R reset</div>';
}

/* -------------------------------- camera --------------------------------- */

const PAD_CAM = new THREE.Vector3(-165, 7, -62);
const camPos = PAD_CAM.clone();
const camTarget = new THREE.Vector3(0, 45, 0);
const desiredPos = new THREE.Vector3();
const desiredTarget = new THREE.Vector3();
const _fwd = new THREE.Vector3();
const _side = new THREE.Vector3();
const _tmp = new THREE.Vector3();
const UP = new THREE.Vector3(0, 1, 0);
let chaseBlend = 0;

function updateCamera(dt: number): void {
  const rx = S.x, ry = S.y + 2.2;
  const speed = Math.hypot(S.vx, S.vy);
  if (speed > 3) _fwd.set(S.vx / speed, S.vy / speed, 0);
  else _fwd.set(Math.sin(pitchAt(S.t)), Math.cos(pitchAt(S.t)), 0);
  _side.crossVectors(_fwd, UP).normalize();

  const padTargetY = 30 + Math.min(S.y, 500);
  desiredPos.copy(PAD_CAM);
  desiredTarget.set(rx * 0.15, padTargetY, 0);

  _tmp.set(
    rx - _fwd.x * 58 + _side.x * 38,
    ry - _fwd.y * 58 + 10,
    -_fwd.x * 0 - _fwd.y * 0 + _side.z * 38 + 6
  );
  const chaseTarget = desiredTarget.set(rx + _fwd.x * 16, ry + _fwd.y * 16, 0);

  if (S.y > 92) chaseBlend = Math.min(1, chaseBlend + dt / 2.6);
  else if (S.y < 40) chaseBlend = 0;
  const bl = smoothstep(0, 1, chaseBlend);

  desiredPos.lerp(_tmp, bl);
  desiredTarget.lerp(chaseTarget, bl);

  const kp = 1 - Math.exp(-2.6 * dt);
  const kt = 1 - Math.exp(-6.0 * dt);
  camPos.lerp(desiredPos, kp);
  camTarget.lerp(desiredTarget, kt);

  // keep the viewer within ~100 m of the rocket once travelling with it
  if (bl > 0.01) {
    const d = Math.hypot(camPos.x - rx, camPos.y - (S.y + 2.2), camPos.z);
    if (d > 96) {
      const f = 96 / d;
      camPos.set(rx + (camPos.x - rx) * f, S.y + 2.2 + (camPos.y - S.y - 2.2) * f, camPos.z * f);
    }
  }
  const minY = terrainY(camPos.x, camPos.z) + 2.2;
  if (camPos.y < minY) camPos.y = minY;

  camera.position.copy(camPos);
  camera.lookAt(camTarget);
}

/* ------------------------------ visual update ---------------------------- */

let smokeAcc = 0;
let trailAcc = 0;
let elapsed = 0;

function updateVisuals(dt: number, simDt: number): void {
  elapsed += dt;
  const pitch = pitchAt(S.t);
  rocket.position.set(S.x, S.y + 0.4, 0);
  rocket.rotation.z = -pitch;

  const burning = S.t < BURN_TIME && S.t >= 0;
  const dens = Math.exp(-Math.max(0, S.y) / 8500);
  const ignite = smoothstep(0, 0.35, S.t);
  const pl = burning ? ignite : 0;

  const len = (28 + 140 * (1 - dens)) * pl;
  const wid = 1.7 + 5.2 * (1 - dens);
  plumeCore.scale.set(wid, Math.max(len, 0.001), wid);
  plumeOuter.scale.set(wid * 2.3, Math.max(len * 1.28, 0.001), wid * 2.3);
  plumeCore.visible = pl > 0.01;
  plumeOuter.visible = pl > 0.01;
  plumeUniformsA.uTime.value = elapsed;
  plumeUniformsB.uTime.value = elapsed;
  plumeUniformsA.uInt.value = 7.5 * pl;
  plumeUniformsA.uDia.value = dens * 0.9;
  plumeUniformsB.uInt.value = 1.5 * pl;

  const gs = (10 + 12 * dens) * pl;
  nozzleGlow.scale.set(gs, gs, 1);
  nozzleGlow.visible = pl > 0.01;

  const flick = 0.75 + 0.25 * Math.sin(elapsed * 47.3) * Math.sin(elapsed * 19.1 + 1.3);
  const fade = Math.exp(-Math.max(0, S.y) / 220);
  plumeLight.position.set(S.x, S.y + 3, 0);
  plumeLight.intensity = 9000 * pl * flick * Math.max(fade, 0.0001);

  // ------- smoke from the trench -------
  if (burning && S.y < 280) {
    const rate = 62 * Math.max(0, 1 - S.y / 280) * ignite;
    smokeAcc += rate * simDt;
    let guard = 0;
    while (smokeAcc >= 1 && guard < 40) {
      smokeAcc -= 1; guard++;
      const a = Math.random() * Math.PI * 2;
      const spd = 26 + Math.random() * 44;
      const r0 = 3 + Math.random() * 6;
      const px = Math.cos(a) * r0, pz = Math.sin(a) * r0;
      const dist = Math.hypot(px, pz);
      smoke.spawn({
        x: px, y: -3.5 + Math.random() * 4, z: pz,
        vx: Math.cos(a) * spd, vz: Math.sin(a) * spd, vy: 2 + Math.random() * 9,
        size: 14 + Math.random() * 20, grow: 8 + Math.random() * 13,
        life: 12 + Math.random() * 14,
        rot: Math.random() * 6.28, spin: (Math.random() - 0.5) * 0.5,
        shade: 0.35 + Math.random() * 0.55,
        warm: clamp(1.5 - dist / 40, 0, 1),
      });
    }
  } else {
    smokeAcc = 0;
  }
  smoke.update(simDt, 'smoke');

  // ------- high altitude contrail -------
  if (burning && S.y > 5200) {
    trailAcc += 26 * simDt;
    let guard = 0;
    while (trailAcc >= 1 && guard < 30) {
      trailAcc -= 1; guard++;
      const back = 8 + Math.random() * 60;
      const sp = Math.max(Math.hypot(S.vx, S.vy), 1);
      contrail.spawn({
        x: S.x - (S.vx / sp) * back + (Math.random() - 0.5) * 6,
        y: S.y + 2 - (S.vy / sp) * back + (Math.random() - 0.5) * 6,
        z: (Math.random() - 0.5) * 6,
        vx: -(S.vx / sp) * 4 + (Math.random() - 0.5) * 2,
        vy: -(S.vy / sp) * 4 + (Math.random() - 0.5) * 2,
        vz: (Math.random() - 0.5) * 3,
        size: 7 + Math.random() * 9, grow: 1.6 + Math.random() * 3.4,
        life: 55 + Math.random() * 90,
        rot: Math.random() * 6.28, spin: (Math.random() - 0.5) * 0.12,
        shade: 0.75 + Math.random() * 0.25, warm: 0,
      });
    }
  } else {
    trailAcc = 0;
  }
  contrail.update(simDt, 'trail');

  updateTrail();

  // ------- sky / fog / lights -------
  const altN = clamp(S.y / 100000, 0, 1);
  skyUniforms.uAltN.value = altN;
  skyUniforms.uStarN.value = smoothstep(70000, 96000, S.y);
  skyMesh.position.copy(camera.position);

  const fog = scene.fog as THREE.FogExp2;
  const hi = smoothstep(0.25, 1.0, altN);
  fog.color.copy(HAZE).lerp(HIGHFOG, hi);
  fog.density = 1.5e-5 * (1 - 0.9 * hi);
  puffFogUniforms.uFogColor.value.copy(fog.color);
  puffFogUniforms.uFogDensity.value = fog.density;

  hemi.intensity = 0.75 * (1 - 0.7 * altN);
  hemi.color.setHex(0x9dc0ea).lerp(new THREE.Color(0x223355), altN);

  sun.position.set(S.x + sunDir.x * 900, S.y + 0.4 + sunDir.y * 900, sunDir.z * 900);
  sun.target.position.set(S.x, S.y + 0.4, 0);
  sun.target.updateMatrixWorld();

  groundUniforms.uTime.value = elapsed;
}

/* ------------------------------- main loop ------------------------------- */

let prevMs = 0;
let firstFrame = true;

renderer.setAnimationLoop((timeMs: number) => {
  const now = timeMs * 0.001;
  let delta = prevMs === 0 ? 1 / 60 : now - prevMs;
  prevMs = now;
  delta = clamp(delta, 0, 0.1);

  let simDt = 0;
  if (!rocketApi.paused) {
    simDt = Math.min(delta, 1 / 30) * currentSpeed();
    rocketApi.step(simDt);
  }

  updateVisuals(delta, simDt);
  updateCamera(delta);
  composer.render();

  hudTimer += delta;
  if (hudTimer > 0.08) { hudTimer = 0; updateHUD(); }

  if (firstFrame) {
    firstFrame = false;
    (window as any).__scene = scene;
    (window as any).__camera = camera;
    (window as any).__renderer = renderer;
    (window as any).__ready = true;
  }
});

updateHUD();
```