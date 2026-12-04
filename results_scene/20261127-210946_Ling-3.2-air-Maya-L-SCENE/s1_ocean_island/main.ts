```ts
/* ============================================================================
 *  Tropical cove — boat, island & ocean
 *  Requires the following import map in the hosting page:
 *
 *    <script type="importmap">
 *    {
 *      "imports": {
 *        "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
 *        "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
 *      }
 *    }
 *    </script>
 * ==========================================================================*/

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

/* ============================== Configuration ============================ */

interface WaveDef { dirX: number; dirZ: number; amp: number; wavelength: number; omega: number; q: number; k: number; }

const GRAVITY = 9.81;

function makeWave(dirX: number, dirZ: number, amp: number, wavelength: number, q: number): WaveDef {
  const len = Math.hypot(dirX, dirZ);
  const dx = dirX / len, dz = dirZ / len;
  const k = (Math.PI * 2) / wavelength;
  return { dirX: dx, dirZ: dz, amp, wavelength, k, omega: Math.sqrt(GRAVITY * k), q };
}

// Four directional Gerstner waves: open-sea swell plus two chop bands.
const WAVES: WaveDef[] = [
  makeWave(0.96, 0.28, 0.55, 62.0, 0.16),
  makeWave(-0.57, 0.82, 0.34, 33.0, 0.13),
  makeWave(0.31, -0.95, 0.21, 18.5, 0.10),
  makeWave(-0.62, -0.78, 0.12, 9.5, 0.07),
];
const MAX_AMP = WAVES.reduce((s, w) => s + w.amp, 0);

// Island shape constants (mirrored in the water shader for shore foam).
const ISLAND = {
  R: 20,          // base waterline radius
  h1: 6.2, p1: 1.5,   // cone peak + exponent
  h2: 3.6, r2: 7.5,   // off-centre hill bump
  n1: 0.16, f1: 3, a1: 1.3, // angular contour harmonics
  n2: 0.10, f2: 7, a2: 4.1,
  n3: 0.06, f3: 11, a3: 2.2,
  sink: 0.22,     // underwater slope
};

const SUN_ELEVATION = 34;
const SUN_AZIMUTH = 135;

const BOAT_BASE = new THREE.Vector3(12, 0, 14);
const BOAT_YAW = 0.55;

/* ================================ Helpers ================================ */

function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

function valueNoise(x: number, y: number): number {
  const ix = Math.floor(x), iy = Math.floor(y);
  const fx = x - ix, fy = y - iy;
  const ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy);
  const a = hash2(ix, iy), b = hash2(ix + 1, iy), c = hash2(ix, iy + 1), d = hash2(ix + 1, iy + 1);
  return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy;
}

function sstep(x: number, e0: number, e1: number): number {
  const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return t * t * (3 - 2 * t);
}

function lerp(a: number, b: number, t: number): number { return a + (b - a) * t; }

/* ======================= Renderer / Scene / Camera ======================= */

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.62;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const HORIZON = new THREE.Color(0xd6e9f2);
scene.fog = new THREE.Fog(HORIZON.getHex(), 130, 430);

const camera = new THREE.PerspectiveCamera(48, window.innerWidth / window.innerHeight, 0.1, 4000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

/* ======================= Sky, sun, lights, environment =================== */

const sky = new Sky();
sky.scale.setScalar(2000);
const skyU = sky.material.uniforms;
skyU.turbidity.value = 7;
skyU.rayleigh.value = 1.6;
skyU.mieCoefficient.value = 0.004;
skyU.mieDirectionalG.value = 0.85;

const sunDir = new THREE.Vector3().setFromSphericalCoords(
  1,
  THREE.MathUtils.degToRad(90 - SUN_ELEVATION),
  THREE.MathUtils.degToRad(SUN_AZIMUTH)
);
skyU.sunPosition.value.copy(sunDir);

// Image-based ambient from the sky itself (temporarily scaled inside the
// PMREM camera's near/far range, then re-scaled for the main scene).
{
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  sky.scale.setScalar(50);
  envScene.add(sky);
  const rt = pmrem.fromScene(envScene);
  scene.environment = rt.texture;
  pmrem.dispose();
  sky.scale.setScalar(2000);
  scene.add(sky);
}

const sunLight = new THREE.DirectionalLight(0xfff2dd, 2.6);
sunLight.position.copy(sunDir).multiplyScalar(90);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -38;
sunLight.shadow.camera.right = 38;
sunLight.shadow.camera.top = 38;
sunLight.shadow.camera.bottom = -38;
sunLight.shadow.camera.near = 30;
sunLight.shadow.camera.far = 170;
sunLight.shadow.bias = -0.0003;
sunLight.shadow.normalBias = 0.05;
sunLight.shadow.radius = 4;
scene.add(sunLight);
scene.add(sunLight.target);

const hemi = new THREE.HemisphereLight(0xbfd9ea, 0x51665a, 0.5);
scene.add(hemi);

/* =============================== The ocean =============================== */

// Wave section injected into the vertex shader (unrolled Gerstner waves).
function waveGLSL(): string {
  const f = (n: number) => n.toFixed(6);
  return WAVES.map(w => `
  {
    vec2 D = vec2(${f(w.dirX)}, ${f(w.dirZ)});
    float A = ${f(w.amp)};
    float W = ${f(w.k)};
    float O = ${f(w.omega)};
    float Q = ${f(w.q)};
    float fr = W * dot(D, p) + O * t;
    float s = sin(fr);
    float c = cos(fr);
    float wa = W * A;
    y  += A * s;
    px += Q * A * D.x * c;
    pz += Q * A * D.y * c;
    Tx -= Q * wa * D.x * D.x * s;
    Ty += wa * D.x * c;
    Tz -= Q * wa * D.x * D.y * s;
    Bx -= Q * wa * D.x * D.y * s;
    By += wa * D.y * c;
    Bz -= Q * wa * D.y * D.y * s;
  }`).join('\n');
}

const waterUniforms = THREE.UniformsUtils.merge([
  THREE.UniformsLib.fog,
  {
    uTime: { value: 0 },
    uDeepColor: { value: new THREE.Color(0x06394f).convertSRGBToLinear() },
    uShallowColor: { value: new THREE.Color(0x2fa39b).convertSRGBToLinear() },
    uSkyHorizon: { value: new THREE.Color(0xcfe6f2).convertSRGBToLinear() },
    uSkyZenith: { value: new THREE.Color(0x3f7fc4).convertSRGBToLinear() },
    uSunColor: { value: new THREE.Color(0xffe9c4).convertSRGBToLinear().multiplyScalar(1.4) },
    uSunDir: { value: sunDir.clone() },
  },
]);

const waterVert = /* glsl */`
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;
#include <fog_pars_vertex>
void main() {
  vec2 p = position.xz;
  float t = uTime;
  float y = 0.0; float px = 0.0; float pz = 0.0;
  float Tx = 1.0; float Ty = 0.0; float Tz = 0.0;
  float Bx = 0.0; float By = 0.0; float Bz = 1.0;
  ${waveGLSL()}
  vec3 nrm = normalize(cross(vec3(Bx, By, Bz), vec3(Tx, Ty, Tz)));
  if (nrm.y < 0.0) nrm = -nrm;
  vec3 displaced = vec3(position.x + px, y, position.z + pz);
  vWorldPos = displaced;
  vNormalW = nrm;
  vCrest = y / ${MAX_AMP.toFixed(4)};
  vec4 mvPosition = modelViewMatrix * vec4(displaced, 1.0);
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}`;

const waterFrag = /* glsl */`
uniform float uTime;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyHorizon;
uniform vec3 uSkyZenith;
uniform vec3 uSunColor;
uniform vec3 uSunDir;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;
#include <fog_pars_fragment>

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}
float vnoise(vec2 p) {
  vec2 i = floor(p); vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

// Waterline radius of the island for the same angle — must match islandHeight().
float waterlineRadius(float ang) {
  return ${ISLAND.R.toFixed(3)} * (
    1.0
    + ${ISLAND.n1.toFixed(3)} * sin(${ISLAND.f1.toFixed(1)} * ang + ${ISLAND.a1.toFixed(1)})
    + ${ISLAND.n2.toFixed(3)} * sin(${ISLAND.f2.toFixed(1)} * ang + ${ISLAND.a2.toFixed(1)})
    + ${ISLAND.n3.toFixed(3)} * sin(${ISLAND.f3.toFixed(1)} * ang + ${ISLAND.a3.toFixed(1)})
  );
}

void main() {
  vec3 N = normalize(vNormalW);

  // fine ripple detail on the normals
  float r1 = vnoise(vWorldPos.xz * 0.9 + vec2(uTime * 0.45, uTime * 0.12));
  float r2 = vnoise(vWorldPos.xz * 2.4 - vec2(uTime * 0.30, uTime * 0.55));
  N = normalize(N + vec3((r1 - 0.5) * 0.38, 0.0, (r2 - 0.5) * 0.38));

  vec3 V = normalize(cameraPosition - vWorldPos);
  float ndv = max(dot(N, V), 0.0);
  float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);

  // distance from the island shoreline
  float ang = atan(vWorldPos.z, vWorldPos.x) * 0.15915494 + 0.5;
  float shore = length(vWorldPos.xz) - waterlineRadius(ang * 6.2831853 - 3.14159265);

  float depthT = smoothstep(0.0, 9.0, shore);
  float hN = clamp(vCrest * 0.5 + 0.5, 0.0, 1.0);
  vec3 waterCol = mix(uShallowColor, uDeepColor, clamp(depthT * 0.85 + hN * 0.35, 0.0, 1.0));

  // sky reflection
  vec3 R = reflect(-V, N);
  R.y = abs(R.y);
  vec3 skyRef = mix(uSkyHorizon, uSkyZenith, pow(clamp(R.y, 0.0, 1.0), 0.55));
  vec3 col = mix(waterCol, skyRef, clamp(fres, 0.0, 1.0));

  // sun specular + broad sheen
  vec3 H = normalize(V + uSunDir);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 720.0);
  float sheen = pow(ndh, 40.0);
  col += uSunColor * (spec * 2.0 + sheen * 0.10);

  // foam: crest feathering + animated shoreline bands
  float foamN = vnoise(vWorldPos.xz * 0.7 + uTime * 0.22) * 0.6
              + vnoise(vWorldPos.xz * 2.1 - uTime * 0.35) * 0.4;
  float crestFoam = smoothstep(0.72, 0.95, hN + (foamN - 0.5) * 0.45);
  float waveBand = sin(shore * 2.2 - uTime * 1.6 + foamN * 3.0) * 0.5 + 0.5;
  float shoreFoam = smoothstep(3.2, 0.2, abs(shore + 0.4)) * (0.45 + 0.55 * waveBand);
  float foam = clamp(crestFoam * 0.8 + shoreFoam, 0.0, 1.0);
  col = mix(col, vec3(0.93, 0.97, 0.98), foam * 0.8);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;

