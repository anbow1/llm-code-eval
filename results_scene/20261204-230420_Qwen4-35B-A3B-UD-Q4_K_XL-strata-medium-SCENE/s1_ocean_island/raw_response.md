```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

/* =====================================================================
   Math / noise helpers
   ===================================================================== */

function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return (): number => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function clamp01(x: number): number {
  return x < 0 ? 0 : x > 1 ? 1 : x;
}

function smoothstep(a: number, b: number, x: number): number {
  const t = clamp01((x - a) / (b - a));
  return t * t * (3 - 2 * t);
}

function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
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
  return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}

function fbm(x: number, y: number): number {
  let sum = 0;
  let amp = 0.5;
  let f = 1;
  for (let i = 0; i < 4; i++) {
    sum += amp * vnoise(x * f, y * f);
    f *= 2.03;
    amp *= 0.5;
  }
  return sum;
}

/* =====================================================================
   Waves (shared by GLSL and JS)
   ===================================================================== */

interface WaveDef {
  dir: THREE.Vector2;
  amp: number;
  len: number;
  steep: number;
  k: number;
  om: number;
}

const GRAVITY = 9.81;

function mkWave(dx: number, dz: number, amp: number, len: number, steep: number): WaveDef {
  const l = Math.hypot(dx, dz);
  const k = (Math.PI * 2) / len;
  return {
    dir: new THREE.Vector2(dx / l, dz / l),
    amp,
    len,
    steep,
    k,
    om: Math.sqrt(GRAVITY * k),
  };
}

const WAVE_DEFS: WaveDef[] = [
  mkWave(1.0, 0.35, 0.34, 27.0, 0.55),
  mkWave(-0.72, 1.0, 0.23, 16.0, 0.5),
  mkWave(0.45, -1.0, 0.14, 11.0, 0.45),
  mkWave(1.0, -0.55, 0.085, 8.5, 0.4),
  mkWave(-0.9, -0.5, 0.05, 7.0, 0.35),
];

function waveHeightAt(x: number, z: number, t: number): number {
  let y = 0;
  for (const w of WAVE_DEFS) {
    y += w.amp * Math.sin(w.k * (w.dir.x * x + w.dir.y * z) - w.om * t);
  }
  return y;
}

/* =====================================================================
   Renderer / scene / camera
   ===================================================================== */

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.62;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const fogColor = new THREE.Color(0xb3cadf);
scene.fog = new THREE.Fog(fogColor, 95, 300);

const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.5, 9000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

/* =====================================================================
   Sun / sky / fill light
   ===================================================================== */

const sunDir = new THREE.Vector3(-0.655, 0.375, 0.655).normalize();

const sun = new THREE.DirectionalLight(0xffeed6, 3.0);
sun.position.copy(sunDir).multiplyScalar(110);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38;
sun.shadow.camera.right = 38;
sun.shadow.camera.top = 38;
sun.shadow.camera.bottom = -38;
sun.shadow.camera.near = 20;
sun.shadow.camera.far = 240;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.05;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbdd9f2, 0x3c5327, 0.55);
scene.add(hemi);

const sky = new Sky();
sky.scale.setScalar(5000);
const skyU = (sky.material as THREE.ShaderMaterial).uniforms;
skyU['turbidity'].value = 4.5;
skyU['rayleigh'].value = 2.0;
skyU['mieCoefficient'].value = 0.006;
skyU['mieDirectionalG'].value = 0.85;
(skyU['sunPosition'].value as THREE.Vector3).copy(sunDir).multiplyScalar(1000);
scene.add(sky);

/* =====================================================================
   Ocean
   ===================================================================== */

const NWAVE = WAVE_DEFS.length;

const WATER_VERT = `
#define NWAVES ${NWAVE}
uniform float uTime;
uniform vec2 uDir[NWAVES];
uniform vec4 uWave[NWAVES]; // x = amplitude, y = wave number, z = omega, w = steepness

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vHeight;

