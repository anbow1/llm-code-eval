```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

/* ============================================================
   1. STATE, CONFIG & HELPERS
   ============================================================ */

interface WaveDef {
  dx: number;
  dz: number;
  amp: number;
  wavelength: number;
  speed: number;
  steep: number;
  phase: number;
}

const WAVES: WaveDef[] = [
  { dx: 1.0, dz: 0.35, amp: 0.5, wavelength: 26.0, speed: 0.9, steep: 0.35, phase: 0.0 },
  { dx: -0.62, dz: 1.0, amp: 0.32, wavelength: 13.0, speed: 1.35, steep: 0.3, phase: 1.7 },
  { dx: 0.42, dz: -1.0, amp: 0.22, wavelength: 6.5, speed: 1.9, steep: 0.25, phase: 3.4 },
  { dx: -1.0, dz: -0.45, amp: 0.1, wavelength: 3.2, speed: 2.6, steep: 0.2, phase: 5.1 },
];
for (const w of WAVES) {
  const l = Math.hypot(w.dx, w.dz);
  w.dx /= l;
  w.dz /= l;
}

const SUN_AZIMUTH = -30;
const SUN_ELEVATION = 20;
const FOG_COLOR = 0xd3e4ee;
const FOG_NEAR = 90;
const FOG_FAR = 380;

interface LeafData {
  top: THREE.Vector3;
  yaw: number;
  tilt: number;
  phase: number;
}

const STATE = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  controls: null as OrbitControls | null,
  sun: null as THREE.DirectionalLight | null,
  sunDir: null as THREE.Vector3 | null,
  ocean: null as THREE.Mesh | null,
  oceanUniforms: null as { [k: string]: THREE.IUniform } | null,
  island: null as THREE.Object3D | null,
  boat: null as THREE.Group | null,
  leaves: null as THREE.InstancedMesh | null,
  leafData: [] as LeafData[],
  waveTime: 0,
  clock: null as THREE.Clock | null,
  boatYaw: 0,
  ready: false,
};

interface Assets {
  islandMat: THREE.MeshStandardMaterial;
  rockMat: THREE.MeshStandardMaterial;
  rockGeo: THREE.DodecahedronGeometry;
  trunkMat: THREE.MeshStandardMaterial;
  trunkGeo: THREE.CylinderGeometry;
  leafMat: THREE.MeshStandardMaterial;
  leafGeo: THREE.BufferGeometry;
  hullMat: THREE.MeshStandardMaterial;
  deckMat: THREE.MeshStandardMaterial;
  trimMat: THREE.MeshStandardMaterial;
  cabinMat: THREE.MeshStandardMaterial;
  sailMat: THREE.MeshStandardMaterial;
  mastMat: THREE.MeshStandardMaterial;
  flagMat: THREE.MeshStandardMaterial;
}

function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rng = mulberry32(1337);

function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
function vnoise(x: number, y: number): number {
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
function fbm(x: number, y: number): number {
  return (
    vnoise(x, y) * 0.6 +
    vnoise(x * 2.13 + 5.2, y * 2.13 + 1.3) * 0.3 +
    vnoise(x * 4.31 + 9.1, y * 4.31 + 7.7) * 0.1
  );
}

/** JS mirror of the GPU wave function (Gerstner horizontal shift ignored). */
function waveHeightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    const k = (Math.PI * 2) / w.wavelength;
    const f = (w.dx * x + w.dz * z) * k + t * w.speed + w.phase;
    h += w.amp * Math.sin(f);
  }
  return h;
}

function fnum(n: number): string {
  return n.toFixed(5);
}

function buildWaveGLSL(): { height: string; shift: string; maxAmp: number } {
  const h: string[] = [];
  const s: string[] = [];
  let maxAmp = 0;
  for (const w of WAVES) {
    const k = (Math.PI * 2) / w.wavelength;
    const kS = fnum(k);
    const d = `vec2(${fnum(w.dx)}, ${fnum(w.dz)})`;
    const ph = `dot(${d}, p) * ${fnum(k)} + t * ${fnum(w.speed)} + ${fnum(w.phase)}`;
    h.push(`  h += ${fnum(w.amp)} * sin(${ph});`);
    s.push(`  s += ${fnum(w.steep)} * ${fnum(w.amp)} * ${d} * cos(${ph});`);
    maxAmp += w.amp;
  }
  return {
    height: `float waveHeight(vec2 p, float t) {\n  float h = 0.0;\n${h.join('\n')}\n  return h;\n}`,
    shift: `vec2 gerstnerShift(vec2 p, float t) {\n  vec2 s = vec2(0.0);\n${s.join('\n')}\n  return s;\n}`,
    maxAmp,
  };
}

/** Procedural island height field (peak ~10, waterline radius ~15). */
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const peak = 10.0;
  const sigma = 7.0;
  let h = peak * Math.exp(-(r * r) / (2 * sigma * sigma));
  const mask = Math.exp(-(r * r) / (2 * 11 * 11));
  h += (fbm(x * 0.14 + 3.7, z * 0.14 + 9.1) - 0.5) * 5.0 * mask;
  h += (fbm(x * 0.5 + 1.3, z * 0.5 + 4.2) - 0.5) * 1.4 * mask;
  h -= THREE.MathUtils.smoothstep(r, 11, 34) * 7.0;
  if (r > 34) h = -7 + (fbm(x * 0.3 + 8.8, z * 0.3 + 2.2) - 0.5) * 0.6;
  return h;
}

const C_SAND = new THREE.Color(0xe0c98f);
const C_SAND_WET = new THREE.Color(0xc4ab7c);
const C_GRASS = new THREE.Color(0x4f7d38);
const C_GRASS_DRY = new THREE.Color(0x86994a);
const C_ROCK = new THREE.Color(0x8d8a80);
const C_FLOOR = new THREE.Color(0x8f8663);

function islandColor(y: number, ny: number, x: number, z: number, out: THREE.Color): void {
  const n = fbm(x * 0.35 + 11.7, z * 0.35 + 3.1);
  if (y < 0.0) {
    out.copy(C_FLOOR).lerp(C_SAND, THREE.MathUtils.clamp((y + 3.0) / 3.0, 0, 1));
  } else if (y < 1.5) {
    out.copy(C_SAND).lerp(C_SAND_WET, THREE.MathUtils.clamp(1 - y / 0.5, 0, 1) * 0.55);
  } else if (y < 2.4) {
    out.copy(C_SAND).lerp(C_GRASS, (y - 1.5) / 0.9);
  } else {
    out.copy(C_GRASS).lerp(C_GRASS_DRY, n);
  }
  const rocky =
    THREE.MathUtils.smoothstep(1 - ny, 0.28, 0.55) +
    THREE.MathUtils.smoothstep(y, 7.5, 10) * 0.5;
  if (rocky > 0) out.lerp(C_ROCK, THREE.MathUtils.clamp(rocky, 0, 1) * (0.45 + n * 0.55));
  const v = 0.92 + n * 0.16;
  out.r *= v;
  out.g *= v;
  out.b *= v;
}

/* ============================================================
   2. RENDERER / SCENE / CAMERA / CONTROLS
   ============================================================ */

function initRenderer(): void {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.62;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  document.body.appendChild(renderer.domElement);
  STATE.renderer = renderer;
}

function initScene(): void {
  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(FOG_COLOR, FOG_NEAR, FOG_FAR);
  STATE.scene = scene;
}

function initCameraAndControls(): void {
  const camera = new THREE.PerspectiveCamera(
    55,
    window.innerWidth / window.innerHeight,
    0.1,
    6000
  );
  camera.position.set(35, 12, 35);
  STATE.camera = camera;

  const controls = new OrbitControls(camera, STATE.renderer!.domElement);
  controls.target.set(0, 2, 0);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.minDistance = 8;
  controls.maxDistance = 200;
  controls.maxPolarAngle = Math.PI * 0.495;
  controls.update();
  STATE.controls = controls;
}

/* ============================================================
   3. LIGHTS & SKY
   ============================================================ */

function initLightsAndSky(): void {
  const scene = STATE.scene!;
  const elevation = THREE.MathUtils.degToRad(SUN_ELEVATION);
  const azimuth = THREE.MathUtils.degToRad(SUN_AZIMUTH);
  const sunDir = new THREE.Vector3().setFromSphericalCoords(1, Math.PI / 2 - elevation, azimuth);
  STATE.sunDir = sunDir;

  const sky = new Sky();
  sky.scale.setScalar(4500);
  const u = sky.material.uniforms;
  u['turbidity'].value = 7;
  u['rayleigh'].value = 2.2;
  u['mieCoefficient'].value = 0.0045;
  u['mieDirectionalG'].value = 0.85;
  u['sunPosition'].value.copy(sunDir);
  scene.add(sky);

  const sun = new THREE.DirectionalLight(0xfff0d6, 2.6);
  sun.position.copy(sunDir).multiplyScalar(260);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const c = sun.shadow.camera;
  c.near = 120;
  c.far = 500;
  c.left = -45;
  c.right = 45;
  c.top = 45;
  c.bottom = -45;
  c.updateProjectionMatrix();
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.03;
  scene.add(sun);
  scene.add(sun.target);
  STATE.sun = sun;

  const hemi = new THREE.HemisphereLight(0xbfd8f2, 0x4a5d43, 0.55);
  scene.add(hemi);
}

/* ============================================================
   4. SHARED ASSETS (ALL MATERIALS & GEOMETRIES, CREATED ONCE)
   ============================================================ */

function createAssets(): void {
  const sunDir = STATE.sunDir!;

  STATE.oceanUniforms = {
    uTime: { value: 0 },
    uSunDir: { value: sunDir.clone() },
    uSunColor: { value: new THREE.Color(0xffeecf) },
    uDeepColor: { value: new THREE.Color(0x0a3a54) },
    uShallowColor: { value: new THREE.Color(0x2a8a94) },
    uSkyColor: { value: new THREE.Color(0xa9d2e8) },
    uFoamColor: { value: new THREE.Color(0xf2fbf8) },
    uFogColor: { value: new THREE.Color(FOG_COLOR) },
    uFogNear: { value: FOG_NEAR },
    uFogFar: { value: FOG_FAR },
  };

  STATE.assets = {
    islandMat: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0 }),
    rockMat: new THREE.MeshStandardMaterial({ color: 0x8a877e, roughness: 0.95, metalness: 0 }),
    rockGeo: new THREE.DodecahedronGeometry(1, 0),
    trunkMat: new THREE.MeshStandardMaterial({ color: 0x7a5a3a, roughness: 0.9, metalness: 0 }),
    trunkGeo: new THREE.CylinderGeometry(1, 1, 1, 7),
    leafMat: new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.85, metalness: 0 }),
    leafGeo: createFrondGeometry(),
    hullMat: new THREE.MeshStandardMaterial({ color: 0xf2f4f6, roughness: 0.5, metalness: 0.05 }),
    deckMat: new THREE.MeshStandardMaterial({ color: 0xb08954, roughness: 0.8, metalness: 0 }),
    trimMat: new THREE.MeshStandardMaterial({ color: 0x2a9d8f, roughness: 0.55, metalness: 0.1 }),
    cabinMat: new THREE.MeshStandardMaterial({ color: 0xf6f3ec, roughness: 0.6, metalness: 0 }),
    sailMat: new THREE.MeshStandardMaterial({ color: 0xf8f4e6, side: THREE.DoubleSide, roughness: 0.9, metalness: 0 }),
    mastMat: new THREE.MeshStandardMaterial({ color: 0x6b4a2f, roughness: 0.7, metalness: 0 }),
    flagMat: new THREE.MeshStandardMaterial({ color: 0xd64545, side: THREE.DoubleSide, roughness: 0.8, metalness: 0 }),
  };
}

/** Frond: tapered, drooping ribbon in the XZ plane, base at origin, extending +X. */
function createFrondGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(2.6, 0.55, 12, 1);
  geo.rotateX(-Math.PI / 2);
  geo.translate(1.3, 0, 0);
  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  const cBase = new THREE.Color(0x2f6b2f);
  const cTip = new THREE.Color(0x9cc24f);
  const tmp = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const u = THREE.MathUtils.clamp(x / 2.6, 0, 1);
    const z = pos.getZ(i) * (1 - u * 0.85);
    const y = -u * u * 1.05 + Math.abs(z) * 0.3;
    pos.setXYZ(i, x, y, z);
    tmp.copy(cBase).lerp(cTip, u);
    colors[i * 3] = tmp.r;
    colors[i * 3 + 1] = tmp.g;
    colors[i * 3 + 2] = tmp.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  return geo;
}

/* ============================================================
   5. OCEAN
   ============================================================ */

const WAVE_GLSL = buildWaveGLSL();

const OCEAN_VERT = /* glsl */ `
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

