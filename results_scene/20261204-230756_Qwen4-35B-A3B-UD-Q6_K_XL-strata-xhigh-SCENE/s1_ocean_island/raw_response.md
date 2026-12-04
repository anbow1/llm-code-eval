```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

/* ------------------------------------------------------------------ */
/* Waves — single source of truth shared by the GLSL and the JS side. */
/* ------------------------------------------------------------------ */
interface Wave {
  dx: number;
  dy: number;
  L: number;
  a: number;
  q: number;
  k: number;
  w: number;
}
const WAVE_SRC: ReadonlyArray<{ angle: number; L: number; a: number; q: number }> = [
  { angle: 0.26, L: 34.0, a: 0.4, q: 0.65 },
  { angle: 2.36, L: 21.0, a: 0.26, q: 0.7 },
  { angle: -1.31, L: 12.5, a: 0.15, q: 0.75 },
  { angle: -0.26, L: 7.0, a: 0.08, q: 0.8 },
  { angle: 0.96, L: 4.2, a: 0.04, q: 0.8 },
];
const WAVES: Wave[] = WAVE_SRC.map((s) => {
  const k = (Math.PI * 2) / s.L;
  return {
    dx: Math.cos(s.angle),
    dy: Math.sin(s.angle),
    L: s.L,
    a: s.a,
    q: s.q,
    k,
    w: Math.sqrt(9.81 * k),
  };
});
const MAX_AMP = WAVES.reduce((s, w) => s + w.a, 0);

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) h += w.a * Math.sin(w.k * (w.dx * x + w.dy * z) - w.w * t);
  return h;
}

const f6 = (v: number): string => v.toFixed(6);

const WAVE_HEIGHT_GLSL = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
${WAVES.map(
  (w) =>
    `  h += ${f6(w.a)} * sin(${f6(w.k)} * dot(vec2(${f6(w.dx)}, ${f6(w.dy)}), p) - ${f6(w.w)} * t);`
).join('\n')}
  return h;
}`;

const WAVE_DISPLACE_GLSL = `
vec3 waveDisplace(vec2 p, float t) {
  vec3 d = vec3(0.0);
${WAVES.map(
  (w) => `  {
    vec2 dir = vec2(${f6(w.dx)}, ${f6(w.dy)});
    float ph = ${f6(w.k)} * dot(dir, p) - ${f6(w.w)} * t;
    d.x += ${f6(w.q * w.a * w.dx)} * cos(ph);
    d.z += ${f6(w.q * w.a * w.dy)} * cos(ph);
    d.y += ${f6(w.a)} * sin(ph);
  }`
).join('\n')}
  return d;
}`;

const GLSL_NOISE = `
float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}
float vnoise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float fbm2(vec2 p) {
  float s = 0.0;
  float a = 0.5;
  for (int i = 0; i < 4; i++) {
    s += a * vnoise2(p);
    p = p * 2.13 + 17.7;
    a *= 0.5;
  }
  return s;
}`;

/* ------------------------------------------------------------------ */
/* JS noise + island shape                                             */
/* ------------------------------------------------------------------ */
function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}
function vnoise2(x: number, y: number): number {
  const xi = Math.floor(x);
  const yi = Math.floor(y);
  const xf = x - xi;
  const yf = y - yi;
  const u = xf * xf * (3 - 2 * xf);
  const v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi);
  const b = hash2(xi + 1, yi);
  const c = hash2(xi, yi + 1);
  const d = hash2(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm2(x: number, y: number, oct: number): number {
  let amp = 0.5;
  let fx = x;
  let fy = y;
  let sum = 0;
  let norm = 0;
  for (let i = 0; i < oct; i++) {
    sum += amp * vnoise2(fx, fy);
    norm += amp;
    amp *= 0.5;
    fx = fx * 2.03 + 19.19;
    fy = fy * 2.03 + 7.31;
  }
  return sum / norm;
}
function rand(seed: number): number {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
}
function smoothstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
function clamp01(v: number): number {
  return Math.min(1, Math.max(0, v));
}

const BAY_ANG = 0.8622; // bearing of the boat (atan2(14, 12)) — kept as open water
function coastRadius(a: number): number {
  const R = 18.5 + 1.6 * Math.sin(3 * a + 1.7) + 1.1 * Math.sin(5 * a - 0.6);
  let da = a - BAY_ANG;
  da = Math.atan2(Math.sin(da), Math.cos(da));
  const bay = Math.exp(-da * da * 2.0);
  return R * (1 - 0.42 * bay);
}
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const a = Math.atan2(z, x);
  const R = coastRadius(a);
  const t = r / R;
  if (t < 1) {
    const dome = Math.pow(1 - t * t, 1.4);
    let h = 9.2 * dome;
    h += (fbm2(x * 0.08 + 11.3, z * 0.08 + 4.7, 3) - 0.5) * 3.4 * dome;
    h += (fbm2(x * 0.33 + 2.9, z * 0.33 + 8.8, 2) - 0.5) * 0.7 * (1 - t * t);
    return h;
  }
  const u = Math.min(1, (t - 1) / 0.9);
  return -8.0 * smoothstep(0, 1, u) - 0.6 * smoothstep(0, 0.3, u);
}