void main() {
  vec3 p = position;
  vec3 disp = vec3(0.0);
  vec3 tg = vec3(1.0, 0.0, 0.0);
  vec3 bm = vec3(0.0, 0.0, 1.0);

  for (int i = 0; i < NWAVES; i++) {
    vec4 wp = uWave[i];
    vec2 d = uDir[i];
    float a = wp.x;
    float k = wp.y;
    float om = wp.z;
    float q = wp.w;

    float f = k * dot(d, p.xz) - om * uTime;
    float s = sin(f);
    float c = cos(f);

    disp.x += q * a * d.x * c;
    disp.z += q * a * d.y * c;
    disp.y += a * s;

    tg.x += -q * a * k * d.x * d.x * s;
    tg.y += a * k * d.x * c;
    tg.z += -q * a * k * d.x * d.y * s;

    bm.x += -q * a * k * d.y * d.x * s;
    bm.y += a * k * d.y * c;
    bm.z += -q * a * k * d.y * d.y * s;
  }

  p += disp;

  vec4 world = modelMatrix * vec4(p, 1.0);
  vWorld = world.xyz;
  vNormalW = normalize(mat3(modelMatrix) * normalize(cross(bm, tg)));
  vHeight = disp.y;

  gl_Position = projectionMatrix * viewMatrix * world;
}
`;

const WATER_FRAG = `
uniform float uTime;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uFoam;
uniform vec3 uHorizon;
uniform vec3 uZenith;
uniform vec3 uSunColor;
uniform vec3 uSunDir;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vHeight;

float hash21(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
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

vec3 skyColor(vec3 dir) {
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 c = mix(uHorizon, uZenith, pow(h, 0.45));
  float cs = max(dot(dir, uSunDir), 0.0);
  c += uSunColor * pow(cs, 5.0) * 0.22;
  c += uSunColor * pow(cs, 250.0) * 2.5;
  return c;
}

void main() {
  vec3 toCam = cameraPosition - vWorld;
  float dist = length(toCam);
  vec3 V = toCam / max(dist, 0.0001);
  vec3 N = normalize(vNormalW);

  // fine ripple detail, faded with distance
  float detailFade = 1.0 - smoothstep(20.0, 130.0, dist);
  vec2 q = vWorld.xz;
  vec2 rip = vec2(0.0);
  rip += vec2(0.87, 0.50) * cos(dot(vec2(0.87, 0.50), q) * 1.9 - uTime * 2.3);
  rip += vec2(-0.40, 0.92) * cos(dot(vec2(-0.40, 0.92), q) * 3.2 + uTime * 2.9);
  rip += vec2(0.20, -0.98) * cos(dot(vec2(0.20, -0.98), q) * 5.1 - uTime * 4.1);
  N = normalize(N + vec3(-rip.x, 0.0, -rip.y) * 0.035 * detailFade);

  float ndv = max(dot(N, V), 0.0);
  float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);

  vec3 R = reflect(-V, N);
  R.y = abs(R.y);
  vec3 sky = skyColor(normalize(R));

  float dC = length(vWorld.xz);
  float shallowMix = 1.0 - smoothstep(13.0, 27.0, dC);
  vec3 water = mix(uDeep, uShallow, shallowMix * 0.85);
  water += uShallow * 0.45 * smoothstep(0.10, 0.70, vHeight) * (0.3 + 0.7 * shallowMix);

  vec3 col = mix(water, sky, fres);

  vec3 H = normalize(uSunDir + V);
  float nh = max(dot(N, H), 0.0);
  col += uSunColor * (pow(nh, 500.0) * 5.0 + pow(nh, 40.0) * 0.25);

  // foam: wave crests + shoreline band
  float crest = smoothstep(0.36, 0.72, vHeight);
  float ring = (1.0 - smoothstep(17.5, 23.0, dC)) * smoothstep(12.0, 16.0, dC);
  float bands = 0.5 + 0.5 * sin(dC * 1.7 - uTime * 1.6);
  float shore = ring * (0.35 + 0.65 * bands);
  float n1 = vnoise(q * 0.5 + vec2(uTime * 0.11, uTime * 0.06));
  float n2 = vnoise(q * 1.7 - vec2(uTime * 0.17, 0.0));
  float foam = clamp(crest * 0.85 + shore, 0.0, 1.0) * (0.35 + n1 * (0.5 + 0.7 * n2));
  foam = clamp(foam, 0.0, 1.0);
  col = mix(col, uFoam, foam * 0.85);

  // aerial perspective towards the horizon
  vec3 vh = vec3(vWorld.x - cameraPosition.x, 0.0, vWorld.z - cameraPosition.z);
  vh = normalize(vh + vec3(0.00001, 0.0, 0.00001));
  vec3 fogTarget = skyColor(normalize(vec3(vh.x, 0.03, vh.z)));
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, mix(fogTarget, uFogColor, 0.3), fogF);

  gl_FragColor = vec4(col, 1.0);

  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const waterUniforms: Record<string, THREE.IUniform> = {
  uTime: { value: 0 },
  uDir: { value: WAVE_DEFS.map((w) => w.dir.clone()) },
  uWave: { value: WAVE_DEFS.map((w) => new THREE.Vector4(w.amp, w.k, w.om, w.steep)) },
  uDeep: { value: new THREE.Color(0x0b3b4e) },
  uShallow: { value: new THREE.Color(0x3fa9a5) },
  uFoam: { value: new THREE.Color(0xeef5f7) },
  uHorizon: { value: new THREE.Color(0xbcd4e9) },
  uZenith: { value: new THREE.Color(0x2c66ad) },
  uSunColor: { value: new THREE.Color(0xffe9c4) },
  uSunDir: { value: sunDir.clone() },
  uFogColor: { value: fogColor.clone() },
  uFogNear: { value: 90 },
  uFogFar: { value: 280 },
};