${WAVE_GLSL.height}
${WAVE_GLSL.shift}

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float t = uTime;
  float h = waveHeight(p, t);
  pos.xz += gerstnerShift(p, t);
  pos.y += h;
  float e = 0.35;
  float hx = waveHeight(p + vec2(e, 0.0), t);
  float hz = waveHeight(p + vec2(0.0, e), t);
  vec3 nrm = normalize(vec3(h - hx, e, h - hz));
  vWorldPos = (modelMatrix * vec4(pos, 1.0)).xyz;
  vNormalW = nrm;
  vCrest = clamp(h / ${fnum(WAVE_GLSL.maxAmp)} * 0.5 + 0.5, 0.0, 1.0);
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorldPos, 1.0);
}
`;

const OCEAN_FRAG = /* glsl */ `
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uFoamColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}
float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

void main() {
  vec3 N = normalize(vNormalW);
  vec2 rp = vWorldPos.xz;
  float rip1 = sin(dot(rp, vec2(0.83, 0.55)) * 2.6 + uTime * 1.9);
  float rip2 = sin(dot(rp, vec2(-0.47, 0.88)) * 3.4 - uTime * 2.4);
  N.xz += vec2(rip1, rip2) * 0.055;
  N = normalize(N);

  vec3 V = normalize(cameraPosition - vWorldPos);
  float dist = length(vWorldPos.xz);
  float shallow = smoothstep(30.0, 17.0, dist);
  vec3 col = mix(uDeepColor, uShallowColor, shallow * 0.8);

  float fres = pow(1.0 - max(dot(N, V), 0.0), 3.0);
  fres = mix(0.04, 1.0, fres);
  vec3 R = reflect(-V, N);
  vec3 skyRef = mix(uSkyColor, uSkyColor * 1.25, clamp(R.y * 1.6, 0.0, 1.0));
  col = mix(col, skyRef, clamp(fres, 0.0, 1.0) * 0.85);

  vec3 H = normalize(uSunDir + V);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 320.0) * 2.4 + pow(ndh, 48.0) * 0.22;
  col += uSunColor * spec;

  float n = vnoise(rp * 1.35 + vec2(uTime * 0.32, -uTime * 0.21));
  float crestFoam = smoothstep(0.74, 0.93, vCrest * 0.72 + n * 0.38);
  float shoreBand = smoothstep(19.0, 15.5, dist) * smoothstep(9.0, 12.5, dist);
  float pulse = 0.5 + 0.5 * sin(dist * 1.35 - uTime * 1.7);
  float shoreFoam = shoreBand * smoothstep(0.42, 0.8, pulse * 0.7 + n * 0.45);
  float foam = clamp(crestFoam + shoreFoam, 0.0, 1.0);
  col = mix(col, uFoamColor, foam * 0.9);

  float fogDist = length(cameraPosition - vWorldPos);
  float f = smoothstep(uFogNear, uFogFar, fogDist);
  col = mix(col, uFogColor, f);

  gl_FragColor = vec4(col, 1.0);
}
`;

function buildOcean(): void {
  const geo = new THREE.PlaneGeometry(400, 400, 256, 256);
  geo.rotateX(-Math.PI / 2);
  const mat = new THREE.ShaderMaterial({
    uniforms: STATE.oceanUniforms,
    vertexShader: OCEAN_VERT,
    fragmentShader: OCEAN_FRAG,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.frustumCulled = false;
  STATE.scene!.add(mesh);
  STATE.ocean = mesh;
}

/* ============================================================
   6. ISLAND
   ============================================================ */

function buildIsland(): void {
  const size = 90;
  const seg = 190;
  const geo = new THREE.PlaneGeometry(size, size, seg, seg);
  geo.rotateX(-Math.PI / 2);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    pos.setY(i, islandHeight(pos.getX(i), pos.getZ(i)));
  }
  geo.computeVertexNormals();
  const nrm = geo.attributes.normal;
  const colors = new Float32Array(pos.count * 3);
  const c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    islandColor(pos.getY(i), nrm.getY(i), pos.getX(i), pos.getZ(i), c);
    colors[i * 3] = c.r;
    colors[i * 3 + 1] = c.g;
    colors[i * 3 + 2] = c.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));

  const mesh = new THREE.Mesh(geo, STATE.assets.islandMat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  STATE.scene!.add(mesh);
  STATE.island = mesh;

  // scattered rocks
  for (let i = 0; i < 7; i++) {
    const a = rng() * Math.PI * 2;
    const r = 4 + rng() * 10;
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    const h = islandHeight(x, z);
    if (h < -0.5) continue;
    const rock = new THREE.Mesh(STATE.assets.rockGeo, STATE.assets.rockMat);
    const s = 0.35 + rng() * 0.9;
    rock.scale.set(s, s * (0.6 + rng() * 0.5), s);
    rock.position.set(x, h + s * 0.15, z);
    rock.rotation.set(rng() * 3, rng() * 3, rng() * 3);
    rock.castShadow = true;
    rock.receiveShadow = true;
    STATE.scene!.add(rock);
  }
}

/* ============================================================
   7. PALM TREES (LEAVES = ONE InstancedMesh, SWAYED PER FRAME)
   ============================================================ */

const _leafM = new THREE.Matrix4();
const _leafQ = new THREE.Quaternion();
const _leafE = new THREE.Euler();
const _leafS = new THREE.Vector3(1, 1, 1);

function findPalmSpots(): { x: number; z: number; h: number; angle: number }[] {
  const spots: { x: number; z: number; h: number; angle: number }[] = [];
  let tries = 0;
  let minH = 1.8;
  let maxH = 7.5;
  while (spots.length < 6 && tries < 2000) {
    tries++;
    if (tries % 400 === 0) {
      minH = Math.max(0.8, minH - 0.5);
      maxH = Math.min(9, maxH + 0.5);
    }
    const a = rng() * Math.PI * 2;
    const r = 3 + rng() * 9;
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    const h = islandHeight(x, z);
    if (h < minH || h > maxH) continue;
    const slope =
      Math.abs(islandHeight(x + 0.6, z) - h) + Math.abs(islandHeight(x, z + 0.6) - h);
    if (slope > 1.1) continue;
    if (spots.some((p) => Math.hypot(p.x - x, p.z - z) < 4)) continue;
    spots.push({ x, z, h, angle: a });
  }
  return spots;
}

/** Builds one curved, tapered trunk; returns the crown position. */
function buildPalm(px: number, pz: number, baseH: number, leanAngle: number): THREE.Vector3 {
  const H = 5 + rng() * 2;
  const lean = 0.16 + rng() * 0.24;
  const dx = Math.cos(leanAngle);
  const dz = Math.sin(leanAngle);
  const segs = 6;
  const curvePoint = (t: number): THREE.Vector3 =>
    new THREE.Vector3(px + dx * lean * H * t * t, baseH - 0.15 + H * t, pz + dz * lean * H * t * t);
  const up = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < segs; i++) {
    const t0 = i / segs;
    const t1 = (i + 1) / segs;
    const a = curvePoint(t0);
    const b = curvePoint(t1);
    const seg = new THREE.Mesh(STATE.assets.trunkGeo, STATE.assets.trunkMat);
    seg.position.copy(a).add(b).multiplyScalar(0.5);
    const dir = b.clone().sub(a);
    const len = dir.length();
    seg.quaternion.setFromUnitVectors(up, dir.normalize());
    const rad = 0.19 * (1 - 0.45 * t0);
    seg.scale.set(rad, len * 1.08, rad);
    seg.castShadow = true;
    seg.receiveShadow = true;
    STATE.scene!.add(seg);
  }
  return curvePoint(1);
}

function buildPalms(): void {
  const spots = findPalmSpots();
  const frondsPerPalm = 7;
  const mesh = new THREE.InstancedMesh(
    STATE.assets.leafGeo,
    STATE.assets.leafMat,
    spots.length * frondsPerPalm
  );
  mesh.castShadow = true;
  mesh.frustumCulled = false;
  let idx = 0;
  for (const s of spots) {
    const top = buildPalm(s.x, s.z, s.h, s.angle + 0.6);
    for (let f = 0; f < frondsPerPalm; f++) {
      const yaw = (f / frondsPerPalm) * Math.PI * 2 + s.angle * 0.35;
      const tilt = -0.15 + (((f * 2.399) % 1) + 1) % 1 * 0.8;
      STATE.leafData.push({ top, yaw, tilt, phase: idx * 1.37 });
      idx++;
    }
  }
  STATE.leaves = mesh;
  STATE.scene!.add(mesh);
  updateLeaves(0);
}

function updateLeaves(t: number): void {
  const leaves = STATE.leaves;
  if (!leaves) return;
  for (let i = 0; i < STATE.leafData.length; i++) {
    const d = STATE.leafData[i];
    const sway = Math.sin(t * 1.4 + d.phase) * 0.07 + Math.sin(t * 2.3 + d.phase * 1.7) * 0.03;
    _leafE.set(Math.sin(t * 1.1 + d.phase) * 0.04, d.yaw, d.tilt + sway, 'YXZ');
    _leafQ.setFromEuler(_leafE);
    _leafM.compose(d.top, _leafQ, _leafS);
    leaves.setMatrixAt(i, _leafM);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

/* ============================================================
   8. BOAT
   ============================================================ */

function createHullGeometry(): THREE.BufferGeometry {
  const L = 4.2;
  const B = 1.7;
  const D = 0.85;
  const MT = 18;
  const MA = 12;
  const sheer = (t: number) => 0.14 + 0.26 * Math.pow(Math.abs(2 * t - 1), 2.4);
  const depth = (t: number) => D * (0.6 + 0.4 * Math.sin(Math.PI * Math.min(1, 0.15 + t * 0.95)));
  const rise = (t: number) => 0.28 * Math.pow(Math.max(0, (t - 0.62) / 0.38), 2.0);
  const halfW = (t: number) => {
    const x = 2 * t - 1;
    const w = Math.pow(Math.max(1e-4, 1 - x * x), 0.62);
    return (B / 2) * THREE.MathUtils.lerp(0.9, w, THREE.MathUtils.smoothstep(t, 0.0, 0.22));
  };
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= MT; i++) {
    const t = i / MT;
    const z = (t - 0.5) * L;
    const y0 = sheer(t) + rise(t);
    const d = depth(t);
    const w = halfW(t);
    for (let j = 0; j <= MA; j++) {
      const a = (j / MA) * Math.PI;
      const x = w * Math.cos(a);
      let y = y0 - d * Math.sin(a);
      y = Math.min(y, -0.25);
      positions.push(x, y, z);
      uvs.push(t * 4, j / MA);
    }
  }
  const row = MA + 1;
  for (let i = 0; i < MT; i++) {
    for (let j = 0; j < MA; j++) {
      const a = i * row + j;
      const b = a + row;
      indices.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  // transom cap (stern)
  const transomCenter = positions.length / 3;
  positions.push(0, sheer(0) + rise(0) - depth(0) * 0.4, -L / 2);
  uvs.push(0, 0.5);
  for (let j = 0; j < MA; j++) {
    indices.push(transomCenter, j + 1, j);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function createDeckGeometry(): THREE.BufferGeometry {
  const L = 4.2;
  const B = 1.7;
  const MT = 18;
  const sheer = (t: number) => 0.14 + 0.26 * Math.pow(Math.abs(2 * t - 1), 2.4);
  const halfW = (t: number) => {
    const x = 2 * t - 1;
    const w = Math.pow(Math.max(1e-4, 1 - x * x), 0.62);
    return (B / 2) * THREE.MathUtils.lerp(0.9, w, THREE.MathUtils.smoothstep(t, 0.0, 0.22));
  };
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= MT; i++) {
    const t = i / MT;
    const z = (t - 0.5) * L;
    const w = halfW(t) * 0.94;
    const y = sheer(t) + 0.03;
    positions.push(-w, y, z, w, y, z);
    uvs.push(0, t * 4, 1, t * 4);
  }
  for (let i = 0; i < MT; i++) {
    const a = i * 2;
    indices.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function createSailGeometry(points: [number, number][], bulge: number): THREE.BufferGeometry {
  const shape = new THREE.Shape();
  shape.moveTo(points[0][0], points[0][1]);
  for (let i = 1; i < points.length; i++) shape.lineTo(points[i][0], points[i][1]);
  const geo = new THREE.ShapeGeometry(shape, 8);
  const pos = geo.attributes.position;
  const maxX = Math.max(...points.map((p) => p[0]));
  const maxY = Math.max(...points.map((p) => p[1]));
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const u = THREE.MathUtils.clamp(x / maxX, 0, 1);
    const v = THREE.MathUtils.clamp(y / maxY, 0, 1);
    pos.setZ(i, Math.sin(Math.PI * u) * Math.sin(Math.PI * v) * bulge);
  }
  geo.computeVertexNormals();
  return geo;
}

function buildBoat(): void {
  const A = STATE.assets;
  const boat = new THREE.Group();
  boat.rotation.order = 'YXZ';

  const hull = new THREE.Mesh(createHullGeometry(), A.hullMat);
  hull.castShadow = true;
  hull.receiveShadow = true;
  boat.add(hull);

  const deck = new THREE.Mesh(createDeckGeometry(), A.deckMat);
  deck.receiveShadow = true;
  boat.add(deck);

  const stripe = new THREE.Mesh(new THREE.BoxGeometry(1.74, 0.1, 3.6), A.trimMat);
  stripe.position.set(0, 0.28, -0.1);
  stripe.castShadow = true;
  boat.add(stripe);

  const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.5, 1.5), A.cabinMat);
  cabin.position.set(0, 0.42, -0.55);
  cabin.castShadow = true;
  cabin.receiveShadow = true;
  boat.add(cabin);

  const roof = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.09, 1.68), A.trimMat);
  roof.position.set(0, 0.71, -0.55);
  roof.castShadow = true;
  boat.add(roof);

  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.065, 3.1, 8), A.mastMat);
  mast.position.set(0, 1.7, 0.55);
  mast.castShadow = true;
  boat.add(mast);

  const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.6, 6), A.mastMat);
  boom.rotation.x = Math.PI / 2;
  boom.position.set(0, 1.02, -0.28);
  boom.castShadow = true;
  boat.add(boom);

  const mainGeo = createSailGeometry(
    [
      [0, 0],
      [0, 2.0],
      [1.55, 0.1],
    ],
    0.16
  );
  mainGeo.rotateY(Math.PI / 2);
  const main = new THREE.Mesh(mainGeo, A.sailMat);
  main.position.set(0, 1.02, 0.52);
  main.castShadow = true;
  boat.add(main);

  const jibGeo = createSailGeometry(
    [
      [0, 0],
      [0, 2.05],
      [1.35, -0.5],
    ],
    0.1
  );
  jibGeo.rotateY(-Math.PI / 2);
  const jib = new THREE.Mesh(jibGeo, A.sailMat);
  jib.position.set(0, 0.98, 0.48);
  jib.castShadow = true;
  boat.add(jib);

  const flagGeo = createSailGeometry(
    [
      [0, 0],
      [0.4, 0.05],
      [0, 0.16],
    ],
    0
  );
  flagGeo.rotateY(Math.PI / 2);
  const flag = new THREE.Mesh(flagGeo, A.flagMat);
  flag.position.set(0, 3.2, 0.55);
  boat.add(flag);

  boat.position.set(12, 0, 14);
  STATE.boatYaw = Math.atan2(-12, -14);
  boat.rotation.y = STATE.boatYaw;
  STATE.scene!.add(boat);
  STATE.boat = boat;
}

function updateBoat(t: number): void {
  const boat = STATE.boat;
  if (!boat) return;
  const bx = 12 + Math.sin(t * 0.05) * 1.1;
  const bz = 14 + Math.cos(t * 0.043) * 0.9;
  const h = waveHeightAt(bx, bz, t);
  boat.position.set(bx, h + 0.42, bz);

  const yaw = STATE.boatYaw;
  const fx = Math.sin(yaw);
  const fz = Math.cos(yaw);
  const rx = Math.cos(yaw);
  const rz = -Math.sin(yaw);
  const hF = waveHeightAt(bx + fx * 2.0, bz + fz * 2.0, t);
  const hB = waveHeightAt(bx - fx * 2.0, bz - fz * 2.0, t);
  const hR = waveHeightAt(bx + rx * 0.8, bz + rz * 0.8, t);
  const hL = waveHeightAt(bx - rx * 0.8, bz - rz * 0.8, t);

  boat.rotation.y = yaw;
  boat.rotation.x = Math.atan2(hB - hF, 4.0) + Math.sin(t * 0.9) * 0.02;
  boat.rotation.z = Math.atan2(hR - hL, 1.6) + Math.sin(t * 0.7 + 1.3) * 0.02;
}

/* ============================================================
   9. ANIMATION LOOP
   ============================================================ */

function animate(): void {
  const dt = Math.min(STATE.clock!.getDelta(), 0.05);
  STATE.waveTime += dt;
  STATE.oceanUniforms!['uTime'].value = STATE.waveTime;
  updateBoat(STATE.waveTime);
  updateLeaves(STATE.waveTime);
  STATE.controls!.update();
  STATE.renderer!.render(STATE.scene, STATE.camera);
  if (!STATE.ready) {
    STATE.ready = true;
    (window as any).__ready = true;
  }
}

/* ============================================================
   10. INTERACTION (RESIZE)
   ============================================================ */

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  STATE.camera!.aspect = w / h;
  STATE.camera!.updateProjectionMatrix();
  STATE.renderer!.setSize(w, h);
}

/* ============================================================
   11. INIT (RUNS LAST, AFTER ALL DEFINITIONS)
   ============================================================ */

function init(): void {
  initRenderer();
  initScene();
  initCameraAndControls();
  initLightsAndSky();
  createAssets();
  buildOcean();
  buildIsland();
  buildPalms();
  buildBoat();

  (window as any).__scene = STATE.scene;
  (window as any).__camera = STATE.camera;
  (window as any).__renderer = STATE.renderer;
  (window as any).__sun = STATE.sun;
  (window as any).__island = STATE.island;
  (window as any).__boat = STATE.boat;
  (window as any).__leaves = STATE.leaves;
  (window as any).__ocean = {
    heightAt: (x: number, z: number, t: number) => waveHeightAt(x, z, t),
    time: () => STATE.waveTime,
  };

  window.addEventListener('resize', onResize);
  STATE.clock = new THREE.Clock();
  STATE.renderer!.setAnimationLoop(animate);
}

init();
```