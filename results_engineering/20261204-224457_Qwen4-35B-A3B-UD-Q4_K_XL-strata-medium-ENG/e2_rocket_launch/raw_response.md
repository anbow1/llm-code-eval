```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* =========================================================================
   Falcon-9-like launch scene.  1 unit = 1 metre.
   The ascent is a real (if simple) physics integration, not an animation.
   ========================================================================= */

/* ------------------------------ constants ------------------------------ */
const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;              // liftoff mass  [kg]
const M_DRY = 220000;           // dry mass      [kg]
const T_SL = 1.3 * M0 * G0;     // sea level thrust [N]  (T/W = 1.3)
const BURN_TIME = 200;          // s
const PAD_TOP = 2;              // world y of the pad deck
const ROCKET_H = 70;            // m
const ROCKET_R = 1.85;          // m (3.7 m diameter)

const clamp = (v: number, a: number, b: number): number => (v < a ? a : v > b ? b : v);
const smoothstep = (e0: number, e1: number, x: number): number => {
  const t = clamp((x - e0) / (e1 - e0), 0, 1);
  return t * t * (3 - 2 * t);
};

/* ------------------------------- physics ------------------------------- */
type TrailPoint = { x: number; y: number; z: number };

function pitchAt(t: number): number {
  if (t <= 10) return 0;                     // vertical rise
  const u = (t - 10) / 140;                  // 0 -> 1 at t = 150 s
  if (u <= 1) return 0.5 * Math.pow(u, 1.6); // gravity turn, ~0.5 rad at 150 s
  return Math.min(0.5 + (t - 150) * 0.004, 1.45); // keeps turning, never decreases
}
function massAt(t: number): number {
  if (t >= BURN_TIME) return M_DRY;
  return M0 - (M0 - M_DRY) * (t / BURN_TIME); // linear propellant consumption
}

const rocketSim = {
  t: 0, x: 0, y: 0, vx: 0, vy: 0,
  pitch: 0, acc: 0, thrust: T_SL, mass: M0,
  paused: false,
  userSpeed: 0,
  trail: [] as TrailPoint[],

  speed: (): number => (rocketSim.userSpeed !== 0 ? rocketSim.userSpeed : rocketSim.t < 10 ? 1 : 10),

  reset: (): void => {
    rocketSim.t = 0; rocketSim.x = 0; rocketSim.y = 0;
    rocketSim.vx = 0; rocketSim.vy = 0; rocketSim.pitch = 0;
    rocketSim.acc = T_SL - G0; rocketSim.thrust = T_SL; rocketSim.mass = M0;
    rocketSim.userSpeed = 0;
    rocketSim.trail.length = 0;             // same array object, emptied
  },

  step: (dtRaw: number): void => {
    let rem = dtRaw;
    if (!isFinite(rem) || rem < 0) rem = 0;
    if (rem > 3600) rem = 3600;
    const SUB = 0.02;
    while (rem > 1e-9) {
      const h = Math.min(SUB, rem);
      rocketSim.integrate(h);
      rem -= h;
    }
    rocketSim.trail.push({ x: rocketSim.x, y: rocketSim.y + PAD_TOP, z: 0 });
    if (rocketSim.trail.length > 6000) rocketSim.trail.splice(0, 1000);
  },

  integrate: (h: number): void => {
    const t = rocketSim.t;
    const m = massAt(t);
    const burnt = t >= BURN_TIME;
    const T = burnt ? 0 : Math.min(T_SL, 3 * m * G0);   // throttle limit
    const p = pitchAt(t);
    const alt = Math.max(rocketSim.y, 0);
    const g = G0 * Math.pow(R_EARTH / (R_EARTH + alt), 2);
    const aUp = (T * Math.cos(p)) / m - g;               // net vertical acceleration
    const aH = (T * Math.sin(p)) / m;

    rocketSim.vy += aUp * h;
    rocketSim.vx += aH * h;
    rocketSim.y += rocketSim.vy * h;
    rocketSim.x += rocketSim.vx * h;

    if (rocketSim.y <= 0) {                 // cannot go below the pad
      rocketSim.y = 0;
      if (rocketSim.vy < 0) rocketSim.vy = 0;
    }
    rocketSim.t += h;
    rocketSim.mass = m;
    rocketSim.thrust = T;
    rocketSim.pitch = p;
    rocketSim.acc = (rocketSim.y <= 0 && rocketSim.vy === 0 && aUp < 0) ? 0 : aUp;
  },

  state: (): { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number } => ({
    t: rocketSim.t,
    alt: rocketSim.y,
    vel: Math.hypot(rocketSim.vx, rocketSim.vy),
    acc: rocketSim.acc,
    pitch: rocketSim.pitch,
    speed: rocketSim.speed(),
  }),
};
(window as any).__rocket = rocketSim;

/* ------------------------------ renderer ------------------------------- */
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  logarithmicDepthBuffer: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.5, 6e7);
camera.position.set(82, 8, 96);

const hazeColor = new THREE.Color(0.60, 0.70, 0.83);
scene.fog = new THREE.Fog(hazeColor.getHex(), 3000, 90000);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight), 0.72, 0.62, 0.85);
composer.addPass(bloom);
composer.addPass(new OutputPass());

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

const sunDir = new THREE.Vector3(0.58, 0.46, 0.67).normalize();

/* ======================= procedural canvas textures ===================== */
function makeCanvas(w: number, h: number): { c: HTMLCanvasElement; x: CanvasRenderingContext2D } {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return { c, x: c.getContext('2d')! };
}
let MAX_ANISO = 4;
function toTex(c: HTMLCanvasElement, rx = 1, ry = 1, srgb = true): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.anisotropy = MAX_ANISO;
  return t;
}

function concreteTexture(): THREE.CanvasTexture {
  const S = 1024; const { c, x } = makeCanvas(S, S);
  x.fillStyle = '#9c9a93'; x.fillRect(0, 0, S, S);
  for (let i = 0; i < 26000; i++) {
    const g = 120 + Math.random() * 80;
    x.fillStyle = `rgba(${g},${g - 3},${g - 8},${0.05 + Math.random() * 0.25})`;
    x.fillRect(Math.random() * S, Math.random() * S, 1 + Math.random() * 3, 1 + Math.random() * 3);
  }
  for (let i = 0; i < 90; i++) {                 // stains
    const px = Math.random() * S, py = Math.random() * S, r = 20 + Math.random() * 110;
    const gr = x.createRadialGradient(px, py, 0, px, py, r);
    const dark = Math.random() < 0.6;
    gr.addColorStop(0, dark ? 'rgba(40,38,36,0.18)' : 'rgba(210,208,200,0.16)');
    gr.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = gr; x.beginPath(); x.arc(px, py, r, 0, Math.PI * 2); x.fill();
  }
  x.strokeStyle = 'rgba(60,58,55,0.45)'; x.lineWidth = 2;   // expansion joints
  for (let i = 0; i <= 4; i++) {
    const p = (i / 4) * S;
    x.beginPath(); x.moveTo(p, 0); x.lineTo(p, S); x.stroke();
    x.beginPath(); x.moveTo(0, p); x.lineTo(S, p); x.stroke();
  }
  return toTex(c, 1, 1);
}

function groundTexture(): THREE.CanvasTexture {
  const S = 2048; const { c, x } = makeCanvas(S, S);
  x.fillStyle = '#4c5a33'; x.fillRect(0, 0, S, S);
  const cols = ['#5b6b3c', '#43512c', '#6b7448', '#7d7a52', '#3b4a29', '#8a8560'];
  for (let i = 0; i < 9000; i++) {
    x.fillStyle = cols[(Math.random() * cols.length) | 0];
    x.globalAlpha = 0.06 + Math.random() * 0.22;
    const r = 4 + Math.random() * 42;
    x.beginPath(); x.ellipse(Math.random() * S, Math.random() * S, r, r * (0.5 + Math.random()), Math.random() * 3, 0, Math.PI * 2); x.fill();
  }
  x.globalAlpha = 1;
  // sandy clearings (Florida scrub / sand)
  for (let i = 0; i < 260; i++) {
    const px = Math.random() * S, py = Math.random() * S, r = 20 + Math.random() * 90;
    const gr = x.createRadialGradient(px, py, 0, px, py, r);
    gr.addColorStop(0, 'rgba(196,186,150,0.35)'); gr.addColorStop(1, 'rgba(196,186,150,0)');
    x.fillStyle = gr; x.beginPath(); x.arc(px, py, r, 0, Math.PI * 2); x.fill();
  }
  // roads
  x.strokeStyle = '#6e6d66'; x.lineWidth = 7;
  const roads: number[][] = [[0.18, 0, 0.18, 1], [0.72, 0, 0.72, 1], [0, 0.34, 1, 0.34], [0, 0.81, 1, 0.81]];
  for (const r of roads) { x.beginPath(); x.moveTo(r[0] * S, r[1] * S); x.lineTo(r[2] * S, r[3] * S); x.stroke(); }
  x.strokeStyle = 'rgba(220,220,210,0.5)'; x.lineWidth = 1.4; x.setLineDash([10, 14]);
  for (const r of roads) { x.beginPath(); x.moveTo(r[0] * S, r[1] * S); x.lineTo(r[2] * S, r[3] * S); x.stroke(); }
  x.setLineDash([]);
  // access road curving to the pad
  x.strokeStyle = '#787770'; x.lineWidth = 9;
  x.beginPath(); x.moveTo(0.5 * S, S); x.quadraticCurveTo(0.42 * S, 0.72 * S, 0.5 * S, 0.52 * S); x.stroke();
  return toTex(c, 1, 1);
}

function farGroundTexture(): THREE.CanvasTexture {
  const S = 512; const { c, x } = makeCanvas(S, S);
  x.fillStyle = '#55603a'; x.fillRect(0, 0, S, S);
  const cols = ['#606b40', '#4a5530', '#6d7449', '#7f7c55', '#3f4c2a'];
  for (let i = 0; i < 1400; i++) {
    x.fillStyle = cols[(Math.random() * cols.length) | 0];
    x.globalAlpha = 0.10 + Math.random() * 0.3;
    const r = 3 + Math.random() * 34;
    x.beginPath(); x.arc(Math.random() * S, Math.random() * S, r, 0, Math.PI * 2); x.fill();
  }
  x.globalAlpha = 1;
  x.strokeStyle = 'rgba(150,148,130,0.5)'; x.lineWidth = 1.5;
  for (let i = 0; i < 7; i++) {
    x.beginPath(); x.moveTo(0, Math.random() * S); x.lineTo(S, Math.random() * S); x.stroke();
  }
  return toTex(c, 1, 1);
}

function smokeTexture(): THREE.CanvasTexture {
  const S = 256; const { c, x } = makeCanvas(S, S);
  x.clearRect(0, 0, S, S);
  for (let i = 0; i < 90; i++) {
    const a = Math.random() * Math.PI * 2;
    const rr = Math.pow(Math.random(), 0.55) * 78;
    const px = 128 + Math.cos(a) * rr, py = 128 + Math.sin(a) * rr;
    const rad = 22 + Math.random() * 56;
    const gr = x.createRadialGradient(px, py, 0, px, py, rad);
    gr.addColorStop(0, `rgba(255,255,255,${0.08 + Math.random() * 0.13})`);
    gr.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = gr; x.beginPath(); x.arc(px, py, rad, 0, Math.PI * 2); x.fill();
  }
  x.globalCompositeOperation = 'destination-in';
  const m = x.createRadialGradient(128, 128, 8, 128, 128, 126);
  m.addColorStop(0, 'rgba(255,255,255,1)');
  m.addColorStop(0.55, 'rgba(255,255,255,0.9)');
  m.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = m; x.fillRect(0, 0, S, S);
  x.globalCompositeOperation = 'source-over';
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = MAX_ANISO;
  return t;
}

function bodyTexture(): THREE.CanvasTexture {
  const W = 1024, H = 1024; const { c, x } = makeCanvas(W, H);
  x.fillStyle = '#f2f3f5'; x.fillRect(0, 0, W, H);
  // subtle vertical shading + seams (canvas-x = around the body)
  for (let i = 0; i < W; i++) {
    const u = i / W;
    const s = 0.9 + 0.1 * Math.cos((u - 0.5) * Math.PI * 2);
    x.fillStyle = `rgba(${(120 * s) | 0},${(122 * s) | 0},${(128 * s) | 0},0.06)`;
    x.fillRect(i, 0, 1, H);
  }
  x.strokeStyle = 'rgba(150,155,162,0.35)'; x.lineWidth = 1;
  for (let i = 0; i < 10; i++) { const px = (i / 10) * W; x.beginPath(); x.moveTo(px, 0); x.lineTo(px, H); x.stroke(); }
  // horizontal weld rings (canvas-y = along the body)
  x.strokeStyle = 'rgba(160,165,172,0.45)';
  for (let i = 1; i < 12; i++) { const py = (i / 12) * H; x.beginPath(); x.moveTo(0, py); x.lineTo(W, py); x.stroke(); }
  // black roll pattern
  x.fillStyle = '#1b1d20';
  for (let i = 0; i < 10; i++) x.fillRect(i * (W / 10), 0, W / 60, H);
  // lettering running along the body
  x.save();
  x.translate(W * 0.25, H * 0.52); x.rotate(-Math.PI / 2);
  x.fillStyle = '#16181b';
  x.font = 'bold 118px sans-serif';
  x.textAlign = 'center'; x.textBaseline = 'middle';
  x.fillText('F A L C O N  9', 0, 0);
  x.restore();
  x.save();
  x.translate(W * 0.75, H * 0.55); x.rotate(-Math.PI / 2);
  x.fillStyle = '#2a2d31';
  x.font = 'bold 62px sans-serif';
  x.textAlign = 'center'; x.textBaseline = 'middle';
  x.fillText('UNITED STATES  •  CAPE CANAVERAL', 0, 0);
  x.restore();
  // flag
  const fx = W * 0.25 - 190, fy = H * 0.10, fw = 150, fh = 82;
  x.fillStyle = '#ffffff'; x.fillRect(fx, fy, fw, fh);
  for (let i = 0; i < 13; i++) if (i % 2 === 0) { x.fillStyle = '#b31942'; x.fillRect(fx, fy + (i * fh) / 13, fw, fh / 13); }
  x.fillStyle = '#0a3161'; x.fillRect(fx, fy, fw * 0.42, (fh / 13) * 7);
  x.fillStyle = '#ffffff';
  for (let r = 0; r < 5; r++) for (let cI = 0; cI < 4; cI++) {
    x.beginPath(); x.arc(fx + 8 + cI * 15, fy + 8 + r * 11, 2.4, 0, Math.PI * 2); x.fill();
  }
  return toTex(c, 1, 1);
}

/* ================================= sky ================================== */
const skyUniforms = {
  uSunDir: { value: sunDir.clone() },
  uAlt: { value: 0 },
  uTime: { value: 0 },
  uHaze: { value: hazeColor.clone() },
};
const skyMat = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  fog: false,
  vertexShader: /* glsl */`
    varying vec3 vDir;
    void main(){
      vDir = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: /* glsl */`
    precision highp float;
    varying vec3 vDir;
    uniform vec3 uSunDir; uniform float uAlt; uniform float uTime; uniform vec3 uHaze;
    float hash31(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
    vec3 starField(vec3 d){
      vec3 acc = vec3(0.0);
      for (int i = 0; i < 3; i++){
        float fi = float(i);
        float sc = 70.0 + fi * 110.0;
        vec3 p = d * sc;
        vec3 id = floor(p);
        vec3 f = fract(p) - 0.5;
        float r = hash31(id + fi * 37.13);
        float th = 0.976 - fi * 0.006;
        if (r > th){
          float mag = (r - th) / (1.0 - th);
          float dd = length(f);
          float s = exp(-dd * dd * (110.0 - fi * 30.0));
          vec3 tint = mix(vec3(0.72, 0.82, 1.0), vec3(1.0, 0.88, 0.72), hash31(id * 2.7 + 3.1));
          acc += tint * s * (0.25 + 0.9 * mag) * 1.7;
        }
      }
      return acc;
    }
    void main(){
      vec3 d = normalize(vDir);
      float altF   = smoothstep(45000.0, 100000.0, uAlt);
      float thickF = smoothstep(15000.0, 95000.0, uAlt);
      vec3 horizon = vec3(0.62, 0.72, 0.85);
      vec3 zenith  = vec3(0.055, 0.16, 0.46);
      float up = clamp(d.y, 0.0, 1.0);
      vec3 col = mix(horizon, zenith, pow(up, 0.42));
      col *= (1.0 - 0.92 * thickF);
      col = mix(col, uHaze * 0.55, smoothstep(0.02, -0.12, d.y));
      float sd = max(dot(d, uSunDir), 0.0);
      col += vec3(1.0, 0.86, 0.62) * pow(sd, 3500.0) * 55.0;
      col += vec3(1.0, 0.80, 0.55) * pow(sd, 9.0) * 0.22 * (1.0 - altF);
      col += vec3(0.25, 0.50, 0.95) * exp(-abs(d.y) * 14.0) * altF * 0.55;
      float starMask = smoothstep(66000.0, 96000.0, uAlt);
      col += starField(d) * starMask * (1.0 - 0.7 * exp(-abs(d.y) * 10.0));
      gl_FragColor = vec4(col, 1.0);
    }`,
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(4e5, 32, 20), skyMat);
sky.frustumCulled = false;
sky.renderOrder = -1000;
scene.add(sky);