/* ------------------------------------------------------------------ */
/* Renderer / scene / camera                                           */
/* ------------------------------------------------------------------ */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 1600);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const FOG_COLOR = new THREE.Color(0.68, 0.72, 0.79);
scene.fog = new THREE.Fog(FOG_COLOR.clone(), 70, 250);

/* ------------------------------------------------------------------ */
/* Sun direction + lights                                              */
/* ------------------------------------------------------------------ */
const SUN_DIR = new THREE.Vector3(-0.94, 0.21, -0.26).normalize();

const sun = new THREE.DirectionalLight(new THREE.Color(1.0, 0.62, 0.38), 3.6);
sun.position.copy(SUN_DIR).multiplyScalar(230).add(new THREE.Vector3(4, 0, 6));
sun.target.position.set(4, 0, 6);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -52;
sun.shadow.camera.right = 52;
sun.shadow.camera.top = 52;
sun.shadow.camera.bottom = -52;
sun.shadow.camera.near = 120;
sun.shadow.camera.far = 360;
sun.shadow.bias = -0.00015;
sun.shadow.normalBias = 0.5;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(
  new THREE.Color(0.45, 0.58, 0.82),
  new THREE.Color(0.3, 0.26, 0.2),
  0.9
);
scene.add(hemi);

const bounce = new THREE.DirectionalLight(new THREE.Color(1.0, 0.66, 0.45), 0.55);
bounce.position.set(60, 35, 75);
scene.add(bounce);

/* ------------------------------------------------------------------ */
/* Sky dome                                                            */
/* ------------------------------------------------------------------ */
const SKY_VERT = `
varying vec3 vDir;
void main() {
  vDir = position;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;

const SKY_FRAG = `
varying vec3 vDir;
uniform vec3 uSunDir;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform vec3 uSunTint;
uniform vec3 uHaze;
uniform float uTime;
${GLSL_NOISE}
void main() {
  vec3 d = normalize(vDir);
  float up = clamp(d.y, -1.0, 1.0);
  float grad = pow(1.0 - max(up, 0.0), 1.7);
  vec3 col = mix(uZenith, uHorizon, grad);
  col = mix(col, uHaze, 1.0 - smoothstep(-0.18, 0.02, up));
  float cosT = dot(d, uSunDir);
  if (up > 0.015) {
    vec2 cuv = d.xz / (up + 0.14);
    cuv = cuv * 0.55 + vec2(uTime * 0.010, uTime * 0.004);
    float f = fbm2(cuv);
    float cl = smoothstep(0.52, 0.74, f) * smoothstep(0.015, 0.14, up);
    vec3 cc = mix(vec3(0.98, 0.96, 0.94), vec3(1.05, 0.75, 0.55), pow(max(cosT, 0.0), 4.0));
    col = mix(col, cc, cl * 0.45);
  }
  col += uSunTint * pow(max(cosT, 0.0), 10.0) * 0.35;
  col += uSunTint * pow(max(cosT, 0.0), 90.0) * 0.9;
  col += vec3(1.0, 0.85, 0.65) * smoothstep(0.99962, 0.99982, cosT) * 14.0;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

const skyUniforms = {
  uTime: { value: 0 },
  uSunDir: { value: SUN_DIR.clone() },
  uZenith: { value: new THREE.Color(0.09, 0.24, 0.58) },
  uHorizon: { value: new THREE.Color(0.72, 0.75, 0.82) },
  uSunTint: { value: new THREE.Color(1.0, 0.55, 0.3) },
  uHaze: { value: FOG_COLOR.clone() },
};
const skyMat = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  vertexShader: SKY_VERT,
  fragmentShader: SKY_FRAG,
  side: THREE.BackSide,
  depthWrite: false,
  fog: false,
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(700, 32, 16), skyMat);
sky.frustumCulled = false;
sky.renderOrder = -10;
scene.add(sky);