const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);
const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: waterVert,
  fragmentShader: waterFrag,
  fog: true,
  side: THREE.FrontSide,
});
const water = new THREE.Mesh(oceanGeo, waterMat);
water.frustumCulled = false;
scene.add(water);

// JavaScript mirror of the shader wave field.
function waveHeightAt(x: number, z: number, t: number): number {
  let y = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i];
    y += w.amp * Math.sin(w.k * (w.dirX * x + w.dirZ * z) + w.omega * t);
  }
  return y;
}

let waveTime = 0;
const ocean = {
  heightAt: waveHeightAt,
  time: () => waveTime,
};

/* ================================ Island ================================= */

function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  const ang = Math.atan2(z, x);
  const n =
    1 +
    ISLAND.n1 * Math.sin(ISLAND.f1 * ang + ISLAND.a1) +
    ISLAND.n2 * Math.sin(ISLAND.f2 * ang + ISLAND.a2) +
    ISLAND.n3 * Math.sin(ISLAND.f3 * ang + ISLAND.a3);
  const Reff = ISLAND.R * n;
  if (d >= Reff) return -(d - Reff) * ISLAND.sink;
  const u = d / Reff;
  const t = 1 - u;
  let h =
    ISLAND.h1 * Math.pow(t, ISLAND.p1) +
    ISLAND.h2 * Math.exp(-(d * d) / (2 * ISLAND.r2 * ISLAND.r2));
  h += (valueNoise(x * 0.28 + 7.3, z * 0.28 + 2.9) - 0.5) * 1.4 * Math.sin(Math.PI * Math.min(Math.max(t, 0), 1));
  return h;
}

