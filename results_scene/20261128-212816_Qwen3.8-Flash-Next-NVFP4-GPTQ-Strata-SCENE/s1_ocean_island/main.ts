```ts
import * as THREE from 'three';

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

function hash2D(x: number, y: number): number {
  const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453123;
  return s - Math.floor(s);
}

function noise2D(x: number, y: number): number {
  const xi = Math.floor(x);
  const yi = Math.floor(y);
  const xf = x - xi;
  const yf = y - yi;
  const u = xf * xf * (3 - 2 * xf);
  const v = yf * yf * (3 - 2 * yf);

  const n00 = hash2D(xi, yi);
  const n10 = hash2D(xi + 1, yi);
  const n01 = hash2D(xi, yi + 1);
  const n11 = hash2D(xi + 1, yi + 1);

  const nx0 = n00 * (1 - u) + n10 * u;
  const nx1 = n01 * (1 - u) + n11 * u;
  return nx0 * (1 - v) + nx1 * v;
}

interface Wave {
  kx: number;
  kz: number;
  amp: number;
  omega: number;
  phase: number;
}

function makeWave(dx: number, dz: number, wavelength: number, amp: number, omega: number, phase: number): Wave {
  const len = Math.hypot(dx, dz);
  const k = (Math.PI * 2) / wavelength;
  return {
    kx: (dx / len) * k,
    kz: (dz / len) * k,
    amp,
    omega,
    phase,
  };
}

const waves: Wave[] = [
  makeWave(1.0, 0.0, 50, 0.35, 0.45, 0.0),
  makeWave(-0.55, 0.83, 36, 0.26, 0.62, 1.7),
  makeWave(0.25, -0.97, 22, 0.19, 0.85, 3.1),
  makeWave(-0.80, -0.35, 13, 0.10, 1.20, 0.8),
];

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of waves) {
    h += w.amp * Math.sin(w.kx * x + w.kz * z + t * w.omega + w.phase);
  }
  return h;
}

const ISLAND_RADIUS = 15.0;
const ISLAND_PEAK = 9.2;

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);

  if (r < ISLAND_RADIUS) {
    const edge = Math.max(0, 1 - r / ISLAND_RADIUS);
    let h = ISLAND_PEAK * Math.pow(edge, 1.55);

    const detail = Math.pow(edge, 1.7);
    h += (noise2D(x * 0.22, z * 0.22) - 0.5) * 0.9 * detail;
    h += (noise2D(x * 0.70, z * 0.70) - 0.5) * 0.35 * detail;

    return h;
  }

  const n = (noise2D(x * 0.14, z * 0.14) - 0.5) * 0.25;
  return -0.28 - (r - ISLAND_RADIUS) * 0.23 + n;
}

const wetSand = new THREE.Color(0x8f7350);
const drySand = new THREE.Color(0xe2d1a7);
const grass = new THREE.Color(0x3f7a2f);
const rock = new THREE.Color(0x6d685f);

function applyIslandColor(h: number, x: number, z: number, out: THREE.Color): void {
  const n = noise2D(x * 0.9, z * 0.9);

  if (h < -0.08) {
    out.setHex(0x203842);
  } else if (h < 0.75) {
    out.copy(wetSand).lerp(drySand, smoothstep(0.0, 0.75, h));
  } else if (h < 3.2) {
    out.copy(drySand).lerp(grass, smoothstep(0.75, 3.2, h));
  } else if (h < 6.5) {
    out.copy(grass).lerp(rock, smoothstep(3.2, 6.5, h) * (0.55 + 0.45 * n));
  } else {
    out.setHex(0x736d62);
  }

  const add = (n - 0.5) * 0.07;
  out.r = clamp(out.r + add, 0, 1);
  out.g = clamp(out.g + add * 0.9, 0, 1);
  out.b = clamp(out.b + add * 0.8, 0, 1);
}

function createLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(1, 1, 10, 1);
  const pos = geo.attributes.position;

  for (let i = 0; i < pos.count; i++) {
    const x0 = pos.getX(i);
    const y0 = pos.getY(i);

    const t = x0 + 0.5;
    const width = 0.62 * (0.12 + 0.88 * Math.pow(1 - t, 0.72));

    pos.setX(i, t * 2.4);
    pos.setY(i, Math.sin(t * Math.PI) * 0.36 - t * t * 0.95);
    pos.setZ(i, y0 * width);
  }

  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

interface PalmData {
  trunk: THREE.Mesh;
  crown: THREE.Vector3;
  localCrown: THREE.Vector3;
  phase: number;
  swaySpeed: number;
}

interface LeafInstance {
  palm: PalmData;
  angle: number;
  droop: number;
  phase: number;
  lengthScale: number;
}

const scene = new THREE.Scene();

const skyZenith = new THREE.Color(0x2766cc);
const skyHorizon = new THREE.Color(0xc0e0f8);
const sunColor = new THREE.Color(0xfff2d8);
const fogColor = skyHorizon.clone();
const fogNear = 130;
const fogFar = 380;

scene.fog = new THREE.Fog(fogColor.clone(), fogNear, fogFar);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1600);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
camera.updateMatrixWorld(true);

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const anyRenderer = renderer as any;
anyRenderer.toneMapping = (THREE as any).ACESFilmicToneMapping ?? 4;
anyRenderer.toneMappingExposure = 1.0;

if ('outputColorSpace' in anyRenderer) {
  anyRenderer.outputColorSpace = (THREE as any).SRGBColorSpace ?? 'srgb';
} else {
  anyRenderer.outputEncoding = (THREE as any).sRGBEncoding ?? 3001;
}

renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const sunDirection = new THREE.Vector3(-0.70, 0.25, -0.65).normalize();

const sunLight = new THREE.DirectionalLight(sunColor.clone(), 3.2);
sunLight.position.copy(sunDirection).multiplyScalar(120);
sunLight.target.position.set(0, 0, 0);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -45;
sunLight.shadow.camera.right = 45;
sunLight.shadow.camera.top = 45;
sunLight.shadow.camera.bottom = -45;
sunLight.shadow.camera.near = 1;
sunLight.shadow.camera.far = 260;
sunLight.shadow.bias = -0.00035;
sunLight.shadow.normalBias = 0.02;
sunLight.shadow.radius = 3;
sunLight.shadow.camera.updateProjectionMatrix();

const hemisphereLight = new THREE.HemisphereLight(0xc5e2fb, 0x4d5537, 0.62);
const ambientLight = new THREE.AmbientLight(0xffffff, 0.12);

scene.add(sunLight);
scene.add(sunLight.target);
scene.add(hemisphereLight);
scene.add(ambientLight);

const skyUniforms = {
  uSkyZenith: { value: skyZenith.clone() },
  uSkyHorizon: { value: skyHorizon.clone() },
  uSunDir: { value: sunDirection.clone() },
  uSunColor: { value: sunColor.clone() },
} as any;

const skyVertexShader = `
varying vec3 vWorldDir;