const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);

const oceanMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: WATER_VERT,
  fragmentShader: WATER_FRAG,
  side: THREE.FrontSide,
});

const ocean = new THREE.Mesh(oceanGeo, oceanMat);
ocean.name = 'ocean';
scene.add(ocean);

/* =====================================================================
   Island
   ===================================================================== */

const ISLAND_R = 25;
const ISLAND_SIZE = 120;
const ISLAND_SEG = 180;

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const t = Math.max(0, 1 - r / ISLAND_R);
  const bump = t * t * (3 - 2 * t);
  const n = fbm(x * 0.055 + 31.7, z * 0.055 + 11.3);
  const detail = (fbm(x * 0.22 + 5.1, z * 0.22 + 9.7) - 0.5) * 1.6;
  let h = bump * (5.2 + 6.0 * n) - 3.4 * (1 - bump) + detail * bump;
  if (r > ISLAND_R) h -= Math.min(10, (r - ISLAND_R) * 0.18);
  return h;
}

const islandGroup = new THREE.Group();
islandGroup.name = 'islandGroup';
scene.add(islandGroup);

const islandGeo = new THREE.PlaneGeometry(ISLAND_SIZE, ISLAND_SIZE, ISLAND_SEG, ISLAND_SEG);
islandGeo.rotateX(-Math.PI / 2);
{
  const ip = islandGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < ip.count; i++) {
    ip.setY(i, islandHeight(ip.getX(i), ip.getZ(i)));
  }
  ip.needsUpdate = true;
  islandGeo.computeVertexNormals();

  const inrm = islandGeo.attributes.normal as THREE.BufferAttribute;
  const colors = new Float32Array(ip.count * 3);
  const cUnder = new THREE.Color(0x8e7c55);
  const cWet = new THREE.Color(0xc7b183);
  const cSand = new THREE.Color(0xe6d6a6);
  const cGrass = new THREE.Color(0x4e7c33);
  const cDry = new THREE.Color(0x8a9448);
  const cRock = new THREE.Color(0x767069);
  const tmp = new THREE.Color();

  for (let i = 0; i < ip.count; i++) {
    const x = ip.getX(i);
    const y = ip.getY(i);
    const z = ip.getZ(i);
    const ny = inrm.getY(i);
    const vn = fbm(x * 0.35 + 2.2, z * 0.35 + 7.7);

    if (y < 0.15) {
      tmp.copy(cUnder).lerp(cWet, smoothstep(-2.5, 0.15, y));
    } else {
      tmp.copy(cWet).lerp(cSand, smoothstep(0.15, 0.8, y));
      tmp.lerp(cGrass, smoothstep(0.9, 2.1, y));
      tmp.lerp(cDry, smoothstep(0.55, 0.85, vn) * 0.45 * smoothstep(1.2, 3.0, y));
    }
    tmp.lerp(cRock, smoothstep(0.8, 0.55, ny));

    const shade = 0.86 + 0.26 * vn;
    colors[i * 3 + 0] = tmp.r * shade;
    colors[i * 3 + 1] = tmp.g * shade;
    colors[i * 3 + 2] = tmp.b * shade;
  }
  islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
}

