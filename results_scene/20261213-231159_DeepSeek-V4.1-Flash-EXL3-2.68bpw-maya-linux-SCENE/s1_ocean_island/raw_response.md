```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

/* ------------------------------------------------------------------ */
/*  Renderer / Scene / Camera                                          */
/* ------------------------------------------------------------------ */

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.85;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xcfe3ee, 55, 235);

const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.5, 1000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

/* ------------------------------------------------------------------ */
/*  Sun direction                                                      */
/* ------------------------------------------------------------------ */

const sunDir = new THREE.Vector3().setFromSphericalCoords(
  1,
  THREE.MathUtils.degToRad(90 - 18),
  THREE.MathUtils.degToRad(215)
);
sunDir.normalize();

/* ------------------------------------------------------------------ */
/*  Sky                                                                */
/* ------------------------------------------------------------------ */

const sky = new Sky();
sky.scale.setScalar(420);
const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;
skyUniforms['turbidity'].value = 6.0;
skyUniforms['rayleigh'].value = 1.7;
skyUniforms['mieCoefficient'].value = 0.006;
skyUniforms['mieDirectionalG'].value = 0.82;
skyUniforms['sunPosition'].value.copy(sunDir);

// Build an environment map out of the sky so PBR materials get a believable ambient.
{
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.add(sky);
  const rt = pmrem.fromScene(envScene, 0, 1, 1000);
  scene.environment = rt.texture;
  pmrem.dispose();
}
scene.add(sky);

/* ------------------------------------------------------------------ */
/*  Lights                                                             */
/* ------------------------------------------------------------------ */

const sun = new THREE.DirectionalLight(0xfff1d8, 2.7);
sun.position.copy(sunDir).multiplyScalar(95);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38;
sun.shadow.camera.right = 38;
sun.shadow.camera.top = 38;
sun.shadow.camera.bottom = -38;
sun.shadow.camera.near = 10;
sun.shadow.camera.far = 220;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.035;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);
sun.target.position.set(0, 0, 0);
sun.target.updateMatrixWorld();

const hemi = new THREE.HemisphereLight(0xa9d4ff, 0x2d4a38, 0.55);
scene.add(hemi);

/* ------------------------------------------------------------------ */
/*  Wave definition (shared by GLSL + JavaScript)                      */
/* ------------------------------------------------------------------ */

interface WaveParam {
  dx: number;
  dz: number;
  k: number;
  amp: number;
  omega: number;
}

const WAVE_DEFS: Array<{ dx: number; dz: number; len: number; amp: number }> = [
  { dx: 0.95, dz: 0.31, len: 46.0, amp: 0.45 },
  { dx: -0.53, dz: 0.85, len: 25.0, amp: 0.28 },
  { dx: 0.30, dz: -0.95, len: 13.0, amp: 0.15 },
  { dx: 0.88, dz: 0.47, len: 7.5, amp: 0.07 },
];

const WAVES: WaveParam[] = WAVE_DEFS.map((d) => {
  const l = Math.hypot(d.dx, d.dz);
  const k = (Math.PI * 2) / d.len;
  return { dx: d.dx / l, dz: d.dz / l, k, amp: d.amp, omega: Math.sqrt(9.81 * k) };
});

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i];
    h += w.amp * Math.sin(w.k * (w.dx * x + w.dz * z) - w.omega * t);
  }
  return h;
}

const waveUniform: THREE.Vector4[] = WAVES.map((w) => new THREE.Vector4(w.dx, w.dz, w.k, w.amp));
const omegaUniform: number[] = WAVES.map((w) => w.omega);

/* ------------------------------------------------------------------ */
/*  Ocean                                                              */
/* ------------------------------------------------------------------ */

const ISLAND_RADIUS = 15.5;

const oceanGeometry = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeometry.rotateX(-Math.PI / 2);

const oceanVertexShader = /* glsl */ `
uniform float uTime;
uniform vec4 uWaves[4];
uniform float uOmega[4];

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vH;

#include <fog_pars_vertex>

void main() {
  vec2 p = position.xz;
  float h = 0.0;
  vec2 slope = vec2(0.0);
  vec2 shift = vec2(0.0);

  for (int i = 0; i < 4; i++) {
    vec2 dir = uWaves[i].xy;
    float k = uWaves[i].z;
    float amp = uWaves[i].w;
    float phase = k * dot(dir, p) - uOmega[i] * uTime;
    float s = sin(phase);
    float c = cos(phase);
    h += amp * s;
    slope += amp * k * dir * c;
    shift += dir * (amp * 0.5 * c);
  }

  vec3 wp = vec3(position.x + shift.x, h, position.z + shift.y);
  vWorld = wp;
  vH = h;
  vNormalW = normalize(vec3(-slope.x, 1.0, -slope.y));

  vec4 mvPosition = modelViewMatrix * vec4(wp, 1.0);
  gl_Position = projectionMatrix * mvPosition;

  #include <fog_vertex>
}
`;

const oceanFragmentShader = /* glsl */ `
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uSkyZenith;
uniform vec3 uSkyHorizon;
uniform vec3 uSunColor;
uniform float uShoreRadius;

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vH;

#include <fog_pars_fragment>

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 345.45));
  p += dot(p, p + 34.345);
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
  vec2 q = vWorld.xz;
  float t = uTime;

  vec3 N = normalize(vNormalW);

  // --- small scale ripples (normal detail only) ---
  vec2 s1 = vec2(0.82, 0.57);
  vec2 s2 = vec2(-0.45, 0.89);
  vec2 s3 = vec2(0.96, -0.28);
  float k1 = 1.15, k2 = 2.35, k3 = 3.90;
  float a1 = 0.050, a2 = 0.026, a3 = 0.013;
  vec2 dslope = vec2(0.0);
  dslope += a1 * k1 * s1 * cos(k1 * dot(s1, q) - 3.36 * t);
  dslope += a2 * k2 * s2 * cos(k2 * dot(s2, q) - 4.80 * t);
  dslope += a3 * k3 * s3 * cos(k3 * dot(s3, q) - 6.18 * t);
  N = normalize(N + vec3(-dslope.x, 0.0, -dslope.y));

  vec3 V = normalize(cameraPosition - vWorld);
  float ndv = clamp(dot(N, V), 0.0, 1.0);
  float fres = pow(1.0 - ndv, 5.0);
  fres = clamp(0.025 + 0.975 * fres, 0.0, 1.0);

  // --- sky reflection ---
  vec3 R = reflect(-V, N);
  R.y = abs(R.y);
  float ry = clamp(R.y, 0.0, 1.0);
  vec3 skyCol = mix(uSkyHorizon, uSkyZenith, pow(ry, 0.42));
  float sunAlign = max(dot(R, uSunDir), 0.0);
  skyCol += uSunColor * pow(sunAlign, 10.0) * 0.30;
  skyCol += uSunColor * pow(sunAlign, 900.0) * 7.0;

  // --- water body colour ---
  float hf = clamp(vH * 0.75 + 0.45, 0.0, 1.0);
  vec3 waterCol = mix(uDeep, uShallow, hf * hf);

  vec3 col = mix(waterCol, skyCol, fres);

  // --- sun specular ---
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N, H), 0.0), 420.0);
  col += uSunColor * spec * 3.0;

  // --- foam ---
  float crestMask = smoothstep(0.42, 0.92, vH);
  float nA = vnoise(q * 1.6 + vec2(t * 0.16, -t * 0.12));
  float crestFoam = crestMask * smoothstep(0.42, 0.85, nA);

  float d = length(q);
  float ring = smoothstep(uShoreRadius + 7.5, uShoreRadius - 1.0, d);
  float nB = vnoise(q * 0.9 + vec2(-t * 0.28, t * 0.21));
  float wavePulse = 0.5 + 0.5 * sin(d * 1.35 - t * 2.4);
  float shoreFoam = ring * smoothstep(0.30, 0.80, nB * 0.75 + wavePulse * 0.55);

  float foam = clamp(crestFoam * 0.85 + shoreFoam, 0.0, 1.0);
  col = mix(col, vec3(0.93, 0.96, 0.97), foam * 0.88);

  gl_FragColor = vec4(col, 1.0);

  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