/* ------------------------------------------------------------------ */
/* Ocean                                                               */
/* ------------------------------------------------------------------ */
const WATER_VERT = `
uniform float uTime;
varying vec3 vWorldPosition;
#include <fog_pars_vertex>
${WAVE_DISPLACE_GLSL}
void main() {
  vec3 gp = position;
  vec3 displaced = gp + waveDisplace(gp.xz, uTime);
  vec4 wp = modelMatrix * vec4(displaced, 1.0);
  vWorldPosition = wp.xyz;
  vec4 mvPosition = viewMatrix * wp;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}`;

const WATER_FRAG = `
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform float uMaxA;
varying vec3 vWorldPosition;
#include <fog_pars_fragment>
${WAVE_HEIGHT_GLSL}
${GLSL_NOISE}
float coastRadius(float ang) {
  float R = 18.5 + 1.6 * sin(3.0 * ang + 1.7) + 1.1 * sin(5.0 * ang - 0.6);
  float da = ang - 0.8622;
  da = atan(sin(da), cos(da));
  float bay = exp(-da * da * 2.0);
  return R * (1.0 - 0.42 * bay);
}
void main() {
  vec2 p = vWorldPosition.xz;
  float e = 0.55;
  float h0 = waveHeight(p, uTime);
  float hx = waveHeight(p + vec2(e, 0.0), uTime);
  float hz = waveHeight(p + vec2(0.0, e), uTime);
  vec3 N = normalize(vec3(-(hx - h0) / e, 1.0, -(hz - h0) / e));
  vec3 V = normalize(cameraPosition - vWorldPosition);
  float dcam = length(cameraPosition - vWorldPosition);

  float ripFade = exp(-dcam * 0.016);
  float r1 = sin(p.x * 1.9 + p.y * 1.4 + uTime * 2.1);
  float r2 = sin(p.x * 0.8 - p.y * 2.3 - uTime * 1.6);
  float r3 = sin((p.x + p.y) * 3.1 - uTime * 2.8);
  N.x += (0.5 * r1 + 0.3 * r2 + 0.2 * r3) * 0.055 * ripFade;
  N.z += (0.5 * r1 - 0.4 * r2 + 0.35 * r3) * 0.055 * ripFade;
  N = normalize(N);

  float dIsl = length(p);
  float ang = atan(p.y, p.x);
  float coast = coastRadius(ang);
  float shore = 1.0 - smoothstep(coast - 0.5, coast + 8.0, dIsl);
  vec3 base = mix(uDeep, uShallow, shore * 0.9);

  float hn = h0 / uMaxA;
  vec3 ssn = normalize(vec3(uSunDir.x, 0.0, uSunDir.z));
  float sss = pow(max(dot(V, -ssn), 0.0), 3.0) * smoothstep(0.1, 0.9, hn);
  base += uShallow * sss * 0.30;

  float fres = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
  vec3 R = reflect(-V, N);
  vec3 skyCol = mix(uHorizon, uZenith, pow(clamp(R.y, 0.0, 1.0), 0.55));
  float glare = pow(max(dot(R, uSunDir), 0.0), 90.0);

  vec3 col = mix(base, skyCol, fres);

  vec3 H = normalize(uSunDir + V);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 420.0) * 3.2 + pow(ndh, 64.0) * 0.30;
  col += uSunColor * (spec + glare * 1.4);

  float fn = fbm2(p * 0.55 + vec2(uTime * 0.22, -uTime * 0.17));
  float crest = smoothstep(0.66, 0.95, hn * 0.5 + 0.5 + (fn - 0.5) * 0.30);
  float band = (1.0 - smoothstep(coast + 0.4, coast + 2.6, dIsl)) * smoothstep(coast - 2.0, coast - 0.3, dIsl);
  float shoreFoam = band * smoothstep(0.34, 0.62, fn);
  float foam = clamp(crest * 0.55 + shoreFoam, 0.0, 1.0);
  col = mix(col, vec3(0.72, 0.80, 0.84), foam * 0.85);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;

const waterUniforms: Record<string, THREE.IUniform> = {
  ...THREE.UniformsUtils.clone(THREE.UniformsLib['fog']),
  uTime: { value: 0 },
  uSunDir: { value: SUN_DIR.clone() },
  uSunColor: { value: new THREE.Color(1.0, 0.62, 0.38) },
  uDeep: { value: new THREE.Color(0.012, 0.075, 0.125) },
  uShallow: { value: new THREE.Color(0.05, 0.35, 0.38) },
  uZenith: { value: new THREE.Color(0.09, 0.24, 0.58) },
  uHorizon: { value: new THREE.Color(0.72, 0.75, 0.82) },
  uMaxA: { value: MAX_AMP },
};
const waterGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
waterGeo.rotateX(-Math.PI / 2);
const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: WATER_VERT,
  fragmentShader: WATER_FRAG,
  fog: true,
});
const water = new THREE.Mesh(waterGeo, waterMat);
water.frustumCulled = false;
scene.add(water);

/* ------------------------------------------------------------------ */
/* Island                                                              */
/* ------------------------------------------------------------------ */
const islandGroup = new THREE.Group();
scene.add(islandGroup);

{
  const RINGS = 72;
  const SEGS = 150;
  const RMAX = 34;
  const vpr = SEGS + 1;
  const count = (RINGS + 1) * vpr;
  const pos = new Float32Array(count * 3);
  let ptr = 0;
  for (let i = 0; i <= RINGS; i++) {
    const r = RMAX * (i / RINGS);
    for (let j = 0; j <= SEGS; j++) {
      const a = (j / SEGS) * Math.PI * 2;
      const x = Math.cos(a) * r;
      const z = Math.sin(a) * r;
      pos[ptr++] = x;
      pos[ptr++] = islandHeight(x, z);
      pos[ptr++] = z;
    }
  }
  const idx: number[] = [];
  for (let i = 0; i < RINGS; i++) {
    for (let j = 0; j < SEGS; j++) {
      const a = i * vpr + j;
      const b = a + 1;
      const c = a + vpr;
      const d = c + 1;
      idx.push(a, b, c, b, d, c);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();

  const nor = geo.attributes.normal as THREE.BufferAttribute;
  const col = new Float32Array(count * 3);
  const sandWet = new THREE.Color(0.44, 0.37, 0.27);
  const sandDry = new THREE.Color(0.72, 0.64, 0.46);
  const grassA = new THREE.Color(0.13, 0.3, 0.08);
  const grassB = new THREE.Color(0.26, 0.4, 0.12);
  const rockC = new THREE.Color(0.34, 0.31, 0.28);
  const underC = new THREE.Color(0.16, 0.24, 0.2);
  const tmp = new THREE.Color();
  const g1 = new THREE.Color();
  const g2 = new THREE.Color();
  for (let i = 0; i < count; i++) {
    const x = pos[i * 3];
    const y = pos[i * 3 + 1];
    const z = pos[i * 3 + 2];
    const ny = Math.min(1, Math.max(0, nor.getY(i)));
    const slope = 1 - ny;
    const n1 = fbm2(x * 0.5 + 31.7, z * 0.5 + 13.1, 3);
    const n2 = fbm2(x * 0.11 + 7.3, z * 0.11 + 19.2, 2);
    tmp.copy(sandWet).lerp(sandDry, smoothstep(0.05, 1.1, y + (n1 - 0.5) * 0.6));
    const gm = smoothstep(1.1, 2.4, y + (n1 - 0.5) * 1.3) * (1 - smoothstep(0.32, 0.6, slope));
    g1.copy(grassA).lerp(grassB, n2);
    tmp.lerp(g1, gm);
    const rm = smoothstep(0.42, 0.7, slope) * smoothstep(-0.2, 0.8, y);
    g2.copy(rockC).multiplyScalar(0.75 + 0.5 * n1);
    tmp.lerp(g2, rm);
    const uw = smoothstep(0.15, -1.6, y);
    g2.copy(underC).multiplyScalar(0.8 + 0.4 * n1);
    tmp.lerp(g2, uw);
    col[i * 3] = tmp.r;
    col[i * 3 + 1] = tmp.g;
    col[i * 3 + 2] = tmp.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.97, metalness: 0 });
  const terrain = new THREE.Mesh(geo, mat);
  terrain.receiveShadow = true;
  terrain.castShadow = true;
  islandGroup.add(terrain);
}

/* ------------------------------------------------------------------ */
/* Palm trees                                                          */
/* ------------------------------------------------------------------ */
interface PalmSpot {
  x: number;
  z: number;
  y: number;
}
function findPalmSpots(count: number): PalmSpot[] {
  let cand: PalmSpot[] = [];
  for (let pass = 0; pass < 2; pass++) {
    cand = [];
    const minY = pass === 0 ? 1.8 : 1.1;
    const maxY = pass === 0 ? 6.0 : 8.0;
    for (let x = -22; x <= 22; x += 1.5) {
      for (let z = -22; z <= 22; z += 1.5) {
        const y = islandHeight(x, z);
        if (y < minY || y > maxY) continue;
        const gx = (islandHeight(x + 0.9, z) - islandHeight(x - 0.9, z)) / 1.8;
        const gz = (islandHeight(x, z + 0.9) - islandHeight(x, z - 0.9)) / 1.8;
        if (Math.hypot(gx, gz) < 0.6) cand.push({ x, z, y });
      }
    }
    if (cand.length >= count) break;
  }
  if (cand.length === 0) return [];
  const chosen: PalmSpot[] = [];
  chosen.push(cand[Math.floor(cand.length * 0.37)]);
  while (chosen.length < Math.min(count, cand.length)) {
    let best: PalmSpot | null = null;
    let bestD = -1;
    for (const c of cand) {
      let dmin = Infinity;
      for (const ch of chosen) {
        const dx = c.x - ch.x;
        const dz = c.z - ch.z;
        const d = dx * dx + dz * dz;
        if (d < dmin) dmin = d;
      }
      if (dmin > bestD) {
        bestD = dmin;
        best = c;
      }
    }
    if (!best) break;
    chosen.push(best);
  }
  return chosen;
}

const trunkMat = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0.3, 0.21, 0.13),
  roughness: 0.95,
});

function buildPalm(spot: PalmSpot, seed: number): { group: THREE.Group; top: THREE.Vector3 } {
  const height = 3.8 + 1.9 * rand(seed * 1.7 + 0.3);
  const leanA = rand(seed * 2.3 + 1.1) * Math.PI * 2;
  const lean = 0.7 + 1.1 * rand(seed * 3.1 + 2.9);
  const pts: THREE.Vector3[] = [];
  const NP = 6;
  for (let i = 0; i <= NP; i++) {
    const s = i / NP;
    const la = leanA + s * 0.7;
    const b = Math.pow(s, 1.9) * lean;
    pts.push(
      new THREE.Vector3(
        spot.x + Math.cos(la) * b,
        spot.y - 0.4 + height * s,
        spot.z + Math.sin(la) * b
      )
    );
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const TS = 18;
  const RS = 8;
  const frames = curve.computeFrenetFrames(TS, false);
  const posArr: number[] = [];
  const idxArr: number[] = [];
  for (let i = 0; i <= TS; i++) {
    const s = i / TS;
    const P = curve.getPoint(s);
    const N = frames.normals[i];
    const B = frames.binormals[i];
    let r = 0.19 * (1 - s) + 0.1 * s;
    r *= 1 + 0.045 * Math.sin(s * Math.PI * 2 * 9 + seed) * (1 - 0.5 * s);
    if (s > 0.85) r *= 1 + (0.5 * (s - 0.85)) / 0.15;
    for (let j = 0; j < RS; j++) {
      const a = (j / RS) * Math.PI * 2;
      const ca = Math.cos(a) * r;
      const sa = Math.sin(a) * r;
      posArr.push(P.x + N.x * ca + B.x * sa, P.y + N.y * ca + B.y * sa, P.z + N.z * ca + B.z * sa);
    }
  }
  for (let i = 0; i < TS; i++) {
    for (let j = 0; j < RS; j++) {
      const a = i * RS + j;
      const b = i * RS + ((j + 1) % RS);
      const c = (i + 1) * RS + j;
      const d = (i + 1) * RS + ((j + 1) % RS);
      idxArr.push(a, b, c, b, d, c);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(posArr, 3));
  g.setIndex(idxArr);
  g.computeVertexNormals();
  const mesh = new THREE.Mesh(g, trunkMat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  const group = new THREE.Group();
  group.add(mesh);
  return { group, top: curve.getPoint(1) };
}

const palmSpots = findPalmSpots(6);
interface LeafData {
  px: number;
  py: number;
  pz: number;
  yaw: number;
  pitch: number;
  scale: number;
  phase: number;
}
const leafData: LeafData[] = [];
const FRONDS = 8;
const palmTops: THREE.Vector3[] = [];
for (let pi = 0; pi < palmSpots.length; pi++) {
  const spot = palmSpots[pi];
  const seed = pi * 7.13 + 3.7;
  const palm = buildPalm(spot, seed);
  islandGroup.add(palm.group);
  palmTops.push(palm.top);
  for (let j = 0; j < FRONDS; j++) {
    leafData.push({
      px: palm.top.x,
      py: palm.top.y,
      pz: palm.top.z,
      yaw: (j * Math.PI * 2) / FRONDS + rand(seed + j * 1.3) * 0.8,
      pitch: 0.12 + 0.5 * rand(seed * 1.3 + j * 2.1),
      scale: 0.85 + 0.4 * rand(seed * 2.7 + j * 5.3),
      phase: rand(seed * 3.1 + j * 9.7) * Math.PI * 2,
    });
  }
}

function buildLeafGeometry(): THREE.BufferGeometry {
  const SEG = 9;
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= SEG; i++) {
    const s = i / SEG;
    const x = s * 2.6;
    const w = 0.3 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.08 + 0.92 * s)), 0.85) * (1 - 0.3 * s);
    const droop = 0.16 * s - 1.05 * s * s;
    positions.push(x, droop, -w);
    positions.push(x, droop + 0.05 * (1 - s * 0.5), 0);
    positions.push(x, droop, w);
  }
  for (let i = 0; i < SEG; i++) {
    const a = i * 3;
    const b = (i + 1) * 3;
    indices.push(a, b, a + 1, a + 1, b, b + 1);
    indices.push(a + 1, b + 1, a + 2, a + 2, b + 1, b + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

const leafMat = new THREE.MeshStandardMaterial({
  color: new THREE.Color(1, 1, 1),
  roughness: 0.8,
  side: THREE.DoubleSide,
});
const leaves = new THREE.InstancedMesh(buildLeafGeometry(), leafMat, leafData.length);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
{
  const c = new THREE.Color();
  for (let i = 0; i < leafData.length; i++) {
    const hue = rand(i * 3.3 + 1.7);
    c.setRGB(0.12 + 0.1 * hue, 0.3 + 0.18 * hue, 0.06 + 0.06 * (1 - hue));
    leaves.setColorAt(i, c);
  }
  if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
}
islandGroup.add(leaves);

const _e = new THREE.Euler();
const _q1 = new THREE.Quaternion();
const _m4 = new THREE.Matrix4();
const _v3 = new THREE.Vector3();
const _s3 = new THREE.Vector3();

function updateLeaves(t: number): void {
  const gust = 0.75 + 0.45 * Math.sin(t * 0.21) * Math.sin(t * 0.093 + 2.2);
  for (let i = 0; i < leafData.length; i++) {
    const L = leafData[i];
    const w1 = Math.sin(t * 1.5 + L.phase);
    const w2 = Math.sin(t * 2.7 + L.phase * 1.71 + 1.3);
    const swayZ = (0.06 * w1 + 0.025 * w2) * gust;
    const swayX = (0.05 * Math.sin(t * 1.15 + L.phase * 0.8) + 0.02 * w2) * gust;
    _e.set(swayX * 0.6, L.yaw, L.pitch + swayZ, 'YZX');
    _q1.setFromEuler(_e);
    _v3.set(L.px, L.py, L.pz);
    _s3.setScalar(L.scale);
    _m4.compose(_v3, _q1, _s3);
    leaves.setMatrixAt(i, _m4);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

/* coconuts */
{
  const cocoGeo = new THREE.SphereGeometry(0.11, 10, 8);
  const cocoMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(0.23, 0.15, 0.08),
    roughness: 0.9,
  });
  const cocos = new THREE.InstancedMesh(cocoGeo, cocoMat, Math.max(1, palmTops.length * 3));
  cocos.castShadow = true;
  let ci = 0;
  for (let pi = 0; pi < palmTops.length; pi++) {
    const top = palmTops[pi];
    for (let k = 0; k < 3; k++) {
      const a = rand(pi * 5.1 + k * 2.3) * Math.PI * 2;
      _v3.set(top.x + Math.cos(a) * 0.17, top.y - 0.18 - 0.06 * k, top.z + Math.sin(a) * 0.17);
      _q1.identity();
      _s3.setScalar(0.9 + 0.3 * rand(pi * 7.7 + k));
      _m4.compose(_v3, _q1, _s3);
      cocos.setMatrixAt(ci++, _m4);
    }
  }
  cocos.count = ci;
  cocos.instanceMatrix.needsUpdate = true;
  islandGroup.add(cocos);
}

/* ------------------------------------------------------------------ */
/* Boat                                                                */
/* ------------------------------------------------------------------ */
const hullMat = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.45,
  metalness: 0.05,
});
const deckMat = new THREE.MeshStandardMaterial({ color: new THREE.Color(0.45, 0.3, 0.17), roughness: 0.8 });
const cabinMat = new THREE.MeshStandardMaterial({ color: new THREE.Color(0.82, 0.84, 0.86), roughness: 0.6 });
const mastMat = new THREE.MeshStandardMaterial({ color: new THREE.Color(0.5, 0.36, 0.22), roughness: 0.8 });
const sailMat = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0.85, 0.84, 0.8),
  roughness: 0.9,
  side: THREE.DoubleSide,
  emissive: new THREE.Color(0.3, 0.16, 0.08),
  emissiveIntensity: 0.35,
});
const flagMat = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0.7, 0.08, 0.05),
  roughness: 0.8,
  side: THREE.DoubleSide,
});

function buildHull(): THREE.Mesh {
  let g: THREE.BufferGeometry = new THREE.BoxGeometry(3.8, 0.95, 1.5, 14, 3, 6);
  const pos = g.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const white = new THREE.Color(0.78, 0.8, 0.84);
  const red = new THREE.Color(0.45, 0.08, 0.06);
  const c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const u = x / 1.9;
    const v = (y + 0.475) / 0.95;
    const au = Math.abs(u);
    const fU =
      u >= 0
        ? Math.pow(Math.max(0, 1 - u * u), 0.55)
        : Math.max(0.3, Math.pow(Math.max(0, 1 - u * u), 0.4));
    const fV = 0.32 + 0.68 * Math.pow(v, 0.75);
    const lift = 0.42 * Math.pow(au, 2.4) * (1 - v) + 0.2 * Math.pow(au, 3.0) * v;
    pos.setXYZ(i, x, y + lift, z * fU * fV);
    c.copy(red).lerp(white, smoothstep(0.34, 0.52, v));
    colors[i * 3] = c.r;
    colors[i * 3 + 1] = c.g;
    colors[i * 3 + 2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  g = mergeVertices(g, 1e-4);
  g.computeVertexNormals();
  const mesh = new THREE.Mesh(g, hullMat);
  mesh.receiveShadow = true;
  return mesh;
}

function sailGeometry(
  A: THREE.Vector3,
  B: THREE.Vector3,
  C: THREE.Vector3,
  billow: number
): THREE.BufferGeometry {
  const NS = 10;
  const NT = 7;
  const pos: number[] = [];
  const idx: number[] = [];
  for (let i = 0; i <= NT; i++) {
    const v = i / NT;
    for (let j = 0; j <= NS; j++) {
      const s = j / NS;
      const k = v * (1 - 0.8 * s);
      const px = A.x + (C.x - A.x) * s + (B.x - A.x) * k;
      const py = A.y + (C.y - A.y) * s + (B.y - A.y) * k;
      const pz =
        A.z + (C.z - A.z) * s + (B.z - A.z) * k +
        billow * Math.sin(Math.PI * s) * Math.sin(Math.PI * v) * 0.9;
      pos.push(px, py, pz);
    }
  }
  for (let i = 0; i < NT; i++) {
    for (let j = 0; j < NS; j++) {
      const a = i * (NS + 1) + j;
      const b = a + 1;
      const c = a + NS + 1;
      const d = c + 1;
      idx.push(a, c, b, b, c, d);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
boat.position.set(12, 0.2, 14);
{
  boat.add(buildHull());
  const deck = new THREE.Mesh(new THREE.BoxGeometry(2.7, 0.08, 0.85), deckMat);
  deck.position.set(0.05, 0.4, 0);
  deck.receiveShadow = true;
  boat.add(deck);
  const cabin = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 1.15, 18), cabinMat);
  cabin.rotation.z = Math.PI / 2;
  cabin.position.set(-0.45, 0.42, 0);
  boat.add(cabin);
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 3.5, 10), mastMat);
  mast.position.set(0.5, 2.13, 0);
  boat.add(mast);
  const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.7, 8), mastMat);
  boom.rotation.z = Math.PI / 2;
  boom.position.set(-0.35, 0.92, 0);
  boat.add(boom);
  const mainSail = new THREE.Mesh(
    sailGeometry(new THREE.Vector3(0.46, 0.98, 0.02), new THREE.Vector3(0.46, 3.8, 0.02), new THREE.Vector3(-1.25, 1.02, 0.02), 0.3),
    sailMat
  );
  boat.add(mainSail);
  const jib = new THREE.Mesh(
    sailGeometry(new THREE.Vector3(1.78, 0.62, 0.02), new THREE.Vector3(0.55, 3.74, 0.02), new THREE.Vector3(0.95, 0.9, 0.02), 0.22),
    sailMat
  );
  boat.add(jib);
  const flagGeo = new THREE.BufferGeometry();
  flagGeo.setAttribute(
    'position',
    new THREE.Float32BufferAttribute([0.5, 3.92, 0, 0.08, 3.84, 0, 0.5, 3.76, 0], 3)
  );
  flagGeo.computeVertexNormals();
  boat.add(new THREE.Mesh(flagGeo, flagMat));
  const rudder = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.55, 0.3), mastMat);
  rudder.position.set(-1.82, -0.15, 0);
  boat.add(rudder);
  boat.traverse((o) => {
    if ((o as THREE.Mesh).isMesh) (o as THREE.Mesh).castShadow = true;
  });
}
scene.add(boat);

/* soft blob shadow to ground the boat on the water */
const blobMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  vertexShader: `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`,
  fragmentShader: `
