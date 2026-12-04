```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ============================================================
   Tropical island + rocking sailboat — single-file scene
   ============================================================ */

// ---------- deterministic rng / noise ----------
let seed = 1234567;
function rnd(): number {
  seed = (seed * 16807) % 2147483647;
  return (seed - 1) / 2147483646;
}
function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
function valueNoise(x: number, y: number): number {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi), b = hash2(xi + 1, yi), c = hash2(xi, yi + 1), d = hash2(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function smoothstep(e0: number, e1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return t * t * (3 - 2 * t);
}

// ---------- wave field (shared JS/GLSL) ----------
interface WaveDef { dx: number; dz: number; k: number; a: number; w: number }
const WAVES: WaveDef[] = [
  { dx: 1.0, dz: 0.35, k: 0.209, a: 0.36, w: 1.05 },
  { dx: -0.55, dz: 1.0, k: 0.483, a: 0.22, w: 1.55 },
  { dx: 0.8, dz: -0.62, k: 0.74, a: 0.13, w: 2.10 },
  { dx: 0.22, dz: -1.0, k: 0.131, a: 0.28, w: 0.82 },
];
for (const w of WAVES) {
  const l = Math.hypot(w.dx, w.dz);
  w.dx /= l; w.dz /= l;
}
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) h += w.a * Math.sin((w.dx * x + w.dz * z) * w.k + t * w.w);
  return h;
}

// ---------- island height field ----------
const ISLAND_R = 20.0;
const ISLAND_PEAK = 9.0;
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const fall = Math.max(0, 1 - (r * r) / (ISLAND_R * ISLAND_R));
  const n = valueNoise(x * 0.16 + 7.3, z * 0.16 + 2.9) * 0.6
          + valueNoise(x * 0.45 + 11.1, z * 0.45 + 5.7) * 0.4;
  const base = ISLAND_PEAK * Math.pow(fall, 1.25) - 1.8;
  return base * (0.82 + 0.36 * n) + (valueNoise(x * 0.9 + 3.7, z * 0.9 + 8.1) - 0.5) * 0.55;
}
function islandVertexColor(x: number, z: number, y: number, slope: number): THREE.Color {
  const n = valueNoise(x * 0.5 + 9.2, z * 0.5 + 4.4);
  const c = new THREE.Color();
  if (y < 1.3) {
    const wet = smoothstep(0.75, 0.0, y);
    c.setHex(0xe9d6a3).lerp(new THREE.Color(0xcbb784), wet);
  } else {
    const gBase = new THREE.Color(0x2e7d3d);
    const gBright = new THREE.Color(0x67aa55);
    const g = gBase.clone().lerp(gBright, n);
    const rock = new THREE.Color(0x7f7a6e).lerp(new THREE.Color(0x59544c), smoothstep(3.5, 7.5, y));
    const rockAmt = Math.max(smoothstep(0.75, 1.35, slope), smoothstep(5.4, 7.2, y));
    c.copy(g).lerp(rock, Math.min(1, rockAmt));
    c.lerp(new THREE.Color(0xe7d5a2), 1 - smoothstep(0.95, 1.9, y));
  }
  const v = 0.9 + 0.2 * valueNoise(x * 1.5 + 3.0, z * 1.5 + 8.0);
  c.multiplyScalar(v);
  return c;
}

// ---------- renderer / scene / camera ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.58;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xc6d6e4, 70, 225);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 2500);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

// ---------- sun / sky ----------
const elev = THREE.MathUtils.degToRad(32);
const azim = THREE.MathUtils.degToRad(140);
const sunDir = new THREE.Vector3().setFromSphericalCoords(1, Math.PI / 2 - elev, azim);

const sky = new Sky();
sky.scale.setScalar(900);
const skyU = (sky.material as THREE.ShaderMaterial).uniforms;
skyU['turbidity'].value = 6.5;
skyU['rayleigh'].value = 1.6;
skyU['mieCoefficient'].value = 0.005;
skyU['mieDirectionalG'].value = 0.85;
skyU['sunPosition'].value.copy(sunDir);
scene.add(sky);

const sun = new THREE.DirectionalLight(0xfff1d6, 2.8);
sun.position.copy(sunDir).multiplyScalar(130);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -42;
sun.shadow.camera.right = 42;
sun.shadow.camera.top = 42;
sun.shadow.camera.bottom = -42;
sun.shadow.camera.near = 20;
sun.shadow.camera.far = 280;
sun.shadow.bias = -0.00035;
sun.shadow.normalBias = 0.7;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbcd7ea, 0x5c6b4e, 0.6);
scene.add(hemi);

// environment (PMREM from the same sky) for nicer PBR
{
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  const envSky = new Sky();
  envSky.scale.setScalar(800);
  const envU = (envSky.material as THREE.ShaderMaterial).uniforms;
  envU['turbidity'].value = 6.5;
  envU['rayleigh'].value = 1.6;
  envU['mieCoefficient'].value = 0.005;
  envU['mieDirectionalG'].value = 0.85;
  envU['sunPosition'].value.copy(sunDir);
  envScene.add(envSky);
  scene.environment = pmrem.fromScene(envScene, 0.05).texture;
  pmrem.dispose();
}

// ---------- ocean ----------
const oceanUniforms = THREE.UniformsUtils.merge([
  THREE.UniformsLib.fog,
  {
    uTime: { value: 0 },
    uDeepColor: { value: new THREE.Color(0x083a5a) },
    uShallowColor: { value: new THREE.Color(0x2ea89b) },
    uSkyHorizon: { value: new THREE.Color(0xd9ecf3) },
    uSkyZenith: { value: new THREE.Color(0x3d7bc2) },
    uSunDir: { value: new THREE.Vector3().copy(sunDir) },
    uSunColor: { value: new THREE.Color(0xffe9c4) },
    uFoamColor: { value: new THREE.Color(0xf3fbf6) },
  },
]);

const oceanGeo = new THREE.PlaneGeometry(420, 420, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);

const oceanMat = new THREE.ShaderMaterial({
  uniforms: oceanUniforms,
  fog: true,
  vertexShader: `
    uniform float uTime;
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    varying float vHeight;
    #include <fog_pars_vertex>

    float wv(vec2 p, vec2 d, float k, float a, float w, float t) {
      return a * sin(dot(d, p) * k + t * w);
    }
    vec2 wvGrad(vec2 p, vec2 d, float k, float a, float w, float t) {
      float c = cos(dot(d, p) * k + t * w);
      return d * (a * c * k);
    }
    void main() {
      vec3 pos = position;
      float t = uTime;
      vec2 d1 = normalize(vec2(1.0, 0.35));
      vec2 d2 = normalize(vec2(-0.55, 1.0));
      vec2 d3 = normalize(vec2(0.8, -0.62));
      vec2 d4 = normalize(vec2(0.22, -1.0));
      float h = wv(pos.xz, d1, 0.209, 0.36, 1.05, t)
              + wv(pos.xz, d2, 0.483, 0.22, 1.55, t)
              + wv(pos.xz, d3, 0.74, 0.13, 2.10, t)
              + wv(pos.xz, d4, 0.131, 0.28, 0.82, t);
      vec2 g = wvGrad(pos.xz, d1, 0.209, 0.36, 1.05, t)
              + wvGrad(pos.xz, d2, 0.483, 0.22, 1.55, t)
              + wvGrad(pos.xz, d3, 0.74, 0.13, 2.10, t)
              + wvGrad(pos.xz, d4, 0.131, 0.28, 0.82, t);
      pos.y = h;
      vNormal = normalize(vec3(-g.x, 1.0, -g.y));
      vHeight = h;
      vec4 worldPos = modelMatrix * vec4(pos, 1.0);
      vWorldPos = worldPos.xyz;
      vec4 mvPosition = viewMatrix * worldPos;
      gl_Position = projectionMatrix * mvPosition;
      #include <fog_vertex>
    }
  `,
  fragmentShader: `
    uniform vec3 uDeepColor;
    uniform vec3 uShallowColor;
    uniform vec3 uSkyHorizon;
    uniform vec3 uSkyZenith;
    uniform vec3 uSunDir;
    uniform vec3 uSunColor;
    uniform vec3 uFoamColor;
    uniform float uTime;
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    varying float vHeight;
    #include <fog_pars_fragment>

    void main() {
      vec3 V = normalize(cameraPosition - vWorldPos);
      vec3 N = normalize(vNormal);
      N.x += 0.10 * sin(vWorldPos.x * 1.9 + uTime * 1.9)
           + 0.05 * sin(vWorldPos.x * 0.6 + vWorldPos.z * 1.4 + uTime * 1.15);
      N.z += 0.10 * sin(vWorldPos.z * 2.2 - uTime * 1.6);
      N = normalize(N);

      float dist = length(vWorldPos.xz);
      float shore = 1.0 - smoothstep(9.0, 26.0, dist);
      float hNorm = clamp(vHeight * 0.55 + 0.5, 0.0, 1.0);
      vec3 base = mix(uDeepColor, uShallowColor, clamp(shore * 0.9 + hNorm * 0.22, 0.0, 1.0));

      vec3 R = reflect(-V, N);
      R.y = abs(R.y);
      vec3 skyCol = mix(uSkyHorizon, uSkyZenith, pow(clamp(R.y, 0.0, 1.0), 0.55));
      float F = 0.03 + 0.97 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
      vec3 col = mix(base, skyCol, F * 0.82);

      vec3 H = normalize(V + uSunDir);
      float nzH = max(dot(N, H), 0.0);
      float spec = pow(nzH, 300.0) * 2.6;
      float sheen = pow(nzH, 28.0) * 0.10;
      col += uSunColor * (spec + sheen);

      float shoreBand = (1.0 - smoothstep(17.0, 23.5, dist)) * (0.6 + 0.4 * sin(dist * 2.6 - uTime * 2.4));
      float crest = smoothstep(0.58, 0.9, vHeight) * 0.8;
      float speckle = fract(sin(dot(floor(vWorldPos.xz * 1.7), vec2(12.9898, 78.233))) * 43758.5453);
      float foam = clamp(shoreBand + crest * (0.5 + 0.45 * speckle) + crest * 0.3, 0.0, 1.0);
      col = mix(col, uFoamColor, foam * 0.85);

      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      #include <fog_fragment>
    }
  `,
  side: THREE.FrontSide,
});
const ocean = new THREE.Mesh(oceanGeo, oceanMat);
ocean.frustumCulled = false;
scene.add(ocean);

// ---------- island ----------
const isGeo = new THREE.PlaneGeometry(56, 56, 130, 130);
isGeo.rotateX(-Math.PI / 2);
{
  const pos = isGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    pos.setY(i, islandHeight(pos.getX(i), pos.getZ(i)));
  }
  isGeo.computeVertexNormals();
  const cols = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i), y = pos.getY(i);
    const e = 0.55;
    const sx = (islandHeight(x + e, z) - islandHeight(x - e, z)) / (2 * e);
    const sz = (islandHeight(x, z + e) - islandHeight(x, z - e)) / (2 * e);
    const slope = Math.hypot(sx, sz);
    const c = islandVertexColor(x, z, y, slope);
    cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b;
  }
  isGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
}
const islandMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0 });
islandMat.envMapIntensity = 0.45;
const island = new THREE.Mesh(isGeo, islandMat);
island.receiveShadow = true;
island.castShadow = true;
scene.add(island);

// ---------- rocks ----------
const rockMats = [
  new THREE.MeshStandardMaterial({ color: 0x7e7b72, roughness: 0.95, flatShading: true }),
  new THREE.MeshStandardMaterial({ color: 0x6f6a62, roughness: 0.95, flatShading: true }),
];
rockMats.forEach(m => (m.envMapIntensity = 0.4));
{
  for (let i = 0; i < 6; i++) {
    const m = new THREE.Mesh(new THREE.DodecahedronGeometry(1, 0), rockMats[i % 2]);
    const angle = rnd() * Math.PI * 2;
    const rad = 3 + rnd() * 10;
    const rx = Math.cos(angle) * rad, rz = Math.sin(angle) * rad;
    const s = 0.5 + rnd() * 1.1;
    m.scale.set(s * (0.7 + rnd() * 0.6), s * (0.5 + rnd() * 0.5), s * (0.7 + rnd() * 0.6));
    m.position.set(rx, islandHeight(rx, rz) + 0.05, rz);
    m.rotation.set(rnd() * 0.6, rnd() * Math.PI * 2, rnd() * 0.6);
    m.castShadow = true;
    m.receiveShadow = true;
    scene.add(m);
  }
}

// ---------- palms ----------
const TRUNK_BEND = 1.35;
function buildTrunkGeometry(): THREE.BufferGeometry {
  const geo = new THREE.CylinderGeometry(0.16, 0.32, 1.0, 10, 8);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const cols = new Float32Array(pos.count * 3);
  const colA = new THREE.Color(0x8a6a48), colB = new THREE.Color(0x5e4530);
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i);
    const ny = y + 0.5;
    const x0 = pos.getX(i), z = pos.getZ(i);
    const x = x0 + TRUNK_BEND * ny * ny;
    const band = 0.5 + 0.5 * Math.sin(ny * 26.0);
    const shade = 0.82 + 0.18 * band;
    const c = colA.clone().lerp(colB, 0.35 + 0.35 * band).multiplyScalar(shade);
    pos.setXYZ(i, x, y, z);
    cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  geo.computeVertexNormals();
  return geo;
}
const trunkGeo = buildTrunkGeometry();
const trunkMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, metalness: 0 });
trunkMat.envMapIntensity = 0.4;

const PALMS: Array<[number, number, number]> = [
  [6.5, -4.5, 4.6],
  [-7.0, 2.2, 5.2],
  [1.8, 6.6, 4.2],
  [-3.4, -6.4, 5.0],
  [8.8, 3.2, 4.4],
  [-1.2, -8.6, 4.9],
];

interface LeafData {
  crown: THREE.Vector3;
  yaw: number;
  pitch: number;
  len: number;
  phase: number;
  palmPhase: number;
}
const leafData: LeafData[] = [];
const coconutSpots: THREE.Vector3[] = [];

{
  for (const [px, pz, trunkH] of PALMS) {
    const py = islandHeight(px, pz) - 0.12;
    const yaw = rnd() * Math.PI * 2;
    const bend = 1.0 + rnd() * 0.5;
    const tilt = 0.06 + rnd() * 0.12;
    const tiltDir = rnd() * Math.PI * 2;
    const tiltX = Math.cos(tiltDir) * tilt;
    const tiltZ = Math.sin(tiltDir) * tilt;
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(tiltX, yaw, tiltZ, 'YXZ'));

    const trunk = new THREE.Mesh(trunkGeo, trunkMat);
    trunk.scale.set(bend / TRUNK_BEND, trunkH, 1);
    trunk.quaternion.copy(q);
    trunk.position.set(px, py, pz).add(new THREE.Vector3(0, trunkH / 2, 0).applyQuaternion(q));
    trunk.castShadow = true;
    trunk.receiveShadow = true;
    scene.add(trunk);

    const base = new THREE.Vector3(px, py, pz);
    const crown = base.clone().add(new THREE.Vector3(bend, trunkH, 0).applyQuaternion(q));

    for (let l = 0; l < 6; l++) {
      const yawL = (l / 6) * Math.PI * 2 + yaw * 0.5 + rnd() * 0.35;
      leafData.push({
        crown,
        yaw: yawL,
        pitch: 0.5 + rnd() * 0.4,
        len: 0.85 + rnd() * 0.35,
        phase: rnd() * Math.PI * 2,
        palmPhase: yaw * 2.0,
      });
    }
    for (let k = 0; k < 3; k++) {
      const a = (k / 3) * Math.PI * 2 + rnd() * 0.8;
      coconutSpots.push(new THREE.Vector3(
        crown.x + Math.cos(a) * 0.28,
        crown.y - 0.18 - rnd() * 0.12,
        crown.z + Math.sin(a) * 0.28
      ));
    }
  }
}

// coconuts (one instanced mesh, static)
const coconuts = new THREE.InstancedMesh(
  new THREE.SphereGeometry(1, 8, 6),
  new THREE.MeshStandardMaterial({ color: 0x5f4630, roughness: 0.8, metalness: 0 }),
  coconutSpots.length
);
coconuts.instanceColor; // (not used)
{
  const dummy = new THREE.Object3D();
  for (let i = 0; i < coconutSpots.length; i++) {
    dummy.position.copy(coconutSpots[i]);
    dummy.scale.setScalar(0.12 + rnd() * 0.05);
    dummy.updateMatrix();
    coconuts.setMatrixAt(i, dummy.matrix);
  }
  coconuts.castShadow = true;
  scene.add(coconuts);
}

// leaves (one instanced mesh, animated)
function buildLeafGeometry(): THREE.BufferGeometry {
  const L = 2.9;
  const SEG = 10;
  const positions: number[] = [];
  const colors: number[] = [];
  const indices: number[] = [];
  const cBase = new THREE.Color(0x54c56e);
  const cMid = new THREE.Color(0x2f9e4f);
  const cTip = new THREE.Color(0x1c6b33);
  for (let i = 0; i <= SEG; i++) {
    const t = i / SEG;
    const x = t * L;
    const w = 0.5 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.8)), 0.7) * (1 - 0.12 * t) + 0.001;
    const drop = 1.3 * t * t;
    const tint = t < 0.5 ? cBase.clone().lerp(cMid, t / 0.5) : cMid.clone().lerp(cTip, (t - 0.5) / 0.5);
    const midY = -drop + 0.14 * (1 - t * 0.6);
    const sideY = -drop + 0.05 * (1 - t);
    // left, mid, right
    positions.push(x, sideY, -w, x, midY, 0, x, sideY, w);
    colors.push(tint.r * 0.9, tint.g * 0.9, tint.b * 0.9, tint.r * 1.06, tint.g * 1.06, tint.b * 1.06, tint.r * 0.9, tint.g * 0.9, tint.b * 0.9);
  }
  for (let i = 0; i < SEG; i++) {
    const a = i * 3, b = (i + 1) * 3;
    for (let c = 0; c < 2; c++) {
      const i1 = a + c, i2 = a + c + 1, i3 = b + c, i4 = b + c + 1;
      indices.push(i1, i3, i2, i2, i3, i4);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}
const leafMat = new THREE.MeshStandardMaterial({
  vertexColors: true,
  side: THREE.DoubleSide,
  roughness: 0.65,
  metalness: 0,
});
leafMat.envMapIntensity = 0.45;
const leaves = new THREE.InstancedMesh(buildLeafGeometry(), leafMat, leafData.length);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.frustumCulled = false;
{
  for (let i = 0; i < leafData.length; i++) {
    const t = new THREE.Color(0.85 + rnd() * 0.15, 0.9 + rnd() * 0.12, 0.85 + rnd() * 0.15);
    leaves.setColorAt(i, t);
  }
  if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
}
scene.add(leaves);

// ---------- clouds ----------
const cloudGeo = new THREE.SphereGeometry(1, 7, 5);
const cloudMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, flatShading: true, transparent: true, opacity: 0.92, emissive: 0x222630, emissiveIntensity: 0.35 });
cloudMat.envMapIntensity = 0.3;
const cloudGroups: THREE.Group[] = [];
{
  const defs = [
    [46, 26, -34, 1.0],
    [-52, 30, 18, 1.25],
    [12, 34, -55, 0.85],
    [-26, 24, -46, 0.75],
  ];
  for (const [cx, cy, cz, s] of defs) {
    const g = new THREE.Group();
    const parts: Array<[number, number, number, number, number, number]> = [
      [0, 0, 0, 6, 1.7, 3.2],
      [3.4, 0.3, 0.6, 3.6, 1.3, 2.3],
      [-3.2, 0.25, -0.5, 3.8, 1.4, 2.4],
      [0.8, 0.9, -0.4, 3.2, 1.2, 2.2],
    ];
    for (const [px, py, pz, sx, sy, sz] of parts) {
      const m = new THREE.Mesh(cloudGeo, cloudMat);
      m.position.set(px, py, pz);
      m.scale.set(sx, sy, sz);
      g.add(m);
    }
    g.position.set(cx, cy, cz);
    g.scale.setScalar(s);
    cloudGroups.push(g);
    scene.add(g);
  }
}

// ---------- boat ----------
const boat = new THREE.Group();
boat.rotation.order = 'YXZ';

const hullMat = new THREE.MeshStandardMaterial({ color: 0xe9e2d2, roughness: 0.5, metalness: 0.05 });
const deckMat = new THREE.MeshStandardMaterial({ color: 0xcaa26b, roughness: 0.7, metalness: 0 });
const railMat = new THREE.MeshStandardMaterial({ color: 0x7c5530, roughness: 0.65, metalness: 0 });
const cabinMat = new THREE.MeshStandardMaterial({ color: 0xf3ecdc, roughness: 0.6, metalness: 0.02 });
const roofMat = new THREE.MeshStandardMaterial({ color: 0xb8543f, roughness: 0.6, metalness: 0.02 });
const mastMat = new THREE.MeshStandardMaterial({ color: 0x6d4b2e, roughness: 0.7, metalness: 0 });
const sailMat = new THREE.MeshStandardMaterial({ color: 0xf7f0de, side: THREE.DoubleSide, roughness: 0.85, metalness: 0 });
const flagMat = new THREE.MeshStandardMaterial({ color: 0xe0473c, side: THREE.DoubleSide, roughness: 0.8, metalness: 0 });
const keelMat = new THREE.MeshStandardMaterial({ color: 0x3a3226, roughness: 0.8, metalness: 0.1 });
[hullMat, deckMat, railMat, cabinMat, roofMat, mastMat, sailMat, flagMat, keelMat].forEach(m => (m.envMapIntensity = 0.55));

function taperBox(geo: THREE.BoxGeometry, halfLen: number, wfScale: number, sheer: number) {
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x0 = pos.getX(i), y0 = pos.getY(i), z = pos.getZ(i);
    const xn = z / halfLen;
    const wf = Math.pow(Math.max(0.08, 1 - xn * xn), 0.42) * wfScale;
    let y = y0 + xn * xn * sheer;
    if (y < 0 && sheer > 0) y *= 0.55;
    pos.setXYZ(i, x0 * wf, y, z);
  }
  geo.computeVertexNormals();
}

const hullGeo = new THREE.BoxGeometry(1.7, 1.15, 4.4, 4, 5, 12);
taperBox(hullGeo, 2.2, 1.0, 0.42);
const hull = new THREE.Mesh(hullGeo, hullMat);
boat.add(hull);

const deckGeo = new THREE.BoxGeometry(1.5, 0.16, 4.05, 3, 1, 10);
taperBox(deckGeo, 2.02, 0.95, 0);
const deck = new THREE.Mesh(deckGeo, deckMat);
deck.position.y = 0.60;
boat.add(deck);

const railGeo = new THREE.BoxGeometry(1.62, 0.10, 4.28, 3, 1, 10);
taperBox(railGeo, 2.14, 0.99, 0.10);
const rail = new THREE.Mesh(railGeo, railMat);
rail.position.y = 0.66;
boat.add(rail);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.88, 1.5), cabinMat);
cabin.position.set(0, 1.12, -0.95);
boat.add(cabin);

const roof = new THREE.Mesh(new THREE.BoxGeometry(1.32, 0.12, 1.72), roofMat);
roof.position.set(0, 1.62, -0.95);
boat.add(roof);

const chimney = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 0.35, 8), railMat);
chimney.position.set(0.28, 1.80, -1.15);
boat.add(chimney);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.10, 3.7, 8), mastMat);
mast.position.set(0, 2.53, 0.55);
boat.add(mast);

const boomGeo = new THREE.CylinderGeometry(0.045, 0.045, 2.9, 8);
boomGeo.rotateX(Math.PI / 2);
const boom = new THREE.Mesh(boomGeo, mastMat);
boom.position.set(0, 1.18, -0.90);
boat.add(boom);

// sail: custom triangle-grid geometry with a soft belly
function buildSailGeometry(): THREE.BufferGeometry {
  const N = 7, H = 2.35, L = 2.05;
  const verts: number[] = [];
  const indices: number[] = [];
  const id = new Map<string, number>();
  for (let k = 0; k <= N; k++) {
    for (let i = 0; i <= k; i++) {
      const j = k - i;
      const inv = 1 - k / N;
      const y = inv * H;
      const z = -(j / N) * L;
      const belly = Math.sin(Math.PI * Math.min(y / H, 1)) * 0.24 * (0.35 + 0.65 * (k / N + 0.001));
      id.set(i + '_' + j, verts.length / 3);
      verts.push(belly, y, z);
    }
  }
  for (let k = 0; k < N; k++) {
    for (let i = 0; i <= k; i++) {
      const A = id.get(i + '_' + (k - i))!;
      const B = id.get(i + '_' + (k + 1 - i))!; // j' = k+1-i → index key i_(k+1-i)
      const C = id.get((i + 1) + '_' + (k + 1 - i - 1))!; // wait: i+1, j=k+1-(i+1)=k-i
      indices.push(A, B, C);
      if (i < k) {
        const D = id.get((i + 1) + '_' + (k - (i + 1)))!;
        indices.push(A, C, D);
      }
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}
const sail = new THREE.Mesh(buildSailGeometry(), sailMat);
sail.position.set(0, 1.22, 0.55);
boat.add(sail);

// pennant flag
const flagShape = new THREE.Shape();
flagShape.moveTo(0, 0);
flagShape.lineTo(-0.55, 0.07);
flagShape.lineTo(0, 0.15);
flagShape.closePath();
const flagGeo = new THREE.ShapeGeometry(flagShape);
flagGeo.rotateY(-Math.PI / 2);
const flag = new THREE.Mesh(flagGeo, flagMat);
flag.position.set(0, 4.42, 0.55);
boat.add(flag);

const keel = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.28, 2.7), keelMat);
keel.position.set(0, -0.62, -0.2);
boat.add(keel);

const rudder = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.45, 0.3), keelMat);
rudder.position.set(0, -0.5, -2.15);
rudder.rotation.x = 0.15;
boat.add(rudder);

const forePoleGeo = new THREE.CylinderGeometry(0.035, 0.045, 0.9, 8);
const forePole = new THREE.Mesh(forePoleGeo, mastMat);
forePole.position.set(0, 1.05, 1.95);
forePole.rotation.x = -0.5;
boat.add(forePole);

boat.traverse(o => {
  if (o instanceof THREE.Mesh) {
    o.castShadow = true;
    o.receiveShadow = true;
  }
});
scene.add(boat);

// soft blob shadow under the boat
const blobGeo = new THREE.CircleGeometry(1, 28);
blobGeo.rotateX(-Math.PI / 2);
blobGeo.scale(1.95, 1, 1.25);
const blob = new THREE.Mesh(
  blobGeo,
  new THREE.MeshBasicMaterial({ color: 0x06222e, transparent: true, opacity: 0.30, depthWrite: false })
);
scene.add(blob);

// ---------- controls ----------
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.enablePan = false;
controls.minDistance = 10;
controls.maxDistance = 160;
controls.maxPolarAngle = 1.52;
controls.update();

// ---------- expose ----------
let waveTime = 0;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sun = sun;
(window as any).__ocean = {
  heightAt,
  time: () => waveTime,
};
(window as any).__boat = boat;
(window as any).__leaves = leaves;
(window as any).__island = island;

// ---------- animation ----------
const clock = new THREE.Clock();
let boatPitch = 0, boatRoll = 0;
let boatY: number | null = null;
let firstFrame = true;

const tmpQ = new THREE.Quaternion();
const tmpQY = new THREE.Quaternion();
const tmpQZ = new THREE.Quaternion();
const tmpM = new THREE.Matrix4();
const tmpP = new THREE.Vector3();
const tmpS = new THREE.Vector3();
const AXIS_Y = new THREE.Vector3(0, 1, 0);
const AXIS_Z = new THREE.Vector3(0, 0, 1);
const tmpV3 = new THREE.Vector3();

function animate() {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  const t = waveTime;

  oceanUniforms.uTime.value = t;

  // ----- leaves sway -----
  const gust = Math.max(0, Math.sin(t * 0.23)) * 0.07;
  for (let i = 0; i < leafData.length; i++) {
    const d = leafData[i];
    const sway = Math.sin(t * 1.7 + d.phase) * 0.075
               + Math.sin(t * 0.53 + d.phase * 0.6 + d.palmPhase) * 0.05
               + gust;
    const pitch = d.pitch + sway;
    const yaw = d.yaw + Math.sin(t * 0.77 + d.phase) * 0.05;
    tmpQY.setFromAxisAngle(AXIS_Y, yaw);
    tmpQZ.setFromAxisAngle(AXIS_Z, -pitch);
    tmpQ.multiplyQuaternions(tmpQY, tmpQZ);
    tmpP.copy(d.crown);
    tmpS.setScalar(d.len);
    tmpM.compose(tmpP, tmpQ, tmpS);
    leaves.setMatrixAt(i, tmpM);
  }
  leaves.instanceMatrix.needsUpdate = true;

  // ----- boat motion -----
  const driftAngle = t * 0.06;
  const bx = 12.5 + 1.05 * Math.cos(driftAngle);
  const bz = 14.5 + 0.85 * Math.sin(driftAngle);
  const vx = -1.05 * Math.sin(driftAngle) * 0.06;
  const vz = 0.85 * Math.cos(driftAngle) * 0.06;
  const yaw = Math.atan2(vx, vz) + Math.sin(t * 0.45) * 0.03;

  const fwdX = Math.sin(yaw), fwdZ = Math.cos(yaw);
  const rightX = Math.cos(yaw), rightZ = -Math.sin(yaw);
  const hC = heightAt(bx, bz, t);
  const hBow = heightAt(bx + fwdX * 1.9, bz + fwdZ * 1.9, t);
  const hStern = heightAt(bx - fwdX * 1.9, bz - fwdZ * 1.9, t);
  const hRight = heightAt(bx + rightX * 0.9, bz + rightZ * 0.9, t);
  const hLeft = heightAt(bx - rightX * 0.9, bz - rightZ * 0.9, t);

  const targetY = hC + 0.10;
  const targetPitch = Math.atan2(hStern - hBow, 3.8);
  const targetRoll = Math.atan2(hRight - hLeft, 1.8) + Math.sin(t * 0.8) * 0.02;

  if (boatY === null) {
    boatY = targetY;
    boatPitch = targetPitch;
    boatRoll = targetRoll;
  } else {
    const k = 1 - Math.exp(-dt * 3.5);
    boatY += (targetY - boatY) * k;
    boatPitch += (targetPitch - boatPitch) * k;
    boatRoll += (targetRoll - boatRoll) * k;
  }
  boat.position.set(bx, boatY, bz);
  boat.rotation.y = yaw;
  boat.rotation.x = boatPitch;
  boat.rotation.z = boatRoll;

  sail.rotation.y = Math.sin(t * 1.1) * 0.05;
  flag.rotation.y = Math.sin(t * 6.0) * 0.35;

  blob.position.set(bx, hC + 0.05, bz);
  blob.rotation.y = yaw;

  // clouds drift
  for (let i = 0; i < cloudGroups.length; i++) {
    const g = cloudGroups[i];
    g.position.x += dt * 0.35;
    if (g.position.x > 130) g.position.x = -130;
  }

  controls.update();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
}

renderer.setAnimationLoop(animate);

// ---------- resize ----------
window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
});
```