`;

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uWaves: { value: waveUniform },
    uOmega: { value: omegaUniform },
    uSunDir: { value: sunDir.clone() },
    uDeep: { value: new THREE.Color(0x04182b) },
    uShallow: { value: new THREE.Color(0x1d7f8c) },
    uSkyZenith: { value: new THREE.Color(0x2f6fb5) },
    uSkyHorizon: { value: new THREE.Color(0xa8c8e2) },
    uSunColor: { value: new THREE.Color(0xffd9a8) },
    uShoreRadius: { value: ISLAND_RADIUS },
  },
  vertexShader: oceanVertexShader,
  fragmentShader: oceanFragmentShader,
  fog: true,
  side: THREE.FrontSide,
});

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
ocean.receiveShadow = false;
scene.add(ocean);

/* ------------------------------------------------------------------ */
/*  Island                                                             */
/* ------------------------------------------------------------------ */

const ISLAND_PEAK = 9.0;

function smoothstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const t = r / ISLAND_RADIUS;

  let base: number;
  if (t < 1) {
    base = ISLAND_PEAK * Math.pow(1 - t * t, 1.25);
  } else {
    base = -1.2 - (r - ISLAND_RADIUS) * 2.2;
  }

  const mask = Math.max(0, 1 - Math.pow(t, 3.0));
  const n =
    1.75 * Math.sin(x * 0.24 + 1.3) * Math.cos(z * 0.21 - 0.6) +
    1.00 * Math.sin(x * 0.51 - z * 0.47 + 2.2) +
    0.45 * Math.sin(x * 1.05 + z * 0.93 + 0.4);

  return base + n * mask * 0.9;
}

function islandSlope(x: number, z: number): number {
  const e = 0.9;
  const dx = (islandHeight(x + e, z) - islandHeight(x - e, z)) / (2 * e);
  const dz = (islandHeight(x, z + e) - islandHeight(x, z - e)) / (2 * e);
  return Math.hypot(dx, dz);
}

const islandGeometry = new THREE.PlaneGeometry(76, 76, 168, 168);
islandGeometry.rotateX(-Math.PI / 2);
{
  const pos = islandGeometry.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);

  const sand = new THREE.Color(0xdbc99b);
  const wetSand = new THREE.Color(0xb9a878);
  const grass = new THREE.Color(0x4d8a36);
  const rock = new THREE.Color(0x6f6a60);
  const tmp = new THREE.Color();

  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    const h = islandHeight(x, z);
    pos.setY(i, Math.max(-40, h));

    const slope = islandSlope(x, z);
    const grain = 0.5 + 0.5 * Math.sin(x * 3.1 + z * 2.7 + Math.sin(x * 1.7));

    tmp.copy(wetSand).lerp(sand, smoothstep(0.05, 1.1, h));
    tmp.lerp(grass, smoothstep(1.1, 3.4, h));
    const rockAmt = Math.max(smoothstep(6.2, 9.2, h), smoothstep(0.85, 1.7, slope));
    tmp.lerp(rock, rockAmt * 0.9);

    const shade = 0.88 + 0.12 * grain;
    colors[i * 3 + 0] = tmp.r * shade;
    colors[i * 3 + 1] = tmp.g * shade;
    colors[i * 3 + 2] = tmp.b * shade;
  }

  islandGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  islandGeometry.computeVertexNormals();
}

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0,
});

const island = new THREE.Mesh(islandGeometry, islandMaterial);
island.receiveShadow = true;
island.castShadow = true;
scene.add(island);

/* ------------------------------------------------------------------ */
/*  Palm trees                                                         */
/* ------------------------------------------------------------------ */

interface PalmTree {
  x: number;
  z: number;
  y: number;
  rot: number;
  crown: THREE.Vector3;
}

const palms: PalmTree[] = [];
const palmGroup = new THREE.Group();
scene.add(palmGroup);

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a6a44,
  roughness: 0.95,
  metalness: 0.0,
});

const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0x2f7a33,
  roughness: 0.75,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

function makeTrunkGeometry(height: number, lean: number): THREE.BufferGeometry {
  const pts: THREE.Vector3[] = [];
  const n = 6;
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    pts.push(new THREE.Vector3(Math.sin(u * Math.PI * 0.5) * lean * (u * u), u * height, 0));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  return new THREE.TubeGeometry(curve, 14, 0.22, 7, false);
}

function makeLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.55, 3.2, 3, 10);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const t = (y + 1.6) / 3.2;
    const taper = Math.sin(Math.PI * Math.pow(t, 0.8));
    pos.setXYZ(
      i,
      x * (0.35 + 1.15 * taper),
      0.95 * t - 1.55 * t * t,
      t * 3.2
    );
  }
  geo.computeVertexNormals();
  return geo;
}

const PALM_COUNT = 8;
const LEAVES_PER_PALM = 9;
const leafInstances = PALM_COUNT * LEAVES_PER_PALM;

interface LeafInstance {
  crown: THREE.Vector3;
  yaw: number;
  pitch: number;
  phase: number;
  scale: number;
}

const leafData: LeafInstance[] = [];

const trunkGeoCache: THREE.BufferGeometry[] = [];
const leafGeo = makeLeafGeometry();

for (let i = 0; i < PALM_COUNT; i++) {
  const ang = (i / PALM_COUNT) * Math.PI * 2 + 0.4;
  const rad = 6.5 + (i % 4) * 1.9;
  const x = Math.cos(ang) * rad;
  const z = Math.sin(ang) * rad;
  const y = islandHeight(x, z);
  const rot = ang + 0.6 + (i % 3) * 0.35;
  const height = 5.6 + (i % 3) * 0.9;
  const lean = 0.9 + (i % 2) * 0.7;

  const trunkGeo = makeTrunkGeometry(height, lean);
  trunkGeoCache.push(trunkGeo);
  const trunk = new THREE.Mesh(trunkGeo, trunkMaterial);
  trunk.position.set(x, y - 0.15, z);
  trunk.rotation.y = rot;
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  palmGroup.add(trunk);

  // crown position: local tip transformed by the trunk rotation
  const tipLocal = new THREE.Vector3(Math.sin(Math.PI * 0.5) * lean, height, 0);
  const crown = new THREE.Vector3(
    x + tipLocal.x * Math.cos(rot),
    y - 0.15 + tipLocal.y,
    z - tipLocal.x * Math.sin(rot)
  );
  palms.push({ x, z, y, rot, crown });

  for (let j = 0; j < LEAVES_PER_PALM; j++) {
    const yaw = (j / LEAVES_PER_PALM) * Math.PI * 2 + i * 0.7 + (j % 2) * 0.25;
    const pitch = -0.18 + ((j * 37 + i * 13) % 10) * 0.045;
    leafData.push({
      crown: crown.clone(),
      yaw,
      pitch,
      phase: Math.random() * Math.PI * 2,
      scale: 0.85 + ((j * 17 + i * 7) % 10) * 0.035,
    });
  }
}

const leaves = new THREE.InstancedMesh(leafGeo, leafMaterial, leafInstances);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
{
  const c = new THREE.Color();
  for (let i = 0; i < leafInstances; i++) {
    const v = 0.82 + Math.random() * 0.35;
    c.setRGB(0.16 * v, 0.46 * v, 0.18 * v);
    leaves.setColorAt(i, c);
  }
  if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
}
scene.add(leaves);

/* ------------------------------------------------------------------ */
/*  Boat                                                               */
/* ------------------------------------------------------------------ */

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
boat.position.set(12, 0, 14);
scene.add(boat);

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0xf1efe6,
  roughness: 0.42,
  metalness: 0.06,
});
const woodMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a5a33,
  roughness: 0.72,
  metalness: 0.0,
});
const metalMaterial = new THREE.MeshStandardMaterial({
  color: 0xd6d9dd,
  roughness: 0.35,
  metalness: 0.75,
});
const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xf6f2e6,
  roughness: 0.92,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

// Hull
const hullGeo = new THREE.SphereGeometry(1, 28, 20);
hullGeo.scale(1.0, 0.55, 2.2);
const hull = new THREE.Mesh(hullGeo, hullMaterial);
hull.position.set(0, 0.2, 0);
boat.add(hull);

// Deck
const deckGeo = new THREE.SphereGeometry(1, 20, 12);
deckGeo.scale(0.94, 0.11, 2.05);
const deck = new THREE.Mesh(deckGeo, woodMaterial);
deck.position.set(0, 0.62, 0);
boat.add(deck);

// Cabin
const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.55, 1.35), hullMaterial);
cabin.position.set(0, 0.92, -0.35);
boat.add(cabin);

// Cabin roof
const roof = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.1, 1.5), woodMaterial);
roof.position.set(0, 1.21, -0.35);
boat.add(roof);

// Mast
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.065, 4.4, 8), metalMaterial);
mast.position.set(0, 2.85, 0.3);
boat.add(mast);

// Boom
const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.9, 8), metalMaterial);
boom.position.set(0, 1.25, -0.65);
boom.rotation.x = Math.PI / 2;
boat.add(boom);

// Sail (triangular, slightly billowed)
function makeSailGeometry(): THREE.BufferGeometry {
  const N = 8;
  const M = 10;
  const positions: number[] = [];
  const indices: number[] = [];

  const A = new THREE.Vector3(0, 0, 0);
  const B = new THREE.Vector3(0, 3.75, 0);
  const C = new THREE.Vector3(0, 0, -1.85);

  for (let j = 0; j <= M; j++) {
    const v = j / M;
    for (let i = 0; i <= N; i++) {
      const u = i / N;
      const px = 0.42 * Math.sin(Math.PI * u) * (1 - v * 0.45);
      const py = A.y + v * (B.y - A.y) + u * (1 - v) * (C.y - A.y);
      const pz = A.z + v * (B.z - A.z) + u * (1 - v) * (C.z - A.z);
      positions.push(px, py, pz);
    }
  }

  for (let j = 0; j < M; j++) {
    for (let i = 0; i < N; i++) {
      const a = j * (N + 1) + i;
      const b = a + 1;
      const c = a + (N + 1);
      const d = c + 1;
      indices.push(a, c, b, b, c, d);
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

const sail = new THREE.Mesh(makeSailGeometry(), sailMaterial);
sail.position.set(0, 0.95, 0.3);
boat.add(sail);

boat.traverse((obj: THREE.Object3D) => {
  const mesh = obj as THREE.Mesh;
  if (mesh.isMesh) {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
  }
});

/* ------------------------------------------------------------------ */
/*  Animation state                                                    */
/* ------------------------------------------------------------------ */

const clock = new THREE.Clock();
let waveTime = 0;
let ready = false;

const tmpMatrix = new THREE.Matrix4();
const tmpQuat = new THREE.Quaternion();
const tmpEuler = new THREE.Euler(0, 0, 0, 'YXZ');
const tmpScale = new THREE.Vector3(1, 1, 1);

function updateLeaves(t: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const d = leafData[i];
    const swayYaw = Math.sin(t * 1.5 + d.phase) * 0.11;
    const swayPitch = Math.sin(t * 1.1 + d.phase * 1.7) * 0.08;

    tmpEuler.set(d.pitch + swayPitch, d.yaw + swayYaw, 0);
    tmpQuat.setFromEuler(tmpEuler);
    tmpScale.set(d.scale, d.scale, d.scale);
    tmpMatrix.compose(d.crown, tmpQuat, tmpScale);
    leaves.setMatrixAt(i, tmpMatrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

function updateBoat(t: number): void {
  const bx = 12 + Math.sin(t * 0.11) * 1.2;
  const bz = 14 + Math.cos(t * 0.13) * 1.2;

  const dx = Math.cos(t * 0.11) * 0.11 * 1.2;
  const dz = -Math.sin(t * 0.13) * 0.13 * 1.2;
  const yaw = Math.atan2(dx, dz);

  const fx = Math.sin(yaw);
  const fz = Math.cos(yaw);
  const rx = Math.cos(yaw);
  const rz = -Math.sin(yaw);

  const hF = heightAt(bx + fx * 2.0, bz + fz * 2.0, t);
  const hB = heightAt(bx - fx * 2.0, bz - fz * 2.0, t);
  const hR = heightAt(bx + rx * 1.2, bz + rz * 1.2, t);
  const hL = heightAt(bx - rx * 1.2, bz - rz * 1.2, t);
  const hC = heightAt(bx, bz, t);

  boat.position.set(bx, hC + 0.2, bz);
  boat.rotation.y = yaw;
  boat.rotation.x = -Math.atan2(hF - hB, 4.0);
  boat.rotation.z = Math.atan2(hR - hL, 2.4);
}

/* ------------------------------------------------------------------ */
/*  Resize + loop                                                      */
/* ------------------------------------------------------------------ */

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;

  (oceanMaterial.uniforms['uTime'] as THREE.IUniform).value = waveTime;

  updateBoat(waveTime);
  updateLeaves(waveTime);

  camera.lookAt(0, 2, 0);

  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});

/* ------------------------------------------------------------------ */
/*  Test hooks                                                         */
/* ------------------------------------------------------------------ */

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => heightAt(x, z, t),
  time: (): number => waveTime,
};
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__sun = sun;
```