varying vec2 vUv;
void main() {
  float d = length(vUv - 0.5) * 2.0;
  float a = smoothstep(1.0, 0.2, d) * 0.32;
  gl_FragColor = vec4(0.01, 0.05, 0.07, a);
}`,
});
const blob = new THREE.Mesh(new THREE.CircleGeometry(1, 24), blobMat);
blob.rotation.order = 'YXZ';
blob.renderOrder = 2;
scene.add(blob);

function updateBoat(t: number): void {
  const bx = 12 + Math.sin(t * 0.05 + 2.0) * 1.1;
  const bz = 14 + Math.cos(t * 0.041) * 1.1;
  const h = heightAt(bx, bz, t);
  const hdg = 2.0 + 0.05 * Math.sin(t * 0.09 + 0.7);
  boat.position.set(bx, h + 0.2, bz);
  const fx = Math.cos(hdg);
  const fz = -Math.sin(hdg);
  const sx = Math.sin(hdg);
  const sz = Math.cos(hdg);
  const AL = 1.6;
  const AS = 0.8;
  const hF = heightAt(bx + fx * AL, bz + fz * AL, t);
  const hB = heightAt(bx - fx * AL, bz - fz * AL, t);
  const hS = heightAt(bx + sx * AS, bz + sz * AS, t);
  const hP = heightAt(bx - sx * AS, bz - sz * AS, t);
  const pitch = Math.atan2(hF - hB, 2 * AL) + 0.02 * Math.sin(t * 0.6 + 1.2);
  const roll =
    Math.atan2(hP - hS, 2 * AS) + 0.035 * Math.sin(t * 0.83) + 0.02 * Math.sin(t * 1.7 + 0.5);
  boat.rotation.set(roll, hdg, pitch);
  blob.position.set(bx, h + 0.07, bz);
  blob.rotation.set(-Math.PI / 2, hdg, 0);
}

/* ------------------------------------------------------------------ */
/* Controls / resize / loop / hooks                                    */
/* ------------------------------------------------------------------ */
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 8;
controls.maxDistance = 220;
controls.update();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
let waveTime = 0;
let ready = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  waterUniforms.uTime.value = waveTime;
  skyUniforms.uTime.value = waveTime;
  updateBoat(waveTime);
  updateLeaves(waveTime);
  sky.position.copy(camera.position);
  controls.update();
  renderer.render(scene, camera);
  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => heightAt(x, z, t),
  time: (): number => waveTime,
};
(window as any).__boat = boat;
(window as any).__island = islandGroup;
(window as any).__leaves = leaves;
(window as any).__sun = sun;
```