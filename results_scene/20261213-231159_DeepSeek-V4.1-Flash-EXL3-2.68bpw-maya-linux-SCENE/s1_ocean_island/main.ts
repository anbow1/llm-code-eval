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