function buildIsland(): THREE.Mesh {
  const SIZE = 150;
  const SEG = 170;
  const geo = new THREE.PlaneGeometry(SIZE, SIZE, SEG, SEG);
  geo.rotateX(-Math.PI / 2);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    pos.setY(i, islandHeight(pos.getX(i), pos.getZ(i)));
  }
  geo.computeVertexNormals();

  const nrm = geo.attributes.normal as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const cSand = new THREE.Color(0xdcc48f);
  const cSandWet = new THREE.Color(0xbfa87c);
  const cGrassL = new THREE.Color(0x7fb069);
  const cGrassD = new THREE.Color(0x4d8a4f);
  const cRock = new THREE.Color(0x8d877c);
  const tmp = new THREE.Color();

  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const ny = nrm.getY(i);
    const nz = valueNoise(x * 0.45 + 3.1, z * 0.45 + 8.7);
    // sand near water, grass above, rock on steeps and the summit
    tmp.copy(cSand).lerp(cSandWet, sstep(0.55, 0.05, y) * 0.7);
    const gMix = sstep(y + (nz - 0.5) * 1.2, 0.7, 2.1);
    tmp.lerp(nz > 0.5 ? cGrassL : cGrassD, gMix);
    const steep = sstep(ny, 0.82, 0.62);
    const summit = sstep(y, 6.0, 8.6);
    tmp.lerp(cRock, Math.max(steep, summit * 0.9));
    colors[i * 3] = tmp.r; colors[i * 3 + 1] = tmp.g; colors[i * 3 + 2] = tmp.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));

  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });
  mat.envMapIntensity = 0.35;
  const mesh = new THREE.Mesh(geo, mat);
  mesh.receiveShadow = true;
  mesh.castShadow = true;
  return mesh;
}