const islandMat = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0,
});
const islandMesh = new THREE.Mesh(islandGeo, islandMat);
islandMesh.name = 'island';
islandMesh.castShadow = true;
islandMesh.receiveShadow = true;
islandGroup.add(islandMesh);

/* ---------------------------------------------------------------------
   Rocks along the shore
   --------------------------------------------------------------------- */

const rng = mulberry32(20260607);
const rockMat = new THREE.MeshStandardMaterial({ color: 0x6e6862, roughness: 0.92, flatShading: true });
for (let i = 0; i < 14; i++) {
  const a = rng() * Math.PI * 2;
  const rad = 13 + rng() * 9;
  const x = Math.cos(a) * rad;
  const z = Math.sin(a) * rad;
  const y = islandHeight(x, z);
  if (y > 2.6) continue;
  const s = 0.45 + rng() * 1.25;
  const rock = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 1), rockMat);
  rock.position.set(x, y + s * 0.2, z);
  rock.rotation.set(rng() * 3.14, rng() * 3.14, rng() * 3.14);
  rock.scale.set(1, 0.65 + rng() * 0.45, 1);
  rock.castShadow = true;
  rock.receiveShadow = true;
  islandGroup.add(rock);
}

/* ---------------------------------------------------------------------
   Palm trees + one InstancedMesh for ALL leaves
   --------------------------------------------------------------------- */

interface Palm {
  x: number;
  z: number;
  y: number;
}

const palms: Palm[] = [];
for (let attempt = 0; attempt < 4000 && palms.length < 7; attempt++) {
  const ang = rng() * Math.PI * 2;
  const rad = 5 + rng() * 12;
  const x = Math.cos(ang) * rad;
  const z = Math.sin(ang) * rad;
  const y = islandHeight(x, z);
  if (y < 1.2 || y > 6.2) continue;
  let ok = true;
  for (const p of palms) {
    if (Math.hypot(p.x - x, p.z - z) < 4.2) {
      ok = false;
      break;
    }
  }
  if (ok) palms.push({ x, z, y });
}
while (palms.length < 5) {
  const i = palms.length;
  const ang = i * 2.1 + 0.6;
  const rad = 8 + i * 1.5;
  const x = Math.cos(ang) * rad;
  const z = Math.sin(ang) * rad;
  palms.push({ x, z, y: Math.max(1.2, islandHeight(x, z)) });
}

const trunkMat = new THREE.MeshStandardMaterial({ color: 0x8a6a45, roughness: 0.95 });

function makeTrunk(base: THREE.Vector3, height: number, lean: number, leanDir: number): THREE.CatmullRomCurve3 {
  const pts: THREE.Vector3[] = [];
  const N = 6;
  for (let i = 0; i <= N; i++) {
    const s = i / N;
    pts.push(
      new THREE.Vector3(
        base.x + Math.cos(leanDir) * lean * s * s,
        base.y - 0.25 + height * s,
        base.z + Math.sin(leanDir) * lean * s * s
      )
    );
  }
  return new THREE.CatmullRomCurve3(pts);
}