/* ============================ Earth + limb ============================= */
const NOISE_GLSL = /* glsl */`
  float h31(vec3 p){ p = fract(p * 0.3183099 + vec3(0.71,0.113,0.419)); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float vnoise(vec3 x){
    vec3 i = floor(x), f = fract(x); f = f*f*(3.0-2.0*f);
    return mix(mix(mix(h31(i+vec3(0,0,0)),h31(i+vec3(1,0,0)),f.x),
                   mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x), f.y),
               mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),
                   mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x), f.y), f.z);
  }
  float fbm4(vec3 p){ float a=0.5,s=0.0; for(int i=0;i<4;i++){ s+=a*vnoise(p); p*=2.07; a*=0.5;} return s; }
`;
const earthMat = new THREE.ShaderMaterial({
  uniforms: { uSun: { value: sunDir.clone() }, uTime: { value: 0 } },
  vertexShader: /* glsl */`
    varying vec3 vW; varying vec3 vN;
    void main(){
      vec4 wp = modelMatrix * vec4(position,1.0);
      vW = wp.xyz; vN = normalize(mat3(modelMatrix) * normal);
      gl_Position = projectionMatrix * viewMatrix * wp;
    }`,
  fragmentShader: /* glsl */`
    precision highp float;
    varying vec3 vW; varying vec3 vN;
    uniform vec3 uSun; uniform float uTime;
    ${NOISE_GLSL}
    void main(){
      vec3 N = normalize(vN);
      float cont = fbm4(N * 2.7);
      float land = smoothstep(0.50, 0.58, cont);
      vec3 ocean = vec3(0.008, 0.035, 0.085);
      vec3 landC = mix(vec3(0.045,0.075,0.028), vec3(0.10,0.085,0.04), fbm4(N*9.0));
      vec3 col = mix(ocean, landC, land);
      float cl = fbm4(N * 6.5 + vec3(uTime*0.0015, 0.0, 0.0));
      col = mix(col, vec3(0.85,0.87,0.9), smoothstep(0.52, 0.72, cl) * 0.8);
      float ndl = dot(N, uSun);
      col *= (0.02 + 2.3 * max(ndl, 0.0));
      col += vec3(0.01,0.02,0.04) * smoothstep(-0.2, 0.3, ndl);
      gl_FragColor = vec4(col, 1.0);
    }`,
});
const earth = new THREE.Mesh(new THREE.SphereGeometry(R_EARTH, 128, 96), earthMat);
earth.position.set(0, -R_EARTH, 0);
earth.frustumCulled = false;
scene.add(earth);