const island = buildIsland();
scene.add(island);

/* ============================== Palm trees =============================== */

function makeLeafGeometry(len: number, wid: number, droop: number): THREE.BufferGeometry {
  const SEG_L = 9, SEG_W = 2; // 3 verts across
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= SEG_L; i++) {
    const t = i / SEG_L;
    const zc = len * t;
    const yc = -droop * t * t * len;
    const w = wid * Math.pow(1 - t, 0.72) * sstep(t, 0.0, 0.18);
    for (let j = 0; j <= SEG_W; j++) {
      const s = (j / SEG_W) * 2 - 1; // -1..1
      positions.push(s * w * 0.5, yc + Math.abs(s) * w * 0.35, zc);
      uvs.push((s + 1) * 0.5, t);
    }
  }
  const row = SEG_W + 1;
  for (let i = 0; i < SEG_L; i++) {
    for (let j = 0; j < SEG_W; j++) {
      const a = i * row + j, b = a + 1, c = a + row, d = c + 1;
      indices.push(a, c, b, b, c, d);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

const LEAF_GEO = makeLeafGeometry(2.7, 0.62, 0.42);
const leafMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.75,
  metalness: 0.0,
  side: THREE.DoubleSide,
});
leafMat.envMapIntensity = 0.35;

const TRUNK_MAT = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9 });
TRUNK_MAT.envMapIntensity = 0.35;
const COCONUT_MAT = new THREE.MeshStandardMaterial({ color: 0x5d4326, roughness: 0.85 });