function taperTube(geo: THREE.TubeGeometry, curve: THREE.CatmullRomCurve3, tubular: number, radial: number): void {
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const per = radial + 1;
  for (let i = 0; i <= tubular; i++) {
    const s = i / tubular;
    const c = curve.getPoint(s);
    const sc = 1.5 - 0.62 * s;
    for (let j = 0; j < per; j++) {
      const idx = i * per + j;
      pos.setXYZ(
        idx,
        c.x + (pos.getX(idx) - c.x) * sc,
        c.y + (pos.getY(idx) - c.y) * sc,
        c.z + (pos.getZ(idx) - c.z) * sc
      );
    }
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
}

interface LeafData {
  pos: THREE.Vector3;
  yaw: number;
  lift: number;
  roll: number;
  phase: number;
  scale: number;
}

function makeLeafGeometry(): THREE.BufferGeometry {
  const L = 2.6;
  const W = 0.7;
  const geo = new THREE.PlaneGeometry(L, W, 12, 3);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const u = clamp01((x + L * 0.5) / L);
    const width = 0.06 + 0.34 * Math.sin(Math.PI * (0.12 + 0.86 * u));
    const v = y / (W * 0.5);
    const nx = u * L;
    const nz = v * width;
    const ny = -1.15 * u * u + Math.abs(nz) * 0.35 + 0.14 * Math.sin(Math.PI * u);
    pos.setXYZ(i, nx, ny, nz);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

const LEAVES_PER_PALM = 7;
const leafGeo = makeLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.75,
  metalness: 0.0,
  side: THREE.DoubleSide,
});
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, palms.length * LEAVES_PER_PALM);
leaves.castShadow = true;
leaves.receiveShadow = false;
leaves.frustumCulled = false;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.name = 'palmLeaves';

const leafData: LeafData[] = [];
const leafTints = [0x3f7a2c, 0x4f8c33, 0x63993a, 0x356b28, 0x588f36];
let leafIndex = 0;

for (const p of palms) {
  const height = 3.6 + rng() * 1.7;
  const lean = 0.5 + rng() * 1.0;
  const leanDir = rng() * Math.PI * 2;
  const curve = makeTrunk(new THREE.Vector3(p.x, p.y, p.z), height, lean, leanDir);
  const tubular = 16;
  const radial = 7;
  const trunkGeo = new THREE.TubeGeometry(curve, tubular, 0.17, radial, false);
  taperTube(trunkGeo, curve, tubular, radial);
  const trunk = new THREE.Mesh(trunkGeo, trunkMat);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  islandGroup.add(trunk);

  const crown = curve.getPoint(1);
  for (let j = 0; j < LEAVES_PER_PALM; j++) {
    leafData.push({
      pos: new THREE.Vector3(crown.x, crown.y - 0.04 - rng() * 0.12, crown.z),
      yaw: (j / LEAVES_PER_PALM) * Math.PI * 2 + rng() * 0.5,
      lift: 0.34 + rng() * 0.4,
      roll: (rng() - 0.5) * 0.55,
      phase: rng() * Math.PI * 2,
      scale: 0.85 + rng() * 0.4,
    });
    leaves.setColorAt(leafIndex, new THREE.Color(leafTints[Math.floor(rng() * leafTints.length) % leafTints.length]));
    leafIndex++;
  }
}
if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
islandGroup.add(leaves);

const dummy = new THREE.Object3D();