const atmoMat = new THREE.ShaderMaterial({
  uniforms: { uSun: { value: sunDir.clone() }, uCam: { value: new THREE.Vector3() } },
  side: THREE.BackSide,
  transparent: true,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  vertexShader: /* glsl */`
    varying vec3 vW; varying vec3 vN;
    void main(){
      vec4 wp = modelMatrix * vec4(position,1.0);
      vW = wp.xyz; vN = normalize(mat3(modelMatrix)*normal);
      gl_Position = projectionMatrix * viewMatrix * wp;
    }`,
  fragmentShader: /* glsl */`
    precision highp float;
    varying vec3 vW; varying vec3 vN;
    uniform vec3 uSun; uniform vec3 uCam;
    void main(){
      vec3 N = normalize(vN);
      vec3 V = normalize(uCam - vW);
      float rim = pow(1.0 - abs(dot(N, V)), 3.0);
      float sun = smoothstep(-0.3, 0.35, dot(N, uSun));
      vec3 col = mix(vec3(0.18,0.42,0.95), vec3(0.9,0.55,0.35), pow(1.0-abs(dot(N,uSun)),6.0)*0.5);
      gl_FragColor = vec4(col * rim * sun * 1.5, 1.0);
    }`,
});
const atmo = new THREE.Mesh(new THREE.SphereGeometry(R_EARTH * 1.035, 96, 64), atmoMat);
atmo.position.set(0, -R_EARTH, 0);
atmo.frustumCulled = false;
atmo.renderOrder = 5;
scene.add(atmo);