Wait — I should double check a couple of things before finalizing.

1. `camera.lookAt(0,2,0)` every frame is fine (the camera doesn't move). It's harmless. Keep it (or remove). Fine.

2. `skyUniforms['sunPosition'].value.copy(sunDir)` — `IUniform.value` is `any`, so `.copy` works. ✓

3. `pmrem.fromScene(envScene, 0, 1, 1000)` → returns WebGLRenderTarget; `scene.environment = rt.texture`. ✓ But I never dispose rt — fine, we need the texture.

4. Env map: I set `scene.environment` before adding the sky to the main scene. The sky was added to envScene, then `scene.add(sky)` reparents it. ✓

5. The Sky mesh with scale 420: half-size 210 in each axis. Uh oh! The ocean extends to ±200 and the camera is at (35,12,35). The sky box inner faces are at ±210. The ocean corner at (-200,-200) is inside the box (|x|=200<210) but very close to the sky's inner surface. The sky is rendered first with depthWrite false; the ocean is drawn over it. Fine. But: the camera is at (35,12,35), so looking toward (-1,-1) direction, the sky box's face is at distance ~ 210+35 = 245 in that direction... and the ocean corner is at 332 in that direction. So the ocean would be BEHIND the sky box face and get clipped/occluded! Because the sky box face at x=-210 is closer than the ocean at x=-200... wait no, the ocean's x=-200 is inside the box, but along the view ray, the ray exits the box at x=-210 which is farther than the ocean point at -200. So the ocean point is closer → visible. OK good. But the ocean plane extends to exactly ±200 and the sky box at ±210 — very tight. Along the diagonal direction (-1,-1)/√2, the ray from the camera hits x=-210 at parameter... it hits the box at (-210, -210) which is beyond the ocean's corner (-200,-200). Since the ocean corner is inside the box, it's fine visually, but the ocean's far edges in the -x-z directions would appear "inside" the sky box which is fine (sky is behind).

Hmm, but the issue is the opposite: for rays that go toward the horizon in the +x+z direction (behind the camera) — not visible.

Also with the camera at (35,12,35), the distance to the sky box face along the view direction: the box spans ±210; the camera is inside. Looking toward (-1,0,-1), the exit point is at (-210, 12, -210), distance = sqrt(245² + 245²) = 346. The camera's far plane is 1000, so it's visible. ✓

But the fog at 235 covers it. Good — the sky is not fogged (Sky shader has no fog), so we see the sky beyond the fogged ocean. Good.

Let me bump the sky scale to 600 (half-size 300) for safety, and set camera far = 1500. Then the ocean corners at 283 from the origin are well inside. The far plane 1500 covers the sky box corners at 300*1.732 = 519 from the origin, up to ~560 from the camera. ✓ Use scale 600 and far 1500.

Actually with a large far/near ratio (0.5 → 1500), depth precision might suffer for the boat's 0.05-unit details. 24-bit depth with near 0.5, far 1500: precision at distance d is roughly d²/(near*2^24)... At d=50: 50²/(0.5*16.7M) = 2500/8.35M = 0.0003 units. Fine.

6. The ocean `receiveShadow = false` — waves don't get shadows (custom shader can't). Fine.

7. Island: `castShadow = true` with 168×168 segments = 28k verts, fine.

8. Shadow map: the directional light's shadow camera ±38 covers the island (radius 15.5 → 31 across) and the boat. ✓

9. The `leaves.frustumCulled = false` — fine.

10. `leaves.setColorAt` requires instanceColor to be created — setColorAt creates it if null. ✓

11. Wave time: `waveTime` accumulates delta, clamped to 0.05 max per frame. `__ocean.time()` returns it. ✓

12. `heightAt` in JS vs the shader: the shader computes `k * dot(dir, p) - omega*uTime` with p = position.xz (the undisplaced position). JS uses the same. ✓ The shader's vertical displacement is `h` — matches. ✓