function updateLeaves(t: number): void {
  const gust = 0.6 + 0.4 * Math.sin(t * 0.31) + 0.15 * Math.sin(t * 0.83 + 1.7);
  for (let i = 0; i < leafData.length; i++) {
    const d = leafData[i];
    const sway =
      Math.sin(t * 1.6 + d.phase) * 0.09 * gust + Math.sin(t * 3.1 + d.phase * 1.7) * 0.035 * gust;
    dummy.position.copy(d.pos);
    dummy.rotation.set(d.roll + sway * 0.7, d.yaw, d.lift + sway);
    dummy.scale.setScalar(d.scale);
    dummy.updateMatrix();
    leaves.setMatrixAt(i, dummy.matrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

updateLeaves(0);

/* =====================================================================
   Boat
   ===================================================================== */

interface HullStation {
  x: number;
  w: number;
  top: number;
  bottom: number;
}

const HULL_STATIONS: HullStation[] = [
  { x: -2.0, w: 0.58, top: 0.3, bottom: -0.24 },
  { x: -1.45, w: 0.76, top: 0.26, bottom: -0.44 },
  { x: -0.5, w: 0.85, top: 0.22, bottom: -0.56 },
  { x: 0.6, w: 0.78, top: 0.22, bottom: -0.5 },
  { x: 1.5, w: 0.48, top: 0.27, bottom: -0.3 },
  { x: 2.1, w: 0.1, top: 0.44, bottom: 0.02 },
];
const HULL_PROFILE = 7;

function hullPoint(s: HullStation, j: number): THREE.Vector3 {
  const span = s.top - s.bottom;
  const ys = [
    s.top,
    s.top - span * 0.4,
    s.bottom + span * 0.14,
    s.bottom,
    s.bottom + span * 0.14,
    s.top - span * 0.4,
    s.top,
  ];
  const zs = [-s.w, -s.w * 0.95, -s.w * 0.62, 0, s.w * 0.62, s.w * 0.95, s.w];
  return new THREE.Vector3(s.x, ys[j], zs[j]);
}

function buildHullGeometry(): THREE.BufferGeometry {
  const pos: number[] = [];
  const idx: number[] = [];
  const n = HULL_STATIONS.length;
  for (const s of HULL_STATIONS) {
    for (let j = 0; j < HULL_PROFILE; j++) {
      const p = hullPoint(s, j);
      pos.push(p.x, p.y, p.z);
    }
  }
  for (let i = 0; i < n - 1; i++) {
    for (let j = 0; j < HULL_PROFILE - 1; j++) {
      const a = i * HULL_PROFILE + j;
      const b = (i + 1) * HULL_PROFILE + j;
      const c = (i + 1) * HULL_PROFILE + j + 1;
      const d = i * HULL_PROFILE + j + 1;
      idx.push(a, b, c, a, c, d);
    }
  }
  const stern = 0;
  for (let j = 1; j < HULL_PROFILE - 1; j++) idx.push(stern, stern + j, stern + j + 1);
  const bow = (n - 1) * HULL_PROFILE;
  for (let j = 1; j < HULL_PROFILE - 1; j++) idx.push(bow, bow + j + 1, bow + j);

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

function buildDeckGeometry(): THREE.BufferGeometry {
  const pos: number[] = [];
  const idx: number[] = [];
  const n = HULL_STATIONS.length;
  for (const s of HULL_STATIONS) {
    const y = s.top - 0.06;
    const w = s.w * 0.9;
    pos.push(s.x, y, -w, s.x, y, w);
  }
  for (let i = 0; i < n - 1; i++) {
    const a = i * 2;
    const b = i * 2 + 1;
    const c = (i + 1) * 2 + 1;
    const d = (i + 1) * 2;
    idx.push(a, b, c, a, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

function makeSail(
  tack: THREE.Vector3,
  head: THREE.Vector3,
  clew: THREE.Vector3,
  billow: number,
  seg = 10
): THREE.BufferGeometry {
  const lu = new THREE.Vector3().subVectors(head, tack);
  const lv = new THREE.Vector3().subVectors(clew, tack);
  const nrm = new THREE.Vector3().crossVectors(lu, lv).normalize();
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  const p = new THREE.Vector3();
  for (let i = 0; i <= seg; i++) {
    const u = i / seg;
    for (let j = 0; j <= seg; j++) {
      const v = j / seg;
      p.copy(tack).addScaledVector(lu, u).addScaledVector(lv, v);
      p.addScaledVector(nrm, billow * Math.sin(Math.PI * u) * (1 - v * v));
      positions.push(p.x, p.y, p.z);
      uvs.push(u, v);
    }
  }
  for (let i = 0; i < seg; i++) {
    for (let j = 0; j < seg; j++) {
      const a = i * (seg + 1) + j;
      const b = a + 1;
      const c = (i + 1) * (seg + 1) + j + 1;
      const d = (i + 1) * (seg + 1) + j;
      indices.push(a, b, c, a, c, d);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

const boat = new THREE.Group();
boat.name = 'boat';
boat.rotation.order = 'YXZ';
scene.add(boat);

{
  const hullMat = new THREE.MeshStandardMaterial({ color: 0xedefea, roughness: 0.4, metalness: 0.05 });
  const deckMat = new THREE.MeshStandardMaterial({ color: 0xb08048, roughness: 0.75 });
  const cabinMat = new THREE.MeshStandardMaterial({ color: 0xf3f1e9, roughness: 0.5 });
  const woodMat = new THREE.MeshStandardMaterial({ color: 0x8a6b45, roughness: 0.8 });
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x24404b, roughness: 0.35, metalness: 0.4 });
  const sailMat = new THREE.MeshStandardMaterial({
    color: 0xf6f1e4,
    roughness: 0.85,
    metalness: 0.0,
    side: THREE.DoubleSide,
  });

  const hull = new THREE.Mesh(buildHullGeometry(), hullMat);
  boat.add(hull);

  const deck = new THREE.Mesh(buildDeckGeometry(), deckMat);
  boat.add(deck);

  const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.5, 0.86), cabinMat);
  cabin.position.set(-0.45, 0.47, 0);
  boat.add(cabin);

  const windows = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.16, 0.9), darkMat);
  windows.position.set(-0.45, 0.55, 0);
  boat.add(windows);

  const roof = new THREE.Mesh(new THREE.BoxGeometry(1.28, 0.06, 0.98), darkMat);
  roof.position.set(-0.45, 0.75, 0);
  boat.add(roof);

  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.065, 3.3, 10), woodMat);
  mast.position.set(0.33, 1.9, 0);
  boat.add(mast);

  const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.9, 8), woodMat);
  boom.position.set(-0.62, 0.66, 0);
  boom.rotation.z = Math.PI / 2;
  boat.add(boom);

  const mainSail = new THREE.Mesh(
    makeSail(new THREE.Vector3(0.3, 0.68, 0), new THREE.Vector3(0.3, 3.45, 0), new THREE.Vector3(-1.5, 0.68, 0), 0.36),
    sailMat
  );
  boat.add(mainSail);

  const jib = new THREE.Mesh(
    makeSail(new THREE.Vector3(1.85, 0.44, 0), new THREE.Vector3(0.42, 3.2, 0), new THREE.Vector3(1.0, 0.62, 0), 0.26),
    sailMat
  );
  boat.add(jib);

  boat.traverse((o) => {
    if (o instanceof THREE.Mesh) {
      o.castShadow = true;
      o.receiveShadow = true;
    }
  });
}