/* ============================== lighting =============================== */
const sun = new THREE.DirectionalLight(0xfff2e0, 3.0);
sun.position.copy(sunDir).multiplyScalar(900);
sun.target.position.set(0, 20, 0);
scene.add(sun, sun.target);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 200;
sun.shadow.camera.far = 1800;
sun.shadow.camera.left = -170;
sun.shadow.camera.right = 170;
sun.shadow.camera.top = 190;
sun.shadow.camera.bottom = -120;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.35;
scene.add(new THREE.HemisphereLight(0x9dc0ff, 0x53512f, 1.15));

/* ================================ land ================================= */
MAX_ANISO = Math.min(8, renderer.capabilities.getMaxAnisotropy());

const groundMat = new THREE.MeshStandardMaterial({ map: groundTexture(), roughness: 0.95, metalness: 0.0 });
const localGround = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), groundMat);
localGround.rotation.x = -Math.PI / 2;
localGround.position.y = 0.4;
localGround.receiveShadow = true;
scene.add(localGround);

const farTex = farGroundTexture(); farTex.repeat.set(300, 600);
const farMat = new THREE.MeshStandardMaterial({ map: farTex, roughness: 1.0, metalness: 0.0 });
const farLand = new THREE.Mesh(new THREE.PlaneGeometry(400000, 800000), farMat);
farLand.rotation.x = -Math.PI / 2;
farLand.position.set(3000 - 200000, 0, 0);
scene.add(farLand);

/* ocean --------------------------------------------------------------- */
const oceanMat = new THREE.ShaderMaterial({
  uniforms: {
    uCam: { value: new THREE.Vector3() },
    uSun: { value: sunDir.clone() },
    uHaze: { value: hazeColor.clone() },
    uTime: { value: 0 },
  },
  vertexShader: /* glsl */`
    varying vec3 vW;
    void main(){
      vec4 wp = modelMatrix * vec4(position,1.0);
      vW = wp.xyz;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }`,
  fragmentShader: /* glsl */`
    precision highp float;
    varying vec3 vW;
    uniform vec3 uCam, uSun, uHaze; uniform float uTime;
    void main(){
      vec3 V = normalize(uCam - vW);
      vec2 p = vW.xz;
      float w1 = sin(p.x*0.045 + uTime*1.1) * cos(p.y*0.038 - uTime*0.8);
      float w2 = sin(p.x*0.013 - uTime*0.4 + sin(p.y*0.02)*2.0);
      vec3 N = normalize(vec3(w1*0.03 + w2*0.02, 1.0, w1*0.026 - w2*0.03));
      vec3 base = vec3(0.012, 0.045, 0.075);
      float diff = max(dot(N, uSun), 0.0);
      vec3 col = base * (0.30 + 1.6*diff);
      vec3 H = normalize(uSun + V);
      col += vec3(1.0,0.95,0.85) * pow(max(dot(N,H),0.0), 420.0) * 4.0;
      float fres = pow(1.0 - max(dot(N,V),0.0), 4.0);
      col = mix(col, uHaze * 0.9, fres * 0.65);
      float d = length(uCam - vW);
      float f = 1.0 - exp(-pow(d/110000.0, 1.5));
      col = mix(col, uHaze, clamp(f, 0.0, 1.0));
      gl_FragColor = vec4(col, 1.0);
    }`,
});
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(400000, 800000), oceanMat);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(3000 + 200000, -0.35, 0);
scene.add(ocean);

/* ============================ launch complex =========================== */
const concreteTex = concreteTexture();
const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.93, metalness: 0.0 });
const metalMat = new THREE.MeshStandardMaterial({ color: 0x8d9095, roughness: 0.55, metalness: 0.75 });
const darkMetalMat = new THREE.MeshStandardMaterial({ color: 0x35383c, roughness: 0.6, metalness: 0.7 });

// apron around the pad
const apronTex = concreteTex.clone(); apronTex.needsUpdate = true; apronTex.repeat.set(14, 14);
const apron = new THREE.Mesh(
  new THREE.PlaneGeometry(520, 520),
  new THREE.MeshStandardMaterial({ map: apronTex, roughness: 0.95, color: 0xb9b7ae })
);
apron.rotation.x = -Math.PI / 2;
apron.position.y = 0.46;
apron.receiveShadow = true;
scene.add(apron);

function box(w: number, h: number, d: number, mat: THREE.Material, x: number, y: number, z: number, shadow = true): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.castShadow = shadow; m.receiveShadow = true;
  return m;
}
const padGroup = new THREE.Group();
scene.add(padGroup);

// four slabs leaving a 14 x 14 m flame trench in the middle
const OUT = 64, HALF = OUT / 2, HOLE = 14, SLAB = (OUT - HOLE) / 2;
padGroup.add(box(OUT, 2, SLAB, concreteMat, 0, 1, -(HOLE / 2 + SLAB / 2)));
padGroup.add(box(OUT, 2, SLAB, concreteMat, 0, 1, (HOLE / 2 + SLAB / 2)));
padGroup.add(box(SLAB, 2, HOLE, concreteMat, -(HOLE / 2 + SLAB / 2), 1, 0));
padGroup.add(box(SLAB, 2, HOLE, concreteMat, (HOLE / 2 + SLAB / 2), 1, 0));
// trench walls & refractor
const trenchMat = new THREE.MeshStandardMaterial({ color: 0x3a3a38, roughness: 1, side: THREE.DoubleSide });
padGroup.add(box(HOLE + 2, 12, HOLE + 2, trenchMat, 0, -6, 0, false));
padGroup.add(box(9, 1.2, HOLE + 1, concreteMat, -2.6, -8.4, 0).rotateZ ? box(9, 1.2, HOLE + 1, concreteMat, -2.6, -8.4, 0) : box(1, 1, 1, concreteMat, 0, -99, 0));
const deflA = box(11, 1.0, HOLE + 1, concreteMat, -3.0, -7.4, 0); deflA.rotation.z = 0.42; padGroup.add(deflA);
const deflB = box(11, 1.0, HOLE + 1, concreteMat, 3.0, -7.4, 0); deflB.rotation.z = -0.42; padGroup.add(deflB);
// hold-down / transport erector base
padGroup.add(box(9, 0.8, 9, darkMetalMat, 0, 2.4, 0));

/* lattice helper ------------------------------------------------------- */
function lattice(w: number, d: number, h: number, levels: number, member: number, mat: THREE.Material): THREE.InstancedMesh {
  const corners: number[][] = [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]];
  const segs: THREE.Vector3[][] = [];
  for (const cn of corners) segs.push([new THREE.Vector3(cn[0], 0, cn[1]), new THREE.Vector3(cn[0], h, cn[1])]);
  for (let i = 0; i <= levels; i++) {
    const y = (i / levels) * h;
    for (let k = 0; k < 4; k++) {
      const a = corners[k], b = corners[(k + 1) % 4];
      segs.push([new THREE.Vector3(a[0], y, a[1]), new THREE.Vector3(b[0], y, b[1])]);
    }
    if (i < levels) {
      const y2 = ((i + 1) / levels) * h;
      for (let k = 0; k < 4; k++) {
        const a = corners[k], b = corners[(k + 1) % 4];
        segs.push([new THREE.Vector3(a[0], y, a[1]), new THREE.Vector3(b[0], y2, b[1])]);
        segs.push([new THREE.Vector3(b[0], y, b[1]), new THREE.Vector3(a[0], y2, a[1])]);
      }
    }
  }
  const dummy = new THREE.Object3D();
  const up = new THREE.Vector3(0, 1, 0);
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat, segs.length);
  for (let i = 0; i < segs.length; i++) {
    const p0 = segs[i][0], p1 = segs[i][1];
    const dir = new THREE.Vector3().subVectors(p1, p0);
    const len = dir.length();
    dummy.position.copy(p0).addScaledVector(dir, 0.5);
    dummy.quaternion.setFromUnitVectors(up, dir.clone().normalize());
    dummy.scale.set(member, len, member);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
  }
  mesh.instanceMatrix.needsUpdate = true;
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}