13. Boat position: the drift uses `t*0.11`, with the boat at (12±1.2, 14±1.2). Max distance from origin: sqrt(13.2² + 15.2²) = sqrt(174+231) = 20.1 < 25 ✓. And the island radius is 15.5, so the hull (2.2 half-length) at 20.1-2.2 = 17.9 > 15.5 ✓.

14. `sun.shadow.camera.updateProjectionMatrix()` ✓.

15. Camera at exactly (35,12,35) ✓, lookAt (0,2,0) ✓.

16. `THREE.IUniform` type usage: `(oceanMaterial.uniforms['uTime'] as THREE.IUniform).value` — with strict TS, `uniforms` is `{ [uniform: string]: IUniform }`, so indexing gives IUniform; the cast is redundant but harmless. Actually `as THREE.IUniform` on an IUniform is fine.

17. `renderer.setAnimationLoop(() => {...})` ✓.

18. Potential TS issue: `islandGeometry.attributes.position as THREE.BufferAttribute` — casting from `BufferAttribute | InterleavedBufferAttribute` to BufferAttribute is allowed. ✓

19. `new THREE.Float32BufferAttribute(positions, 3)` ✓.

20. `boat.traverse((obj: THREE.Object3D) => { const mesh = obj as THREE.Mesh; if (mesh.isMesh) ... })` — `isMesh` exists on Mesh. ✓