interface Palm { group: THREE.Group; }
interface LeafInstance {
  palm: THREE.Group;
  topLocal: THREE.Vector3;
  baseQuat: THREE.Quaternion;
  scale: number;
  phase: number;
  topWorld: THREE.Vector3;
}

const rng = mulberry32(1337);
const palms: Palm[] = [];
const leafInstances: LeafInstance[] = [];

const LEAVES_PER_PALM = 8;
const PALM_COUNT = 6;

function buildPalms(): void {
  const trunkColor = new THREE.Color(0x8a6b4f);
  for (let p = 0; p < PALM_COUNT; p++) {
    // deterministic placement on the beach / lower grass
    const ang = 0.55 + p * 1.08 + (rng() - 0.5) * 0.3;
    const rad = ISLAND.R * (0.42 + rng() * 0.33);
    const px = Math.cos(ang) * rad;
    const pz = Math.sin(ang) * rad;
    const py = islandHeight(px, pz) - 0.12;

    const group = new THREE.Group();
    group.position.set(px, py, pz);
    group.rotation.y = rng() * Math.PI * 2;
    scene.add(group);
    palms.push({ group });

    // curved trunk
    const h = 4.6 + rng() * 1.8;
    const lean = 0.25 + rng() * 0.45;
    const leanAng = rng() * Math.PI * 2;
    const lx = Math.cos(leanAng), lz = Math.sin(leanAng);
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, 0, 0),
      new THREE.Vector3(lx * lean * 0.25, h * 0.45, lz * lean * 0.25),
      new THREE.Vector3(lx * lean * 0.65, h * 0.8, lz * lean * 0.65),
      new THREE.Vector3(lx * lean, h, lz * lean),
    ]);
    const trunkGeo = new THREE.TubeGeometry(curve, 14, 0.15, 7, false);
    const tPos = trunkGeo.attributes.position as THREE.BufferAttribute;
    const tCol = new Float32Array(tPos.count * 3);
    for (let i = 0; i < tPos.count; i++) {
      const y = tPos.getY(i);
      const band = 0.8 + 0.2 * Math.cos(y * 16.0);
      tCol[i * 3] = trunkColor.r * band;
      tCol[i * 3 + 1] = trunkColor.g * band;
      tCol[i * 3 + 2] = trunkColor.b * band;
    }
    trunkGeo.setAttribute('color', new THREE.BufferAttribute(tCol, 3));
    const trunk = new THREE.Mesh(trunkGeo, TRUNK_MAT);
    trunk.castShadow = true;
    trunk.receiveShadow = true;
    group.add(trunk);

    // coconuts
    const topLocal = curve.getPoint(1);
    for (let c = 0; c < 3; c++) {
      const nut = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 6), COCONUT_MAT);
      const ca = (c / 3) * Math.PI * 2;
      nut.position.set(topLocal.x + Math.cos(ca) * 0.17, topLocal.y - 0.18, topLocal.z + Math.sin(ca) * 0.17);
      nut.castShadow = true;
      group.add(nut);
    }

    // crown of fronds (instances live in one shared InstancedMesh, below)
    const topW = topLocal.clone();
    group.updateMatrixWorld(true);
    group.localToWorld(topW);
    for (let l = 0; l < LEAVES_PER_PALM; l++) {
      const isYoung = l === LEAVES_PER_PER_PALM_SAFE() - 1;
      const phi = (l / (LEAVES_PER_PALM - 1)) * Math.PI * 2 + rng() * 0.35;
      const tilt = isYoung ? 0.28 : 0.95 + rng() * 0.45; // from vertical
      const qPitch = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), tilt);
      const qYaw = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), phi);
      const baseQuat = qYaw.multiply(qPitch);
      leafInstances.push({
        palm: group,
        topLocal,
        baseQuat,
        scale: 0.9 + rng() * 0.3,
        phase: rng() * Math.PI * 2,
        topWorld: topW,
      });
    }
  }
}
// guard helper (kept simple to stay deterministic)
function LEAVES_PER_PER_PALM_SAFE(): number { return LEAVES_PER_PALM; }

buildPalms();