/* launch / umbilical tower -------------------------------------------- */
const TOWER_H = 82;
const tower = lattice(11, 11, TOWER_H, 17, 0.42, metalMat);
tower.position.set(-17, PAD_TOP, 0);
padGroup.add(tower);
for (const py of [26, 48, 66, 78]) {
  const pf = box(9, 0.5, 13, darkMetalMat, -12.5, PAD_TOP + py, 0);
  padGroup.add(pf);
  padGroup.add(box(0.3, 1.6, 13, metalMat, -8.2, PAD_TOP + py + 1, 0));
}
padGroup.add(box(6.5, 1.2, 1.6, metalMat, -5.6, PAD_TOP + 44, 0));    // umbilical arm
padGroup.add(box(6.5, 1.2, 1.6, metalMat, -5.6, PAD_TOP + 62, 0));
padGroup.add(box(3.0, 12, 3.0, new THREE.MeshStandardMaterial({ color: 0xd7d9db, roughness: 0.7 }), -20, PAD_TOP + TOWER_H + 5, 0));

/* lightning masts ----------------------------------------------------- */
const mastPos: number[][] = [[-58, -58], [58, -58], [-58, 58], [58, 58], [0, 96]];
for (const mp of mastPos) {
  const m = lattice(4.5, 4.5, 92, 9, 0.26, metalMat);
  m.position.set(mp[0], PAD_TOP, mp[1]);
  padGroup.add(m);
  const wirePts: number[] = [];
  for (let k = 0; k < 4; k++) {
    const a = (k / 4) * Math.PI * 2 + Math.PI / 4;
    wirePts.push(mp[0], PAD_TOP + 88, mp[1], mp[0] + Math.cos(a) * 34, PAD_TOP, mp[1] + Math.sin(a) * 34);
  }
  const wg = new THREE.BufferGeometry();
  wg.setAttribute('position', new THREE.Float32BufferAttribute(wirePts, 3));
  padGroup.add(new THREE.LineSegments(wg, new THREE.LineBasicMaterial({ color: 0x2a2a2a, transparent: true, opacity: 0.5 })));
}

/* support buildings --------------------------------------------------- */
const wallMat = new THREE.MeshStandardMaterial({ color: 0xdfe0dd, roughness: 0.8 });
const roofMat = new THREE.MeshStandardMaterial({ color: 0x9aa0a4, roughness: 0.85 });
function building(x: number, z: number, w: number, h: number, d: number, rot: number): void {
  const g = new THREE.Group();
  g.add(box(w, h, d, wallMat, 0, h / 2, 0));
  g.add(box(w * 1.04, 0.8, d * 1.04, roofMat, 0, h + 0.4, 0));
  g.position.set(x, 0.4, z);
  g.rotation.y = rot;
  scene.add(g);
}
building(-250, -170, 60, 26, 150, 0.06);
building(-180, 220, 120, 14, 40, -0.12);
building(210, 240, 44, 12, 90, 0.3);
building(-320, 120, 34, 10, 34, 0.0);
for (let i = 0; i < 3; i++) {
  const tank = new THREE.Mesh(new THREE.CylinderGeometry(11, 11, 24, 24), new THREE.MeshStandardMaterial({ color: 0xe8e8e6, roughness: 0.5, metalness: 0.2 }));
  tank.position.set(-380 - i * 40, 12.4, -40 - i * 30);
  tank.castShadow = true; tank.receiveShadow = true;
  scene.add(tank);
}
const runway = new THREE.Mesh(new THREE.PlaneGeometry(2600, 45), new THREE.MeshStandardMaterial({ color: 0x55564f, roughness: 1 }));
runway.rotation.x = -Math.PI / 2; runway.position.set(-900, 0.5, -700); runway.rotation.z = 0.4;
scene.add(runway);

/* =============================== rocket ================================ */
const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

const bodyTex = bodyTexture();
const whiteMat = new THREE.MeshStandardMaterial({ map: bodyTex, color: 0xffffff, roughness: 0.36, metalness: 0.12 });
const interMat = new THREE.MeshStandardMaterial({ color: 0x2c2e31, roughness: 0.55, metalness: 0.35 });
const engineMat = new THREE.MeshStandardMaterial({ color: 0x3b3d40, roughness: 0.32, metalness: 0.95 });