void main() {
  vec4 world = modelMatrix * vec4(position, 1.0);
  vWorldDir = world.xyz - cameraPosition;
  gl_Position = projectionMatrix * viewMatrix * world;
}
`;

const skyFragmentShader = `
uniform vec3 uSkyZenith;
uniform vec3 uSkyHorizon;
uniform vec3 uSunDir;
uniform vec3 uSunColor;

varying vec3 vWorldDir;

vec3 skyColor(vec3 dir) {
  dir = normalize(dir);

  float t = pow(max(dir.y, 0.0), 0.45);
  vec3 col = mix(uSkyHorizon, uSkyZenith, t);
  col *= smoothstep(-0.25, 0.0, dir.y);

  float sunAmount = max(dot(dir, uSunDir), 0.0);
  float glow = pow(sunAmount, 10.0) * 0.12;
  float disk = pow(sunAmount, 500.0) * 3.0;
  float horizonGlow = pow(sunAmount, 2.0) * smoothstep(-0.05, 0.2, dir.y) * 0.15;

  return col + uSunColor * (glow + disk + horizonGlow);
}

void main() {
  vec3 color = skyColor(vWorldDir);
  gl_FragColor = vec4(color, 1.0);

  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const skyMaterial = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  vertexShader: skyVertexShader,
  fragmentShader: skyFragmentShader,
  side: THREE.BackSide,
  depthWrite: false,
});

const skyGeometry = new THREE.SphereGeometry(900, 40, 20);
const skyMesh = new THREE.Mesh(skyGeometry, skyMaterial);
skyMesh.frustumCulled = false;
skyMesh.renderOrder = -1;
scene.add(skyMesh);

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 1.0,
  metalness: 0.0,
});

const islandGeometry = new THREE.PlaneGeometry(74, 74, 180, 180);
islandGeometry.rotateX(-Math.PI / 2);

const islandPos = islandGeometry.attributes.position;
const islandColors = new Float32Array(islandPos.count * 3);
const tmpColor = new THREE.Color();

for (let i = 0; i < islandPos.count; i++) {
  const x = islandPos.getX(i);
  const z = islandPos.getZ(i);
  const h = islandHeight(x, z);

  islandPos.setY(i, h);

  applyIslandColor(h, x, z, tmpColor);
  islandColors[i * 3 + 0] = tmpColor.r;
  islandColors[i * 3 + 1] = tmpColor.g;
  islandColors[i * 3 + 2] = tmpColor.b;
}

islandPos.needsUpdate = true;
islandGeometry.setAttribute('color', new THREE.BufferAttribute(islandColors, 3));
islandGeometry.computeVertexNormals();

const island = new THREE.Mesh(islandGeometry, islandMaterial);
island.castShadow = true;
island.receiveShadow = true;
scene.add(island);

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6d4b2f,
  roughness: 0.95,
  metalness: 0.0,
});

const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0x2f9238,
  roughness: 0.88,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const leafGeometry = createLeafGeometry();
const palms: PalmData[] = [];
const leafInstances: LeafInstance[] = [];

const treeConfigs = [
  { angle: 0.55, radius: 8.0, trunkHeight: 4.9, lean: 0.95, phase