const leavesMesh = new THREE.InstancedMesh(LEAF_GEO, leafMat, leafInstances.length);
leavesMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leavesMesh.castShadow = true;
leavesMesh.receiveShadow = true;
leavesMesh.frustumCulled = false;
{
  const col = new THREE.Color();
  for (let i = 0; i < leafInstances.length; i++) {
    col.setHSL(0.29 + (i % 7) * 0.012, 0.48, 0.3 + ((i * 13) % 5) * 0.02);
    leavesMesh.setColorAt(i, col);
  }
  if (leavesMesh.instanceColor) leavesMesh.instanceColor.needsUpdate = true;
}
scene.add(leavesMesh);

const _leafM = new THREE.Matrix4();
const _leafQ = new THREE.Quaternion();
const _leafQS = new THREE.Quaternion();
const _leafS = new THREE.Vector3();
const X_AXIS = new THREE.Vector3(1, 0, 0);
const Z_AXIS = new THREE.Vector3(0, 0, 1);

function updateLeaves(t: number): void {
  for (let i = 0; i < leafInstances.length; i++) {
    const L = leafInstances[i];
    const a = Math.sin(t * 1.6 + L.phase) * 0.10 + Math.sin(t * 2.7 + L.phase * 1.7) * 0.045;
    const b = Math.cos(t * 1.3 + L.phase * 2.1) * 0.05;
    _leafQS.setFromAxisAngle(X_AXIS, a);
    const qz = new THREE.Quaternion().setFromAxisAngle(Z_AXIS, b);
    _leafQS.multiply(qz);
    _leafQ.copy(L.baseQuat).multiply(_leafQS);
    _leafS.setScalar(L.scale);
    _leafM.compose(L.topWorld, _leafQ, _leafS);
    leavesMesh.setMatrixAt(i, _leafM);
  }
  leavesMesh.instanceMatrix.needsUpdate = true;
}

/* ================================= Boat ================================== */

function halfWidth(t: number): number {
  const bow = 1 - Math.pow(sstep(t, 0.62, 1.0), 1.7);
  const stern = 0.55 + 0.45 * Math.sin(Math.PI * Math.min(t * 1.4, 1.0));
  return 0.85 * Math.max(0.02, stern * bow);
}
function sheer(t: number): number {
  return 0.03 + 0.20 * Math.pow(Math.abs(t - 0.5) * 2, 2.4);
}
function hullDepth(t: number): number {
  return 0.72 * (0.55 + 0.45 * Math.sin(Math.PI * Math.min(t * 1.15, 1.0))) * (1 - sstep(t, 0.7, 1.0) * 0.55);
}

function buildHull(): THREE.BufferGeometry {
  const L = 4.2, N = 16, M = 8;
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const z = (t - 0.5) * L;
    const w = halfWidth(t), sy = sheer(t), dp = hullDepth(t);
    for (let j = 0; j <= M; j++) {
      const a = (j / M) * Math.PI;
      positions.push(Math.cos(a) * w, sy - Math.sin(a) * dp, z);
    }
  }
  const row = M + 1;
  for (let i = 0; i < N; i++) {
    for (let j = 0; j < M; j++) {
      const a = i * row + j, b = a + 1, c = a + row, d = c + 1;
      indices.push(a, c, b, b, c, d);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function buildTransom(): THREE.BufferGeometry {
  const M = 8;
  const pts: THREE.Vector3[] = [];
  const w = halfWidth(0), sy = sheer(0), dp = hullDepth(0);
  for (let j = 0; j <= M; j++) {
    const a = (j / M) * Math.PI;
    pts.push(new THREE.Vector3(Math.cos(a) * w, sy - Math.sin(a) * dp, -2.1));
  }
  const center = new THREE.Vector3(0, sy - dp * 0.35, -2.1);
  const positions: number[] = [center.x, center.y, center.z];
  for (const p of pts) positions.push(p.x, p.y, p.z);
  const indices: number[] = [];
  for (let j = 1; j <= M; j++) indices.push(0, j, j + 1);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function buildDeck(): THREE.BufferGeometry {
  const L = 4.2;
  const outline: THREE.Vector2[] = [];
  const N = 16;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    outline.push(new THREE.Vector2(halfWidth(t) * 0.97, (t - 0.5) * L));
  }
  for (let i = N; i >= 0; i--) {
    const t = i / N;
    outline.push(new THREE.Vector2(-halfWidth(t) * 0.97, (t - 0.5) * L));
  }
  const y = -0.05;
  const positions: number[] = [0, y, 0];
  for (const p of outline) positions.push(p.x, y, p.y);
  const indices: number[] = [];
  for (let i = 1; i <= outline.length; i++) {
    const a = i, b = (i % outline.length) + 1;
    indices.push(0, a, b);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function buildRim(): THREE.Mesh {
  const L = 4.2, N = 18;
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    pts.push(new THREE.Vector3(halfWidth(t), sheer(t), (t - 0.5) * L));
  }
  for (let i = N; i >= 0; i--) {
    const t = i / N;
    pts.push(new THREE.Vector3(-halfWidth(t), sheer(t), (t - 0.5) * L));
  }
  const curve = new THREE.CatmullRomCurve3(pts, true);
  const geo = new THREE.TubeGeometry(curve, 90, 0.05, 6, true);
  return new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0x2f6f7e, roughness: 0.6 }));
}