function addMesh(geo: THREE.BufferGeometry, mat: THREE.Material, y: number, cast = true): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.position.y = y;
  m.castShadow = cast; m.receiveShadow = true;
  rocketGroup.add(m);
  return m;
}
// engine section
addMesh(new THREE.CylinderGeometry(ROCKET_R, ROCKET_R * 0.96, 3.4, 48, 1, true), engineMat, 1.3 + 1.7);
addMesh(new THREE.CylinderGeometry(ROCKET_R * 0.96, ROCKET_R * 0.96, 0.5, 48), engineMat, 1.15);
// first stage
addMesh(new THREE.CylinderGeometry(ROCKET_R, ROCKET_R, 39.0, 48, 1, true), whiteMat, 4.7 + 19.5);
// interstage (darker band)
addMesh(new THREE.CylinderGeometry(ROCKET_R * 1.006, ROCKET_R * 1.006, 5.2, 48, 1, true), interMat, 43.7 + 2.6);
// second stage
addMesh(new THREE.CylinderGeometry(ROCKET_R, ROCKET_R, 12.0, 48, 1, true), whiteMat, 48.9 + 6.0);
// nose fairing (ogive, 60.9 -> 70 m)
{
  const pts: THREE.Vector2[] = [];
  const y0 = 60.9, len = ROCKET_H - y0, N = 26;
  for (let i = 0; i <= N; i++) {
    const u = i / N;
    const r = ROCKET_R * Math.pow(Math.cos((u * Math.PI) / 2), 0.62) * (1 - 0.03 * u);
    pts.push(new THREE.Vector2(Math.max(0.02, r), y0 + u * len));
  }
  const fg = new THREE.LatheGeometry(pts, 48);
  const fm = new THREE.Mesh(fg, new THREE.MeshStandardMaterial({ color: 0xf4f5f7, roughness: 0.34, metalness: 0.1 }));
  fm.castShadow = true; fm.receiveShadow = true;
  rocketGroup.add(fm);
  const seam = new THREE.Mesh(new THREE.TorusGeometry(ROCKET_R * 0.995, 0.05, 6, 48), interMat);
  seam.rotation.x = Math.PI / 2; seam.position.y = y0 + 0.4;
  rocketGroup.add(seam);
}
// engines: 1 centre + 8 around
{
  const prof: THREE.Vector2[] = [];
  for (let i = 0; i <= 12; i++) {
    const u = i / 12;
    prof.push(new THREE.Vector2(0.13 + 0.36 * Math.pow(u, 1.6), 1.25 - u * 1.25));
  }
  const nozzleGeo = new THREE.LatheGeometry(prof, 20);
  const nozMats = new THREE.MeshStandardMaterial({ color: 0x2f3134, roughness: 0.28, metalness: 0.98, side: THREE.DoubleSide });
  const centre = new THREE.Mesh(nozzleGeo, nozMats); rocketGroup.add(centre);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const n = new THREE.Mesh(nozzleGeo, nozMats);
    n.position.set(Math.cos(a) * 0.95, 0, Math.sin(a) * 0.95);
    n.rotation.z = -Math.cos(a) * 0.06; n.rotation.x = Math.sin(a) * 0.06;
    rocketGroup.add(n);
  }
}
// grid fins + landing legs
{
  const finTex = (() => { const { c, x } = makeCanvas(128, 128); x.fillStyle = '#3a3d40'; x.fillRect(0, 0, 128, 128);
    x.strokeStyle = '#202225'; x.lineWidth = 5;
    for (let i = 0; i <= 8; i++) { const p = i * 16; x.beginPath(); x.moveTo(p, 0); x.lineTo(p, 128); x.stroke(); x.beginPath(); x.moveTo(0, p); x.lineTo(128, p); x.stroke(); }
    return toTex(c, 1, 1); })();
  const finMat = new THREE.MeshStandardMaterial({ map: finTex, color: 0x9a9da1, roughness: 0.5, metalness: 0.8, side: THREE.DoubleSide });
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
    const fin = new THREE.Mesh(new THREE.BoxGeometry(0.16, 2.1, 2.6), finMat);
    fin.position.set(Math.cos(a) * (ROCKET_R + 0.9), 44.5, Math.sin(a) * (ROCKET_R + 0.9));
    fin.rotation.y = -a;
    fin.castShadow = true;
    rocketGroup.add(fin);
  }
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2;
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.55, 15, 0.7), darkMetalMat);
    leg.position.set(Math.cos(a) * (ROCKET_R + 0.15), 12.5, Math.sin(a) * (ROCKET_R + 0.15));
    leg.rotation.y = -a;
    leg.castShadow = true;
    rocketGroup.add(leg);
  }
}

/* ============================ exhaust plume ============================ */
function plumeGeometry(): THREE.BufferGeometry {
  const pts: THREE.Vector2[] = [];
  const N = 26;
  for (let i = 0; i <= N; i++) {
    const u = i / N;
    let r = 0.55 + 2.1 * Math.pow(u, 0.55);
    if (u > 0.55) r *= 1.0 - 0.6 * Math.pow((u - 0.55) / 0.45, 1.4);
    pts.push(new THREE.Vector2(Math.max(0.03, r), -u));
  }
  return new THREE.LatheGeometry(pts, 30);
}
const plumeGeo = plumeGeometry();
function plumeMaterial(core: boolean): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uFlick: { value: 1 }, uCore: { value: core ? 1 : 0 } },
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){
        vUv = uv;
        vec4 wp = modelMatrix * vec4(position,1.0);
        vN = normalize(mat3(modelMatrix)*normal);
        vV = normalize(cameraPosition - wp.xyz);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: /* glsl */`
      precision highp float;
      varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      uniform float uTime; uniform float uFlick; uniform float uCore;
      void main(){
        float t = vUv.y;                       // 0 at the nozzle, 1 at the tail
        float rim = 1.0 - abs(dot(normalize(vN), normalize(vV)));
        float body = pow(clamp(rim, 0.0, 1.0), 1.35);
        float tail = smoothstep(1.0, 0.12, t);
        float flick = 0.86 + 0.14 * sin(uTime*47.0) + 0.07*sin(uTime*113.0 + 1.7);
        float dia = 0.0;
        if (uCore > 0.5){
          dia = (0.5 + 0.5*sin(t*95.0 - uTime*2.5)) * exp(-t*5.0) * 1.6;
        }
        float a = body * tail * (0.55 + 0.45*flick) * uFlick;
        vec3 hot  = vec3(1.00, 0.97, 0.90);
        vec3 mid  = vec3(1.00, 0.66, 0.28);
        vec3 cold = vec3(0.95, 0.32, 0.10);
        vec3 col = mix(cold, mid, smoothstep(0.0, 0.45, t));
        col = mix(col, hot, smoothstep(0.35, 1.0, t));
        col += hot * dia * (1.0 - uCore*0.2);
        float inten = mix(2.2, 5.0, uCore) * (0.6 + 0.9*t) + dia*3.0;
        gl_FragColor = vec4(col * inten, a);
      }`,
  });
}
const plumeMain = new THREE.Mesh(plumeGeo, plumeMaterial(false));
const plumeCore = new THREE.Mesh(plumeGeo, plumeMaterial(true));
const plumeHalo = new THREE.Mesh(plumeGeo, plumeMaterial(false));
(plumeHalo.material as THREE.ShaderMaterial).uniforms.uCore.value = 0;
plumeHalo.renderOrder = 12; plumeCore.renderOrder = 13; plumeMain.renderOrder = 12;
rocketGroup.add(plumeHalo, plumeCore, plumeMain);

const flameLight = new THREE.PointLight(0xffb066, 2500, 1600, 2);
flameLight.position.set(0, 6, 0);
rocketGroup.add(flameLight);
const flameLight2 = new THREE.PointLight(0xffd9a8, 400, 90, 2);
flameLight2.position.set(0, 1.5, 0);
rocketGroup.add(flameLight2);