21. `hemi` unused warning? No, it's added to the scene. TS with `noUnusedLocals` — everything is used except maybe `ocean` — used (scene.add). `palms` array is used (pushed to) but never read → that's fine (it's written to, and noUnusedLocals only flags never-read). Hmm, `palms` is read? No. But noUnusedLocals would flag "declared but never read" for a local variable... `palms` is used (palms.push) so it's read (as a reference). TS's noUnusedLocals flags variables that are never *read*; `palms.push(...)` reads `palms`. ✓

`tmpEuler`, `tmpQuat`, etc. all used. ✓

`trunkGeoCache` used (pushed) ✓ — but never read; still fine since push reads the var.

`hC` used ✓.

`d` shadowing? In the fragment shader `float d = length(q)` — no conflict.

22. GLSL: In the vertex shader I declare `uniform vec4 uWaves[4];` and index with the loop variable `i`. In GLSL ES 1.00 vertex shaders, indexing a uniform array with a non-constant expression is allowed? The GLSL ES 1.00 spec says: "Uniforms ... may be indexed by ...". The restriction "constant-index-expression" applies to... Section 5.5: "Indexing of arrays ... in a vertex shader, the index must be a constant-index-expression except for uniforms"? Let me recall precisely: GLSL ES 1.00 Appendix A, Section 5 (mandatory minimums): "Indexing of arrays with non-constant expressions is only supported for uniforms in vertex shaders"? I believe the rule is: arrays (non-uniform) can only be indexed by constant-index-expressions; uniform arrays can be indexed with any integer expression in the vertex shader. Yes — "uniform arrays may be indexed with any expression" in vertex shaders. So `uWaves[i]` in the vertex shader is fine. Many three.js example shaders do exactly this. Also, WebGL2 (three uses WebGL2 by default now) removes these restrictions entirely.

Good, since three r163+ is WebGL2-only. Either way it's fine.

23. `#include <fog_vertex>` uses `mvPosition` — I named the variable `mvPosition` ✓.

24. In the fragment shader, `cameraPosition` is available (declared in the fragment prefix? Let me check — WebGLProgram's prefixFragment includes `uniform vec3 cameraPosition;`? Hmm. The fragment prefix includes:
```
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
```
Yes, prefixFragment includes cameraPosition. ✓

25. `gl_FragColor` with WebGL2: three's shader chunks still use gl_FragColor since they define it via a compatibility header? In WebGL2 with GLSL ES 3.00, three's `WebGLProgram` adds `#define gl_FragColor pc_fragColor` and `out highp vec4 pc_fragColor;` when converting to GLSL3. That conversion only happens for materials with `glslVersion: GLSL3`. By default, three uses GLSL1 shaders even on WebGL2 contexts (it prefixes with `#version 300 es` only for GLSL3 materials). Actually, three r15x always uses WebGL2 but compiles GLSL1 shaders with a compatibility wrapper? No — WebGL2 supports GLSL ES 1.00 shaders natively. So `gl_FragColor` works fine. ✓

26. `#include <tonemapping_fragment>` and `<colorspace_fragment>` are defined in ShaderChunk and will be resolved for ShaderMaterial. Yes, `resolveIncludes` runs on all shaders. ✓ And the tone mapping function is injected via the prefix when `material.toneMapped` is true (default for ShaderMaterial). ✓

27. The `uniform float uOmega[4]` with a number[] value → three's WebGLUniforms handles float arrays (`setValueV1fArray`). ✓

28. Ocean uniforms and `fog: true` — the material needs the fog uniforms injected, which happens automatically when `material.fog` is true and the scene has fog. ✓

29. `Sky` and `scene.environment`: fine.

30. In the vertex shader, I use `position.xz` where position is vec3 — fine.

31. Warning: `vNormalW` normalization plus the detail slope in the fragment could produce normals pointing weirdly when the slope is steep. It's fine.

32. Boat: hull sphere scaled — `SphereGeometry(1, 28, 20)` then `.scale(...)` method on BufferGeometry exists ✓.

33. `new THREE.TubeGeometry(curve, 14, 0.22, 7, false)` ✓.

34. Palm crown computation: tipLocal = (sin(π/2)*lean, height, 0) = (lean, height, 0). After rotating by `rot` about Y: (x,y,z) → (x cos rot + z sin rot, y, -x sin rot + z cos rot) = (lean cos rot, height, -lean sin rot). ✓ matches my code.

35. Leaves: `leafData[i].crown` is a clone ✓. And the leaf instance matrices are set every frame including the first frame — but the InstancedMesh's initial matrices are identity until the first update, which happens before the first render ✓ (updateLeaves is called before renderer.render).

36. The sun light's target: I add `sun.target` to the scene and set its position. ✓ (Default target position is (0,0,0)). Fine.

37. Fog far 235, sky scale 600, camera far 1500 — update the camera creation accordingly.

38. The ocean is 400×400; wait, with fog far 235 the +x+z corner at 233 is 96% fogged; hmm, at exactly fogFar it's 100%. smoothstep(55,235,233) = smoothstep at t=(233-55)/180 = 0.989 → ~0.9996. Good, essentially fully fogged. ✓

39. One more: the sky box at scale 600 — for PMREM I use far 1000, and the box half-size is 300, corners at 519 < 1000 ✓.

40. `scene.environment` from the sky will brighten rough surfaces a lot (the sky is bright). The hemisphere light at 0.55 plus the env could over-brighten. Let me reduce hemi to 0.35 and keep the sun at 2.7. Fine. Actually with ACES and exposure 0.85 it should be OK. I'll set sun intensity 3.0, hemi 0.4.

Hmm, environment intensity can't be tuned per-material easily (envMapIntensity per material, default 1). For the leaves/boat, roughness 0.75-0.95 → the env contribution for rough materials is basically diffuse irradiance from the sky, which is significant but physically reasonable. Keep.

41. `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))` ✓.

42. Potential issue: `(window as any).__ready` set after the first render — done.

One more consideration on the ocean shader: the water's fresnel uses `pow(1.0 - ndv, 5.0)` — at grazing angles (looking at the far ocean) fres → 1 → mostly the sky reflection, which is bright. Near the camera, we see into the water (dark teal). Good.

Also the sky reflection color at grazing angles (R.y ≈ 0) = uSkyHorizon (0xa8c8e2, linear ~0.4,0.58,0.76) → after ACES tone mapping with exposure 0.85, it becomes a medium bright blue. Fog color 0xcfe3ee (linear 0.63,0.79,0.90) applied post-tonemap → brighter. There might be a visible brightness step at the horizon where the fogged ocean meets the sky. To reduce the mismatch, make the fog color slightly darker/bluer? Honestly this is a coin flip. Many three.js scenes have this. Keep it.

Actually, I could reduce the mismatch by making the fog color match the tone-mapped sky horizon approximately. ACES on 0.4,0.58,0.76 with exposure 0.85: ACES output for linear 0.34 (0.4*0.85) → approximately 0.36 in sRGB-ish... The ACES filmic curve in three: ACESFilmicToneMapping multiplies by exposure then applies the RRT/ODT approximation. For input 0.34, the output is roughly 0.3. Then converted to sRGB: 0.3^(1/2.2)*... ≈ 0.58. So the sky horizon is ~sRGB 0.58 gray-blue → 0x94a8b8-ish. The fog color 0xcfe3ee (0.81, 0.89, 0.93 in sRGB) is much brighter. That would create a bright band at the horizon against a darker sky. Hmm, but the Sky addon's actual horizon brightness (with rayleigh scattering) is typically near-white and bright. And the sky's raw radiance can be > 1 → after ACES it saturates to ~0.8-0.9. The Sky addon's horizon color in the official example is quite bright/white.

So fog 0xcfe3ee is fine and probably close.

But wait — I set uSkyHorizon only for the *water reflection*, which is not fog. The fog on the water blends toward fogColor at a distance, so the far ocean tends to 0xcfe3ee, and the sky near the horizon is bright white-ish. Reasonably close. OK.

43. There's one more thing: since fog is applied AFTER the colorspace conversion in three's chunks, the fog color is used as-is (raw linear values → interpreted as sRGB). fog.color = 0xcfe3ee → Color stores linear (0.63, 0.79, 0.90) → applied to sRGB output → appears as 0.63,0.79,0.90 in sRGB, i.e., a light blue. And the sky horizon appears near-white. Slight mismatch but acceptable.

Hmm, actually, let me double check that three's fog uniform is really the linear color. In WebGLRenderer's `refreshFogUniforms`:
```js
function refreshFogUniforms( uniforms, fog ) {
  fog.color.getRGB( uniforms.fogColor.value, getUnlitUniformColorSpace( renderer ) );
  ...
}
```
`getUnlitUniformColorSpace(renderer)` returns the renderer's output color space if... Actually in recent three:
```js
function getUnlitUniformColorSpace( renderer ) {
  if ( renderer.getRenderTarget() === null ) {
    return renderer.outputColorSpace;
  }
  return ColorManagement.workingColorSpace;
}
```
So fogColor is converted to the *output* color space (sRGB) when rendering to the canvas! Great — that means fogColor is in sRGB space, matching the post-colorspace mixing. So the fog color 0xcfe3ee appears exactly as sRGB #cfe3ee. 

So the fog color as authored (sRGB hex) is exactly what you see. Then for the sky to match, we want the sky's tone-mapped horizon to be ~#cfe3ee. The Sky addon's horizon with turbidity 6, rayleigh 1.7... typically bright pale blue-white. #cfe3ee is a light blue. Reasonable.

Similarly, my uSkyHorizon color for the water reflection is passed as a raw THREE.Color → converted via `setValueV3f` with the working color space (linear) — actually for ShaderMaterial uniforms of type Color, the uniform upload uses `color.r,g,b` directly (no conversion). Colors created from hex are converted to working (linear) space at construction. So uSkyHorizon is linear → used in the shader → tone mapped. That's correct for a "lighting" color. ✓

44. The water's tone-mapped sky reflection vs the actual sky: not identical but plausible.

45. `uDeep`/`uShallow` are linear values → tone mapped → correct.

OK, one more: the boat's `rotation.x` sign. Let me double check with the Euler order 'YXZ'. Three's Matrix4.makeRotationFromEuler for order 'YXZ' produces... The Euler docs: rotations are applied in the given order, intrinsically. For 'YXZ', the rotation matrix R = R_y * R_x * R_z? Let me look at the actual code in Matrix4.makeRotationFromEuler for 'YXZ':

```js
if ( euler.order === 'YXZ' ) {
  const ce = c * e, cf = c * f, de = d * e, df = d * f;
  te[0] = ce + df * b;
  te[4] = de * b - cf;
  ...
}
```
Hmm, I'd rather reason: the standard is that the resulting matrix M = R_z? Let me use the known: for order 'XYZ', M = R_x(x) * R_y(y) * R_z(z)? In three's implementation for 'XYZ':
```js
if ( euler.order === 'XYZ' ) {
  const ae = a * e, af = a * f, be = b * e, bf = b * f;
  te[0] = c * e;
  te[4] = -c * f;
  te[8] = d;
  ...
}
```
Let's test with x=90°, y=0, z=0: a=cos(x)=0, b=sin(x)=1, c=cos(y)=1,d=sin(y)=0,e=cos(z)=1,f=sin(z)=0.
te[0] = c*e = 1
te[4] = -c*f = 0
te[8] = d = 0
te[1] = af + be*d = 0*0 + 1*1*0 = 0
te[5] = ae - bf*d = 0*1 - 1*0*0 = 0
te[9] = -b*c = -1*1 = -1
te[2] = bf - ae*d = 0 - 0 = 0
te[6] = be + af*d = 1*1 + 0 = 1
te[10] = a*c = 0

So M = 
[1,0,0]
[0,0,1]
[0,-1,0]
(column-major: te[0],te[1],te[2] = column 0 = (1,0,0); te[4],te[5],te[6] = column 1 = (0,0,1); te[8],te[9],te[10] = column 2 = (0,-1,0)).

So the local +Z axis (0,0,1) maps to column 2 = (0,-1,0) — down! And local +Y (0,1,0) maps to column 1 = (0,0,1) → +Z. Hmm, that means R_x(90°) maps +Z→-Y, which is the standard right-handed rotation about X by +90°: (0,0,1) → (0,-1,0)? Rotation about X by angle θ: y' = y cosθ - z sinθ, z' = y sinθ + z cosθ. For (0,0,1), θ=90: y' = -1, z' = 0. Yes, +Z → -Y. Consistent with what I assumed earlier. ✓ So rotation.x positive → bow (+Z) points down. So for the bow to be up when hF > hB, rotation.x must be negative → `-atan2(hF-hB, 4)`. ✓ Correct.

Now, rotation.z with order 'YXZ' — the Z rotation is applied first (innermost), so it rotates the local axes before pitch/yaw. R = Ry*Rx*Rz. Local +X → Rz(ψ)*(1,0,0) = (cosψ, sinψ, 0), then Rx, then Ry. With ψ positive, +X gets a positive y component. So rotation.z positive raises the +X side. We want the right side (+X local, which is... hmm, "right" in my sampling) — I defined rx = cos(yaw), rz = -sin(yaw), which is the world direction of the local +X. So hR corresponds to the local +X side. If hR > hL, we want the +X side raised → rotation.z = +atan2(hR-hL, 2.4). ✓

Good.

46. `boat.rotation.order = 'YXZ'` set at creation — but `boat.rotation.y = yaw` etc. modify the Euler's y/x/z which are preserved. ✓

47. In `updateBoat`, I compute `dx` and `dz` as the derivatives w.r.t. t of the position. bx = 12 + sin(0.11t)*1.2 → dx/dt = 0.11*1.2*cos(0.11t) ✓. bz = 14 + cos(0.13t)*1.2 → dz/dt = -0.13*1.2*sin(0.13t) ✓.

48. One thing: I should check that the sun's `castShadow` shadow camera covers the boat at (12,14) — yes ±38.

49. `sun.shadow.camera.updateProjectionMatrix()` — the OrthographicCamera type: `sun.shadow.camera` is typed as `OrthographicCamera` in DirectionalLightShadow? `LightShadow<Camera>` — in three's types, `DirectionalLightShadow extends LightShadow<OrthographicCamera>`. So `sun.shadow.camera.left` works ✓.

Hmm, in newer @types/three, `DirectionalLightShadow` is `class DirectionalLightShadow extends LightShadow<OrthographicCamera>`, so `.camera` is OrthographicCamera ✓.

50. `sun.shadow.normalBias` exists ✓.

51. InstancedMesh: `new THREE.InstancedMesh(leafGeo, leafMaterial, leafInstances)` ✓.

52. `leaves.setColorAt(i, c)` — requires the material to support instance colors; MeshStandardMaterial does. ✓

53. In the fragment shader, unused uniform warning — no errors.

54. `float d = length(q);` — shadows nothing.

One risk: the `#include <fog_pars_fragment>` chunk declares `uniform vec3 fogColor; uniform float fogNear; uniform float fogFar; varying float vFogDepth;` and my material has `fog: true`. ✓

Another risk: `#include <fog_vertex>` requires `vFogDepth` declared in the vertex shader — provided by `#include <fog_pars_vertex>` ✓.

55. `uWaves` uniform array of Vector4 with three: WebGLUniforms.setValueV4fArray handles arrays of Vector4? For a uniform of type vec4[4], three's parser creates a "structured" setter for pure arrays: `setValueV4fArray` → yes, it checks `v[0].isVector4`... Actually three's `setValueV4fArray` does:
```js
function setValueV4fArray( gl, v ) {
  const data = flatten( v, this.size, 4 );
  ...
}
```
`flatten` handles arrays of Vector4? It checks `array[0].toArray`? Let me recall `flatten`:
```js
function flatten( array, nBlocks, blockSize ) {
  const firstElem = array[ 0 ];
  if ( firstElem <= 0 || firstElem > 0 ) return array; // number
  ...
  const n = nBlocks * blockSize;
  let r = arrayCacheF32[ n ];
  ...
  if ( nBlocks !== 0 ) {
    firstElem.toArray( r, 0 );
    for ( let i = 1, offset = 0; i !== nBlocks; ++ i ) {
      offset += blockSize;
      array[ i ].toArray( r, offset );
    }
  }
  return r;
}
```
Yes — it handles objects with toArray. ✓

56. `omegaUniform` number[] with `uniform float uOmega[4]` → `setValueV1fArray` with flatten → returns the array itself. ✓

Now the sky: the Sky material has `uniforms` with sunPosition as a Vector3 uniform. Its shader expects a *normalized direction*. The official example uses `sun.setFromSphericalCoords(1, phi, theta)` then `skyUniforms['sunPosition'].value.copy(sun)`. ✓

Also the PMREM env generation with the Sky: the official example does `renderTarget = pmremGenerator.fromScene(sky)` — with a Mesh. Since I use a scene, fine.

Let me finalize a detail: after generating PMREM from envScene, the sky is in envScene; then `scene.add(sky)` moves it. ✓

Also, the sky mesh has `frustumCulled` default true with a BoxGeometry — boundingSphere radius = sqrt(3)/2 * 1 scaled by 420... The geometry is a unit box, and the mesh scale is 420, so the bounding sphere radius = 0.866*420 = 364. The camera is inside; frustum culling should keep it (the sphere intersects the frustum). ✓

Alright. Also the sky's material `depthWrite: false, side: BackSide` — rendering it in the opaque pass with the default render order. It's drawn first (it's added first? no — I add sky after the env generation, but before the lights/island). Actually I add `sky` to the scene right after the PMREM block, so it's added first → drawn first among opaque objects. depthWrite false, so it doesn't occlude. ✓

Now: since the sky has depthWrite false but depthTest true, and it's drawn first with a cleared depth buffer, everything renders over it. ✓

Final touch: the boat hull is white and the sun is behind-left. Fine.

Let me also verify the ocean plane's initial geometry orientation gives correct FrontSide facing up: after rotateX(-π/2), the normal is +Y and the winding is such that front faces are visible from above. Three's PlaneGeometry has CCW winding facing +Z; rotating the geometry preserves the winding relative to the transformed normal, so the front face is up. ✓

Also — the ocean mesh has `receiveShadow = false`, but its ShaderMaterial doesn't support shadows anyway.

I think we're good. Let me also handle `window.innerWidth` at module load. Fine.

One more potential strict-TS issue: `const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;` then `skyUniforms['turbidity'].value = 6.0;` — the index signature returns IUniform, `.value` is any → assignment OK ✓.

And `sky.material` — if the typings declare `Sky extends Mesh<BoxGeometry, ShaderMaterial>`, then `sky.material` is ShaderMaterial and the cast is a no-op. Fine.

If the typings are missing for 'three/addons/objects/Sky.js', tsc would error on the import. The prompt implies addons are available. OK.

Let me write the final code with the corrected camera far/sky scale.

Also, should I worry that `scene.environment` makes the ocean... no, the ocean is a ShaderMaterial (no env).

One last: `updateLeaves` uses `Math.random()` for phase — fine.

Also `smoothstep` helper conflicts with nothing.

Let me also double check the island geometry's y-clamp: `Math.max(-40, h)` ✓.

Also the island plane is 76x76 with 168 segments → cell size 0.45 → the island's shoreline is well resolved. 168*168 = 28k verts, 56k tris. Fine.

Everything checks out. Write final code.

Actually, one issue with the foam shore ring: `uShoreRadius = 15.5`, ring = smoothstep(23, 14.5, d) → 1 when d < 14.5, 0 when d > 23. But the water at d < 15.5 is covered by the island — the foam there is hidden except where the waves go above the island height near the shore. Fine, the foam appears in the 15.5-23 band. Good.

Also the wave crest foam uses vH which ranges ±0.95; smoothstep(0.42, 0.92, vH) → foam on crests above 0.42. Good, visible foam on crests.

Final code now.

One more consideration: `camera.lookAt(0, 2, 0)` inside the loop — that's fine and keeps the view.

I'll also add a subtle sun lens flare? No, skip.

Write it.```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

/* ------------------------------------------------------------------ */
/*  Renderer / Scene / Camera                                          */
/* ------------------------------------------------------------------ */

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.85;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xcfe3ee, 55, 235);

const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.5, 1500);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

/* ------------------------------------------------------------------ */
/*  Sun direction                                                      */
/* ------------------------------------------------------------------ */

const sunDir = new THREE.Vector3()
  .setFromSphericalCoords(
    1,
    THREE.MathUtils.degToRad(90 - 18),
    THREE.MathUtils.degToRad(215)
  )
  .normalize();

/* ------------------------------------------------------------------ */
/*  Sky                                                                */
/* ------------------------------------------------------------------ */

const sky = new Sky();
sky.scale.setScalar(600);
const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;
skyUniforms['turbidity'].value = 6.0;
skyUniforms['rayleigh'].value = 1.7;
skyUniforms['mieCoefficient'].value = 0.006;
skyUniforms['mieDirectionalG'].value = 0.82;
skyUniforms['sunPosition'].value.copy(sunDir);

// Derive a PBR environment map from the sky.
{
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.add(sky);
  const rt = pmrem.fromScene(envScene, 0, 1, 1000);
  scene.environment = rt.texture;
  pmrem.dispose();
}
scene.add(sky);

/* ------------------------------------------------------------------ */
/*  Lights                                                             */
/* ------------------------------------------------------------------ */

const sun = new THREE.DirectionalLight(0xfff1d8, 3.0);
sun.position.copy(sunDir).multiplyScalar(95);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38;
sun.shadow.camera.right = 38;
sun.shadow.camera.top = 38;
sun.shadow.camera.bottom = -38;
sun.shadow.camera.near = 10;
sun.shadow.camera.far = 220;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.035;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
sun.target.position.set(0, 0, 0);
sun.target.updateMatrixWorld();
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xa9d4ff, 0x2d4a38, 0.45);
scene.add(hemi);

/* ------------------------------------------------------------------ */
/*  Wave definition (shared by GLSL + JavaScript)                      */
/* ------------------------------------------------------------------ */

interface WaveParam {
  dx: number;
  dz: number;
  k: number;
  amp: number;
  omega: number;
}

const WAVE_DEFS: Array<{ dx: number; dz: number; len: number; amp: number }> = [
  { dx: 0.95, dz: 0.31, len: 46.0, amp: 0.45 },
  { dx: -0.53, dz: 0.85, len: 25.0, amp: 0.28 },
  { dx: 0.30, dz: -0.95, len: 13.0, amp: 0.15 },
  { dx: 0.88, dz: 0.47, len: 7.5, amp: 0.07 },
];

const WAVES: WaveParam[] = WAVE_DEFS.map((d) => {
  const l = Math.hypot(d.dx, d.dz);
  const k = (Math.PI * 2) / d.len;
  return { dx: d.dx / l, dz: d.dz / l, k, amp: d.amp, omega: Math.sqrt(9.81 * k) };
});

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i];
    h += w.amp * Math.sin(w.k * (w.dx * x + w.dz * z) - w.omega * t);
  }
  return h;
}

const waveUniform: THREE.Vector4[] = WAVES.map(
  (w) => new THREE.Vector4(w.dx, w.dz, w.k, w.amp)
);
const omegaUniform: number[] = WAVES.map((w) => w.omega);

/* ------------------------------------------------------------------ */
/*  Ocean                                                              */
/* ------------------------------------------------------------------ */

const ISLAND_RADIUS = 15.5;

const oceanGeometry = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeometry.rotateX(-Math.PI / 2);

const oceanVertexShader = /* glsl */ `
uniform float uTime;
uniform vec4 uWaves[4];
uniform float uOmega[4];

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vH;

#include <fog_pars_vertex>

void main() {
  vec2 p = position.xz;
  float h = 0.0;
  vec2 slope = vec2(0.0);
  vec2 shift = vec2(0.0);

  for (int i = 0; i < 4; i++) {
    vec2 dir = uWaves[i].xy;
    float k = uWaves[i].z;
    float amp = uWaves[i].w;
    float phase = k * dot(dir, p) - uOmega[i] * uTime;
    float s = sin(phase);
    float c = cos(phase);
    h += amp * s;
    slope += amp * k * dir * c;
    shift += dir * (amp * 0.5 * c);
  }

  vec3 wp = vec3(position.x + shift.x, h, position.z + shift.y);
  vWorld = wp;
  vH = h;
  vNormalW = normalize(vec3(-slope.x, 1.0, -slope.y));

  vec4 mvPosition = modelViewMatrix * vec4(wp, 1.0);
  gl_Position = projectionMatrix * mvPosition;

  #include <fog_vertex>
}
`;

const oceanFragmentShader = /* glsl */ `
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uSkyZenith;
uniform vec3 uSkyHorizon;
uniform vec3 uSunColor;
uniform float uShoreRadius;

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vH;

#include <fog_pars_fragment>

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 345.45));
  p += dot(p, p + 34.345);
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
  vec2 q = vWorld.xz;
  float t = uTime;

  vec3 N = normalize(vNormalW);

  // fine ripple detail, normals only
  vec2 s1 = vec2(0.82, 0.57);
  vec2 s2 = vec2(-0.45, 0.89);
  vec2 s3 = vec2(0.96, -0.28);
  float k1 = 1.15, k2 = 2.35, k3 = 3.90;
  float a1 = 0.050, a2 = 0.026, a3 = 0.013;
  vec2 dslope = vec2(0.0);
  dslope += a1 * k1 * s1 * cos(k1 * dot(s1, q) - 3.36 * t);
  dslope += a2 * k2 * s2 * cos(k2 * dot(s2, q) - 4.80 * t);
  dslope += a3 * k3 * s3 * cos(k3 * dot(s3, q) - 6.18 * t);
  N = normalize(N + vec3(-dslope.x, 0.0, -dslope.y));

  vec3 V = normalize(cameraPosition - vWorld);
  float ndv = clamp(dot(N, V), 0.0, 1.0);
  float fres = clamp(0.025 + 0.975 * pow(1.0 - ndv, 5.0), 0.0, 1.0);

  // sky reflection
  vec3 R = reflect(-V, N);
  R.y = abs(R.y);
  float ry = clamp(R.y, 0.0, 1.0);
  vec3 skyCol = mix(uSkyHorizon, uSkyZenith, pow(ry, 0.42));
  float sunAlign = max(dot(R, uSunDir), 0.0);
  skyCol += uSunColor * pow(sunAlign, 10.0) * 0.30;
  skyCol += uSunColor * pow(sunAlign, 900.0) * 7.0;

  // water body
  float hf = clamp(vH * 0.75 + 0.45, 0.0, 1.0);
  vec3 waterCol = mix(uDeep, uShallow, hf * hf);

  vec3 col = mix(waterCol, skyCol, fres);

  // sun specular
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N, H), 0.0), 420.0);
  col += uSunColor * spec * 3.0;

  // foam
  float crestMask = smoothstep(0.42, 0.92, vH);
  float nA = vnoise(q * 1.6 + vec2(t * 0.16, -t * 0.12));
  float crestFoam = crestMask * smoothstep(0.42, 0.85, nA);

  float d = length(q);
  float ring = smoothstep(uShoreRadius + 7.5, uShoreRadius - 1.0, d);
  float nB = vnoise(q * 0.9 + vec2(-t * 0.28, t * 0.21));
  float wavePulse = 0.5 + 0.5 * sin(d * 1.35 - t * 2.4);
  float shoreFoam = ring * smoothstep(0.30, 0.80, nB * 0.75 + wavePulse * 0.55);

  float foam = clamp(crestFoam * 0.85 + shoreFoam, 0.0, 1.0);
  col = mix(col, vec3(0.93, 0.96, 0.97), foam * 0.88);

  gl_FragColor = vec4(col, 1.0);

  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