interface SailDef { top: THREE.Vector3; tack: THREE.Vector3; clew: THREE.Vector3; belly: number; }

function buildSail(def: SailDef): THREE.Mesh {
  const NU = 8, NV = 8;
  const positions: number[] = [];
  const indices: number[] = [];
  for (let v = 0; v <= NV; v++) {
    const vv = v / NV;
    const y = lerp(def.tack.y, def.top.y, vv);
    const luffZ = lerp(def.tack.z, def.top.z, vv);
    const leechZ = lerp(def.clew.z, def.top.z, vv);
    const bellyScale = Math.pow(Math.sin(Math.PI * (vv * 0.85 + 0.15)), 0.8);
    for (let u = 0; u <= NU; u++) {
      const uu = u / NU;
      const z = lerp(luffZ, leechZ, uu);
      const x = def.belly * Math.sin(Math.PI * uu) * bellyScale;
      const yy = y - 0.06 * Math.sin(Math.PI * uu) * Math.sin(Math.PI * vv);
      positions.push(x, yy, z);
    }
  }
  const row = NU + 1;
  for (let v = 0; v < NV; v++) {
    for (let u = 0; u < NU; u++) {
      const a = v * row + u, b = a + 1, c = a + row, d = c + 1;
      indices.push(a, b, c, b, d, c);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({ color: 0xf6f1de, roughness: 0.85, side: THREE.DoubleSide });
  mat.envMapIntensity = 0.45;
  return new THREE.Mesh(geo, mat);
}

function buildBoat(): THREE.Group {
  const g = new THREE.Group();
  const hullMat = new THREE.MeshStandardMaterial({ color: 0xf2efe8, roughness: 0.55, side: THREE.DoubleSide });
  hullMat.envMapIntensity = 0.55;
  const deckMat = new THREE.MeshStandardMaterial({ color: 0xd8cdb8, roughness: 0.8, side: THREE.DoubleSide });
  deckMat.envMapIntensity = 0.45;
  const woodMat = new THREE.MeshStandardMaterial({ color: 0x7a5a3e, roughness: 0.7 });
  woodMat.envMapIntensity = 0.45;
  const cabinMat = new THREE.MeshStandardMaterial({ color: 0xf7f4ec, roughness: 0.6 });
  cabinMat.envMapIntensity = 0.5;
  const roofMat = new THREE.MeshStandardMaterial({ color: 0x3f5e78, roughness: 0.5 });
  roofMat.envMapIntensity = 0.55;
  const glassMat = new THREE.MeshStandardMaterial({ color: 0x274156, roughness: 0.25, metalness: 0.4 });

  const hull = new THREE.Mesh(buildHull(), hullMat);
  const transom = new THREE.Mesh(buildTransom(), hullMat);
  const deck = new THREE.Mesh(buildDeck(), deckMat);
  const rim = buildRim();
  rim.material = new THREE.MeshStandardMaterial({ color: 0x2f6f7e, roughness: 0.6 });

  const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.55, 1.4), cabinMat);
  cabin.position.set(0, 0.28, -0.35);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(1.02, 0.09, 1.52), roofMat);
  roof.position.set(0, 0.6, -0.35);
  const windows = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.15, 1.42), glassMat);
  windows.position.set(0, 0.4, -0.35);

  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 2.7, 8), woodMat);
  mast.position.set(0, 1.35, 0.5);
  mast.rotation.x = -0.05;
  const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.55, 6), woodMat);
  boom.rotation.x = Math.PI / 2;
  boom.position.set(0, 0.42, -0.28);

  const main = buildSail({
    top: new THREE.Vector3(0, 2.62, 0.47),
    tack: new THREE.Vector3(0, 0.34, 0.62),
    clew: new THREE.Vector3(0, 0.45, -1.25),
    belly: 0.3,
  });
  const jib = buildSail({
    top: new THREE.Vector3(0, 2.12, 0.44),
    tack: new THREE.Vector3(0, 0.34, 1.78),
    clew: new THREE.Vector3(0, 0.4, 0.6),
    belly: 0.2,
  });

  const meshes = [hull, transom, deck, rim, cabin, roof, windows, mast, boom, main, jib];
  for (const m of meshes) {
    m.castShadow = true;
    m.receiveShadow = true;
    g.add(m);
  }
  return g;
}