/* ======================= smoke / steam particles ======================= */
const smokeTex = smokeTexture();
interface Puff {
  spr: THREE.Sprite; mat: THREE.SpriteMaterial;
  age: number; life: number; active: boolean;
  vx: number; vy: number; vz: number;
  s0: number; s1: number; a0: number; drag: number; buoy: number; spin: number;
}
const PUFF_N = 300;
const puffs: Puff[] = [];
for (let i = 0; i < PUFF_N; i++) {
  const mat = new THREE.SpriteMaterial({
    map: smokeTex, color: 0xffffff, transparent: true, opacity: 0,
    depthWrite: false, fog: true,
  });
  const spr = new THREE.Sprite(mat);
  spr.visible = false;
  spr.renderOrder = 11;
  scene.add(spr);
  puffs.push({ spr, mat, age: 0, life: 1, active: false, vx: 0, vy: 0, vz: 0, s0: 1, s1: 2, a0: 0.5, drag: 0.4, buoy: 0, spin: 0 });
}
let puffCursor = 0;
function spawnPuff(px: number, py: number, pz: number, vx: number, vy: number, vz: number,
  s0: number, s1: number, life: number, a0: number, drag: number, buoy: number, col: number): void {
  let p: Puff | null = null;
  for (let i = 0; i < PUFF_N; i++) {
    const q = puffs[(puffCursor + i) % PUFF_N];
    if (!q.active) { p = q; puffCursor = (puffCursor + i + 1) % PUFF_N; break; }
  }
  if (!p) { p = puffs[puffCursor]; puffCursor = (puffCursor + 1) % PUFF_N; }
  p.active = true; p.age = 0; p.life = life;
  p.spr.position.set(px, py, pz);
  p.vx = vx; p.vy = vy; p.vz = vz;
  p.s0 = s0; p.s1 = s1; p.a0 = a0; p.drag = drag; p.buoy = buoy;
  p.spin = (Math.random() - 0.5) * 0.25;
  p.mat.rotation = Math.random() * Math.PI * 2;
  p.mat.color.setHex(col);
  p.mat.opacity = 0;
  p.spr.scale.set(s0, s0, 1);
  p.spr.visible = true;
}
function updatePuffs(dt: number): void {
  for (const p of puffs) {
    if (!p.active) continue;
    p.age += dt;
    if (p.age >= p.life) { p.active = false; p.spr.visible = false; continue; }
    const k = p.age / p.life;
    const damp = Math.exp(-p.drag * dt);
    p.vx *= damp; p.vz *= damp; p.vy = p.vy * damp + p.buoy * dt;
    p.spr.position.x += p.vx * dt;
    p.spr.position.y += p.vy * dt;
    p.spr.position.z += p.vz * dt;
    if (p.spr.position.y < 1.0 && p.vy < 0) { p.spr.position.y = 1.0; p.vy *= -0.05; }
    const s = p.s0 + (p.s1 - p.s0) * Math.pow(k, 0.55);
    p.spr.scale.set(s, s, 1);
    p.mat.rotation += p.spin * dt;
    p.mat.opacity = p.a0 * smoothstep(0, 0.09, k) * (1 - smoothstep(0.35, 1.0, k));
  }
}

let groundSmokeAcc = 0, contrailAcc = 0, ignitionDone = false;
function emitSmoke(dtSim: number): void {
  const thrustOn = rocketSim.thrust > 0;
  const alt = rocketSim.y;
  const rx = rocketSim.x;
  if (!thrustOn) return;

  if (alt < 170) {
    const rate = 110 * (1 - alt / 170) + 30;
    groundSmokeAcc += rate * dtSim;
    while (groundSmokeAcc >= 1) {
      groundSmokeAcc -= 1;
      const a = Math.random() * Math.PI * 2;
      const rr = 6 + Math.random() * 9;
      const sp = 22 + Math.random() * 32;
      spawnPuff(
        rx + Math.cos(a) * rr, 1.5 + Math.random() * 4, Math.sin(a) * rr,
        Math.cos(a) * sp, 1 + Math.random() * 5, Math.sin(a) * sp,
        7 + Math.random() * 6, 60 + Math.random() * 60,
        14 + Math.random() * 16, 0.55 + Math.random() * 0.25,
        0.35, 1.5, 0xf2f4f6
      );
    }
  }
  if (alt > 5500) {
    contrailAcc += 16 * dtSim;
    while (contrailAcc >= 1) {
      contrailAcc -= 1;
      const j = () => (Math.random() - 0.5) * 4;
      spawnPuff(
        rx + j(), rocketSim.y + PAD_TOP - 2 + j(), j(),
        j() * 0.6, -1 - Math.random(), j() * 0.6,
        6 + Math.random() * 5, 55 + Math.random() * 40,
        70 + Math.random() * 50, 0.22 + Math.random() * 0.12,
        0.05, 0.05, 0xffffff
      );
    }
  }
}

/* ============================== contrail =============================== */
const TRAIL_MAX = 6000;
const trailArr = new Float32Array(TRAIL_MAX * 3);
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailArr, 3));
trailGeo.setDrawRange(0, 0);
const trailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({
  color: 0xffffff, transparent: true, opacity: 0.75, fog: true,
}));
trailLine.frustumCulled = false;
scene.add(trailLine);
function updateTrailLine(): void {
  const tr = rocketSim.trail;
  const n = Math.min(tr.length, TRAIL_MAX);
  for (let i = 0; i < n; i++) {
    const p = tr[tr.length - n + i];
    trailArr[i * 3] = p.x; trailArr[i * 3 + 1] = p.y; trailArr[i * 3 + 2] = p.z;
  }
  trailGeo.setDrawRange(0, n);
  (trailGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
}

/* ================================ HUD ================================== */
const hud = document.createElement('div');
hud.style.cssText =
  'position:fixed;left:14px;top:12px;padding:10px 14px;border-radius:8px;z-index:10;pointer-events:none;' +
  'font:12px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:#e2ecf7;white-space:pre;' +
  'background:rgba(6,12,20,.55);border:1px solid rgba(140,180,220,.25);text-shadow:0 1px 2px #000;';
document.body.appendChild(hud);

const btnWrap = document.createElement('div');
btnWrap.style.cssText = 'position:fixed;right:14px;top:12px;display:flex;gap:6px;z-index:10;';
document.body.appendChild(btnWrap);
const buttons: HTMLButtonElement[] = [];
function mkBtn(label: string, fn: () => void): HTMLButtonElement {
  const b = document.createElement('button');
  b.textContent = label;
  b.style.cssText =
    'padding:6px 11px;border-radius:6px;cursor:pointer;font:12px ui-monospace,monospace;' +
    'color:#e2ecf7;background:rgba(6,12,20,.6);border:1px solid rgba(140,180,220,.3);';
  b.addEventListener('click', (e: MouseEvent) => { fn(); (e.currentTarget as HTMLElement).blur(); });
  btnWrap.appendChild(b);
  buttons.push(b);
  return b;
}
function setSpeed(s: number): void { rocketSim.userSpeed = s; }
mkBtn('x1', () => setSpeed(1));
mkBtn('x10', () => setSpeed(10));
mkBtn('x30', () => setSpeed(30));
const pauseBtn = mkBtn('pause', () => { rocketSim.paused = !rocketSim.paused; });
mkBtn('reset', () => { rocketSim.reset(); ignitionDone = false; });

window.addEventListener('keydown', (e: KeyboardEvent) => {
  const k = e.key;
  if (k === '1') setSpeed(1);
  else if (k === '2') setSpeed(10);
  else if (k === '3') setSpeed(30);
  else if (k === 'p' || k === 'P') rocketSim.paused = !rocketSim.paused;
  else if (k === 'r' || k === 'R') { rocketSim.reset(); ignitionDone = false; }
});

function fmtT(t: number): string {
  const s = Math.floor(t);
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), ss = s % 60;
  return `T+${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(ss).padStart(2, '0')}`;
}

/* ============================== camera ================================= */
const padCamPos = new THREE.Vector3(84, 7.5, 100);
const padLook = new THREE.Vector3(0, 30, 0);
const camPos = padCamPos.clone();
const camLook = padLook.clone();
const tmpV = new THREE.Vector3();
const rocketPos = new THREE.Vector3();