const BOAT_BASE = new THREE.Vector2(12, 14);
const BOAT_YAW = 0.72;
const BOAT_OFFSET = 0.06;
let boatPitch = 0;
let boatRoll = 0;

function updateBoat(t: number, dt: number): void {
  const px = BOAT_BASE.x + Math.sin(t * 0.045) * 0.7;
  const pz = BOAT_BASE.y + Math.cos(t * 0.037) * 0.6;
  const yaw = BOAT_YAW + Math.sin(t * 0.06) * 0.14;

  boat.position.set(px, waveHeightAt(px, pz, t) + BOAT_OFFSET, pz);

  const fx = Math.cos(yaw);
  const fz = -Math.sin(yaw);
  const sx = -fz;
  const sz = fx;

  const L = 1.7;
  const B = 0.78;
  const hF = waveHeightAt(px + fx * L, pz + fz * L, t);
  const hB = waveHeightAt(px - fx * L, pz - fz * L, t);
  const hS = waveHeightAt(px + sx * B, pz + sz * B, t);
  const hN = waveHeightAt(px - sx * B, pz - sz * B, t);

  const targetPitch = Math.atan2(hF - hB, 2 * L) * 0.85;
  const targetRoll = -Math.atan2(hS - hN, 2 * B) * 0.85;

  const k = 1 - Math.exp(-dt * 5);
  boatPitch += (targetPitch - boatPitch) * k;
  boatRoll += (targetRoll - boatRoll) * k;

  boat.rotation.set(boatRoll, yaw, boatPitch);
}

updateBoat(0, 0.016);

/* =====================================================================
   Public API for tests
   ===================================================================== */

let waveTime = 0;

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sun = sun;
(window as any).__island = islandGroup;
(window as any).__boat = boat;
(window as any).__leaves = leaves;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => waveHeightAt(x, z, t),
  time: (): number => waveTime,
};

/* =====================================================================
   Resize + loop
   ===================================================================== */

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}
window.addEventListener('resize', onResize);

const clock = new THREE.Clock();
let ready = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  waterUniforms['uTime'].value = waveTime;

  updateBoat(waveTime, dt);
  updateLeaves(waveTime);

  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```