const boat = buildBoat();
boat.rotation.order = 'YXZ';
boat.rotation.y = BOAT_YAW;
boat.position.set(BOAT_BASE.x, 0, BOAT_BASE.z);
scene.add(boat);

/* ============================== Controls ================================= */

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8;
controls.maxDistance = 180;
controls.maxPolarAngle = Math.PI * 0.495;
controls.update();

/* ================================ Resize ================================= */

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ============================== Render loop ============================== */

const clock = new THREE.Clock();

function updateBoat(t: number): void {
  const yaw = BOAT_YAW + Math.sin(t * 0.05) * 0.04;
  const fx = Math.sin(yaw), fz = Math.cos(yaw);   // forward (local +Z)
  const rx = Math.cos(yaw), rz = -Math.sin(yaw);  // starboard (local +X)
  const px = BOAT_BASE.x + Math.sin(t * 0.045) * 1.4 + Math.sin(t * 0.11) * 0.25;
  const pz = BOAT_BASE.z + Math.cos(t * 0.038) * 1.4 + Math.cos(t * 0.09) * 0.25;

  const hC = waveHeightAt(px, pz, t);
  const hF = waveHeightAt(px + fx * 1.2, pz + fz * 1.2, t);
  const hB = waveHeightAt(px - fx * 1.2, pz - fz * 1.2, t);
  const hR = waveHeightAt(px + rx * 0.85, pz + rz * 0.85, t);
  const hL = waveHeightAt(px - rx * 0.85, pz - rz * 0.85, t);

  boat.position.set(px, hC + 0.06, pz);
  boat.rotation.y = yaw;
  boat.rotation.x = -Math.atan2(hF - hB, 2.4);
  boat.rotation.z = Math.atan2(hR - hL, 1.7);
}

renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  const t = clock.elapsedTime;
  void dt; // delta kept for future per-frame effects; waves use absolute time

  waveTime = t;
  waterUniforms.uTime.value = t;

  updateBoat(t);
  updateLeaves(t);

  controls.update();
  renderer.render(scene, camera);

  if (!(window as unknown as { __ready?: boolean }).__ready) {
    (window as unknown as { __ready?: boolean }).__ready = true;
  }
});

/* ============================ Testing hooks ============================== */

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leavesMesh;
(window as any).__sun = sunLight;
(window as any).__ocean = { heightAt: waveHeightAt, time: () => waveTime };
</arg_value>
</tool_call>