function updateCamera(dt: number): void {
  const t = rocketSim.t;
  const p = rocketSim.pitch;
  rocketPos.set(rocketSim.x, rocketSim.y + PAD_TOP, 0);

  const blend = smoothstep(7, 14, t);
  const D = 92 + Math.min(rocketSim.y / 1200, 1) * 25;
  const axis = new THREE.Vector3(Math.sin(p), Math.cos(p), 0);
  const perp = new THREE.Vector3(-Math.cos(p), Math.sin(p), 0);
  const off = new THREE.Vector3()
    .addScaledVector(axis, -0.10 * D)
    .addScaledVector(perp, 0.52 * D)
    .addScaledVector(new THREE.Vector3(0, 0, 1), 0.80 * D);
  const chasePos = tmpV.copy(rocketPos).add(off);
  if (chasePos.y < 8 && blend < 0.9) chasePos.y = 8;

  const desired = padCamPos.clone().lerp(chasePos, blend);
  const lookTarget = rocketPos.clone().addScaledVector(axis, 10);
  const desiredLook = padLook.clone().lerp(lookTarget, blend);

  const a = 1 - Math.exp(-3.0 * dt);
  const b = 1 - Math.exp(-4.0 * dt);
  camPos.lerp(desired, a);
  camLook.lerp(desiredLook, b);

  // subtle shudder in the plume wash while the rocket is low
  const shake = (rocketSim.y < 250 && rocketSim.thrust > 0) ? (1 - rocketSim.y / 250) * 0.55 : 0;
  camera.position.set(
    camPos.x + (Math.random() - 0.5) * shake,
    camPos.y + (Math.random() - 0.5) * shake,
    camPos.z + (Math.random() - 0.5) * shake
  );
  camera.lookAt(camLook);
}

/* ============================ main loop ================================ */
const clock = new THREE.Clock();
let elapsed = 0;
let firstFrame = true;

function frame(): void {
  const dt = Math.min(clock.getDelta(), 0.25);
  elapsed += dt;
  const speed = rocketSim.speed();
  let simDt = 0;
  if (!rocketSim.paused) {
    simDt = Math.min(dt, 1 / 30) * speed;
    rocketSim.step(simDt);
  }

  // cryogenic vapour at ignition
  if (!ignitionDone && rocketSim.t > 0.01) {
    ignitionDone = true;
    for (let i = 0; i < 26; i++) {
      const a = Math.random() * Math.PI * 2, rr = 5 + Math.random() * 10;
      spawnPuff(Math.cos(a) * rr, 2 + Math.random() * 5, Math.sin(a) * rr,
        Math.cos(a) * (14 + Math.random() * 16), 2 + Math.random() * 3, Math.sin(a) * (14 + Math.random() * 16),
        8, 70, 16 + Math.random() * 10, 0.4, 0.35, 1.2, 0xf6f8fa);
    }
  }

  const alt = rocketSim.y;
  const thrustOn = rocketSim.thrust > 0;
  const throttle = thrustOn ? clamp(rocketSim.thrust / T_SL, 0, 1) : 0;

  // rocket placement
  rocketGroup.position.set(rocketSim.x, rocketSim.y + PAD_TOP, 0);
  rocketGroup.rotation.z = -rocketSim.pitch;
  rocketGroup.visible = alt < 4.5e6;

  // plume: grows longer and wider as the air thins
  const thin = Math.exp(-alt / 8000);
  const lenScale = (10 + 130 * thin) * (0.35 + 0.65 * throttle);
  const radScale = (1 + 0.75 * thin) * (0.5 + 0.5 * throttle);
  const flick = 0.85 + 0.1 * Math.sin(elapsed * 43.0) + 0.05 * Math.sin(elapsed * 97.0 + 2.1);
  plumeMain.visible = plumeCore.visible = plumeHalo.visible = thrustOn;
  plumeMain.scale.set(radScale, lenScale, radScale);
  plumeCore.scale.set(radScale * 0.55, lenScale * 0.30, radScale * 0.55);
  plumeHalo.scale.set(radScale * 1.9, lenScale * 0.75, radScale * 1.9);
  for (const m of [plumeMain, plumeCore, plumeHalo]) {
    const u = (m.material as THREE.ShaderMaterial).uniforms;
    u.uTime.value = elapsed;
    u.uFlick.value = flick;
  }
  flameLight.intensity = thrustOn ? 2600 * flick * throttle : 0;
  flameLight2.intensity = thrustOn ? 500 * flick * throttle : 0;

  // particles
  emitSmoke(simDt);
  updatePuffs(Math.min(simDt, 0.6));
  updateTrailLine();

  // sky / atmosphere / fog driven by the rocket's altitude
  skyUniforms.uAlt.value = alt;
  skyUniforms.uTime.value = elapsed;
  sky.position.copy(camera.position);
  earthMat.uniforms.uTime.value = elapsed;
  atmoMat.uniforms.uCam.value.copy(camera.position);
  oceanMat.uniforms.uCam.value.copy(camera.position);
  oceanMat.uniforms.uTime.value = elapsed;

  const camAlt = camera.position.y;
  const fogFar = THREE.MathUtils.lerp(95000, 6e6, smoothstep(3000, 45000, camAlt));
  (scene.fog as THREE.Fog).far = fogFar;
  (scene.fog as THREE.Fog).color.copy(hazeColor).lerp(new THREE.Color(0.02, 0.04, 0.09), smoothstep(30000, 110000, camAlt));
  scene.fog!.near = Math.max(1500, camAlt * 1.5);

  // shadow frustum follows the pad (where shadows read) but stays sane
  sun.position.copy(sunDir).multiplyScalar(900).add(new THREE.Vector3(rocketSim.x * 0.2, PAD_TOP, 0));
  sun.target.position.set(rocketSim.x * 0.2, PAD_TOP, 0);
  sun.target.updateMatrixWorld();

  updateCamera(dt);

  // HUD
  const st = rocketSim.state();
  const kmh = st.alt / 1000;
  const phase = st.t >= BURN_TIME ? 'COAST' : (st.alt < 1 ? 'IGNITION' : 'ASCENT');
  hud.textContent =
    `${phase.padEnd(9)} ${fmtT(st.t)}\n` +
    `ALT      ${kmh.toFixed(2).padStart(8)} km\n` +
    `VEL      ${(st.vel / 1000).toFixed(3).padStart(8)} km/s\n` +
    `DOWNRNG  ${(rocketSim.x / 1000).toFixed(2).padStart(8)} km\n` +
    `PITCH    ${((st.pitch * 180) / Math.PI).toFixed(1).padStart(8)} deg\n` +
    `THRUST   ${((rocketSim.thrust / 1e6)).toFixed(2).padStart(8)} MN\n` +
    `MASS     ${(rocketSim.mass / 1000).toFixed(1).padStart(8)} t\n` +
    `SPEED    x${st.speed}` + (rocketSim.paused ? '   [PAUSED]' : '') + `\n` +
    `keys 1/2/3 speed   P pause   R reset`;
  pauseBtn.textContent = rocketSim.paused ? 'resume' : 'pause';
  for (let i = 0; i < buttons.length; i++) {
    const want = [1, 10, 30][i];
    buttons[i].style.background = rocketSim.userSpeed === want ? 'rgba(70,120,180,.85)' : 'rgba(6,12,20,.6)';
  }

  composer.render();

  if (firstFrame) { (window as any).__ready = true; firstFrame = false; }
}

function onResize(): void {
  const w = window.innerWidth, h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  bloom.setSize(w, h);
}
window.addEventListener('resize', onResize);

rocketSim.reset();
rocketGroup.position.set(0, PAD_TOP, 0);
renderer.setAnimationLoop(frame);
```