`;

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uWaves: { value: waveUniform },
    uOmega: { value: omegaUniform },
    uSunDir: { value: sunDir.clone() },
    uDeep: { value: new THREE.Color(0x04182b) },
    uShallow: { value: new THREE.Color(0x1d7f8c) },
    uSkyZenith: { value: new THREE.Color(0x2f6fb5) },
    uSkyHorizon: { value: new THREE.Color(0xa8c8e2) },
    uSunColor: { value: new THREE.Color(0xffd9a8) },
    uShoreRadius: { value: ISLAND_RADIUS },
  },
  vertexShader: oceanVertexShader,
  fragmentShader: oceanFragmentShader,
  fog: true,
  side: THREE.FrontSide,
});

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
ocean.receiveShadow = false;
scene.add(ocean);

/* ------------------------------------------------------------------ */
/*  Island                                                             */
/* ------------------------------------------------------------------ */

const ISLAND_PEAK = 9.0;

function smoothstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const t = r / ISLAND_RADIUS;

  let base: number;
  if (t < 1) {
    base = ISLAND_PEAK * Math.pow(1 - t * t, 1.25);
  } else {
    base = -1.2 - (r - ISLAND_RADIUS) * 2.2;
  }

  const mask = Math.max(0, 1 - Math.pow(t, 3.0));
  const n =
    1.75 * Math.sin(x * 0.24 + 1.3) * Math.cos(z * 0.21 - 0.6) +
    1.00 * Math.sin(x * 0.51 - z * 0.47 + 2.2) +
    0.45 * Math.sin(x * 1.05 + z * 0.93 + 0.4);

  return base + n * mask * 0.9;
}

function islandSlope(x: number, z: number): number {
  const e = 0.9;
  const dx = (islandHeight(x + e, z) - islandHeight(x - e, z)) / (2 * e);
  const dz = (islandHeight(x, z + e) - islandHeight(x, z - e)) / (2 * e);
  return Math.hypot(dx, dz);
}

const islandGeometry = new THREE.PlaneGeometry(76, 76, 168, 168);
islandGeometry.rotateX(-Math.PI / 2);
{
  const pos = islandGeometry.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);

  const sand = new THREE.Color(0xdbc99b);
  const wetSand = new THREE.Color(0xb9a878);
  const grass = new THREE.Color(0x4d8a36);
  const rock = new THREE.Color(0x6f6a60);
  const tmp = new THREE.Color();

  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    const h = islandHeight(x, z);
    pos.setY(i, Math.max(-40, h));

    const slope = islandSlope(x, z);
    const grain = 0.5 + 0.5 * Math.sin(x * 3.1 + z * 2.7 + Math.sin(x * 1.7));

    tmp.copy(wetSand).lerp(sand, smoothstep(0.05, 1.1, h));
    tmp.lerp(grass, smoothstep(1.1, 3.4, h));
    const rockAmt = Math.max(smoothstep(6.2, 9.2, h), smoothstep(0.85, 1.7, slope));
    tmp.lerp(rock, rockAmt * 0.9);

    const shade = 0.88 + 0.12 * grain;
    colors[i * 3 + 0] = tmp.r * shade;
    colors[i * 3 + 1] = tmp.g * shade;
    colors[i * 3 + 2] = tmp.b * shade;
  }

  islandGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  islandGeometry.computeVertexNormals();
}

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0,
});

const island = new THREE.Mesh(islandGeometry, islandMaterial);
island.receiveShadow = true;
island.castShadow = true;
scene.add(island);

/* ------------------------------------------------------------------ */
/*  Palm trees                                                         */
/* ------------------------------------------------------------------ */

interface PalmTree {
  x: number;
  z: number;
  y: number;
  rot: number;
  crown: THREE.Vector3;
}

const palms: PalmTree[] = [];
const palmGroup = new THREE.Group();
scene.add(palmGroup);

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a6a44,
  roughness: 0.95,
  metalness: 0.0,
});

const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0x2f7a33,
  roughness: 0.75,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

function makeTrunkGeometry(height: number, lean: number): THREE.BufferGeometry {
  const pts: THREE.Vector3[] = [];
  const n = 6;
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    pts.push(new THREE.Vector3(Math.sin(u * Math.PI * 0.5) * lean * (u * u), u * height, 0));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  return new THREE.TubeGeometry(curve, 14, 0.22, 7, false);
}

function makeLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.55, 3.2, 3, 10);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const t = (y + 1.6) / 3.2;
    const taper = Math.sin(Math.PI * Math.pow(t, 0.8));
    pos.setXYZ(i, x * (0.35 + 1.15 * taper), 0.95 * t - 1.55 * t * t, t * 3.2);
  }
  geo.computeVertexNormals();
  return geo;
}

const PALM_COUNT = 8;
const LEAVES_PER_PALM = 9;
const leafInstances = PALM_COUNT * LEAVES_PER_PALM;

interface LeafInstance {
  crown: THREE.Vector3;
  yaw: number;
  pitch: number;
  phase: number;
  scale: number;
}

const leafData: LeafInstance[] = [];
const trunkGeoCache: THREE.BufferGeometry[] = [];
const leafGeo = makeLeafGeometry();

for (let i = 0; i < PALM_COUNT; i++) {
  const ang = (i / PALM_COUNT) * Math.PI * 2 + 0.4;
  const rad = 6.5 + (i % 4) * 1.9;
  const x = Math.cos(ang) * rad;
  const z = Math.sin(ang) * rad;
  const y = islandHeight(x, z);
  const rot = ang + 0.6 + (i % 3) * 0.35;
  const height = 5.6 + (i % 3) * 0.9;
  const lean = 0.9 + (i % 2) * 0.7;

  const trunkGeo = makeTrunkGeometry(height, lean);
  trunkGeoCache.push(trunkGeo);
  const trunk = new THREE.Mesh(trunkGeo, trunkMaterial);
  trunk.position.set(x, y - 0.15, z);
  trunk.rotation.y = rot;
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  palmGroup.add(trunk);

  const tipLocal = new THREE.Vector3(Math.sin(Math.PI * 0.5) * lean, height, 0);
  const crown = new THREE.Vector3(
    x + tipLocal.x * Math.cos(rot),
    y - 0.15 + tipLocal.y,
    z - tipLocal.x * Math.sin(rot)
  );
  palms.push({ x, z, y, rot, crown });

  for (let j = 0; j < LEAVES_PER_PALM; j++) {
    const yaw = (j / LEAVES_PER_PALM) * Math.PI * 2 + i * 0.7 + (j % 2) * 0.25;
    const pitch = -0.18 + ((j * 37 + i * 13) % 10) * 0.045;
    leafData.push({
      crown: crown.clone(),
      yaw,
      pitch,
      phase: Math.random() * Math.PI * 2,
      scale: 0.85 + ((j * 17 + i * 7) % 10) * 0.035,
    });
  }
}

const leaves = new THREE.InstancedMesh(leafGeo, leafMaterial, leafInstances);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
{
  const c = new THREE.Color();
  for (let i = 0; i < leafInstances; i++) {
    const v = 0.82 + Math.random() * 0.35;
    c.setRGB(0.16 * v, 0.46 * v, 0.18 * v);
    leaves.setColorAt(i, c);
  }
  if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
}
scene.add(leaves);

/* ------------------------------------------------------------------ */
/*  Boat                                                               */
/* ------------------------------------------------------------------ */

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
boat.position.set(12, 0, 14);
scene.add(boat);

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0xf1efe6,
  roughness: 0.42,
  metalness: 0.06,
});
const woodMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a5a33,
  roughness: 0.72,
  metalness: 0.0,
});
const metalMaterial = new THREE.MeshStandardMaterial({
  color: 0xd6d9dd,
  roughness: 0.35,
  metalness: 0.75,
});
const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xf6f2e6,
  roughness: 0.92,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const hullGeo = new THREE.SphereGeometry(1, 28, 20);
hullGeo.scale(1.0, 0.55, 2.2);
const hull = new THREE.Mesh(hullGeo, hullMaterial);
hull.position.set(0, 0.2, 0);
boat.add(hull);

const deckGeo = new THREE.SphereGeometry(1, 20, 12);
deckGeo.scale(0.94, 0.11, 2.05);
const deck = new THREE.Mesh(deckGeo, woodMaterial);
deck.position.set(0, 0.62, 0);
boat.add(deck);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.55, 1.35), hullMaterial);
cabin.position.set(0, 0.92, -0.35);
boat.add(cabin);

const roof = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.1, 1.5), woodMaterial);
roof.position.set(0, 1.21, -0.35);
boat.add(roof);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.065, 4.4, 8), metalMaterial);
mast.position.set(0, 2.85, 0.3);
boat.add(mast);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.9, 8), metalMaterial);
boom.position.set(0, 1.25, -0.65);
boom.rotation.x = Math.PI / 2;
boat.add(boom);

function makeSailGeometry(): THREE.BufferGeometry {
  const N = 8;
  const M = 10;
  const positions: number[] = [];
  const indices: number[] = [];

  const A = new THREE.Vector3(0, 0, 0);
  const B = new THREE.Vector3(0, 3.75, 0);
  const C = new THREE.Vector3(0, 0, -1.85);

  for (let j = 0; j <= M; j++) {
    const v = j / M;
    for (let i = 0; i <= N; i++) {
      const u = i / N;
      const px = 0.42 * Math.sin(Math.PI * u) * (1 - v * 0.45);
      const py = A.y + v * (B.y - A.y) + u * (1 - v) * (C.y - A.y);
      const pz = A.z + v * (B.z - A.z) + u * (1 - v) * (C.z - A.z);
      positions.push(px, py, pz);
    }
  }

  for (let j = 0; j < M; j++) {
    for (let i = 0; i < N; i++) {
      const a = j * (N + 1) + i;
      const b = a + 1;
      const c = a + (N + 1);
      const d = c + 1;
      indices.push(a, c, b, b, c, d);
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

const sail = new THREE.Mesh(makeSailGeometry(), sailMaterial);
sail.position.set(0, 0.95, 0.3);
boat.add(sail);

boat.traverse((obj: THREE.Object3D) => {
  const mesh = obj as THREE.Mesh;
  if (mesh.isMesh) {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
  }
});

/* ------------------------------------------------------------------ */
/*  Animation                                                          */
/* ------------------------------------------------------------------ */

const clock = new THREE.Clock();
let waveTime = 0;
let ready = false;

const tmpMatrix = new THREE.Matrix4();
const tmpQuat = new THREE.Quaternion();
const tmpEuler = new THREE.Euler(0, 0, 0, 'YXZ');
const tmpScale = new THREE.Vector3(1, 1, 1);

function updateLeaves(t: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const d = leafData[i];
    const swayYaw = Math.sin(t * 1.5 + d.phase) * 0.11;
    const swayPitch = Math.sin(t * 1.1 + d.phase * 1.7) * 0.08;

    tmpEuler.set(d.pitch + swayPitch, d.yaw + swayYaw, 0);
    tmpQuat.setFromEuler(tmpEuler);
    tmpScale.set(d.scale, d.scale, d.scale);
    tmpMatrix.compose(d.crown, tmpQuat, tmpScale);
    leaves.setMatrixAt(i, tmpMatrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

function updateBoat(t: number): void {
  const bx = 12 + Math.sin(t * 0.11) * 1.2;
  const bz = 14 + Math.cos(t * 0.13) * 1.2;

  const dx = Math.cos(t * 0.11) * 0.11 * 1.2;
  const dz = -Math.sin(t * 0.13) * 0.13 * 1.2;
  const yaw = Math.atan2(dx, dz);

  const fx = Math.sin(yaw);
  const fz = Math.cos(yaw);
  const rx = Math.cos(yaw);
  const rz = -Math.sin(yaw);

  const hF = heightAt(bx + fx * 2.0, bz + fz * 2.0, t);
  const hB = heightAt(bx - fx * 2.0, bz - fz * 2.0, t);
  const hR = heightAt(bx + rx * 1.2, bz + rz * 1.2, t);
  const hL = heightAt(bx - rx * 1.2, bz - rz * 1.2, t);
  const hC = heightAt(bx, bz, t);

  boat.position.set(bx, hC + 0.2, bz);
  boat.rotation.y = yaw;
  boat.rotation.x = -Math.atan2(hF - hB, 4.0);
  boat.rotation.z = Math.atan2(hR - hL, 2.4);
}

/* ------------------------------------------------------------------ */
/*  Resize + loop                                                      */
/* ------------------------------------------------------------------ */

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;

  (oceanMaterial.uniforms['uTime'] as THREE.IUniform).value = waveTime;

  updateBoat(waveTime);
  updateLeaves(waveTime);

  camera.lookAt(0, 2, 0);

  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});

/* ------------------------------------------------------------------ */
/*  Test hooks                                                         */
/* ------------------------------------------------------------------ */

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => heightAt(x, z, t),
  time: (): number => waveTime,
};
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__sun = sun;
```