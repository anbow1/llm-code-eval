```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

interface WaveDef {
  dir: THREE.Vector2;
  wavelength: number;
  amplitude: number;
  speed: number;
  q: number;
}

interface Wave extends WaveDef {
  k: number;
  omega: number;
}

interface LeafData {
  position: THREE.Vector3;
  azimuth: number;
  pitch: number;
  scale: number;
  phase: number;
}

interface PalmSpot {
  x: number;
  z: number;
  height: number;
  leanX: number;
  leanZ: number;
  yaw: number;
  scale: number;
}

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setClearColor(0x9ec7e8, 1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9ec7e8);
scene.fog = new THREE.Fog(0xbcd8e6, 80, 220);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 1000000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const waveDefs: WaveDef[] = [
  { dir: new THREE.Vector2(0.86, 0.51).normalize(), wavelength: 16.0, amplitude: 0.35, speed: 1.1, q: 0.55 },
  { dir: new THREE.Vector2(-0.42, 0.91).normalize(), wavelength: 8.5, amplitude: 0.18, speed: 1.55, q: 0.45 },
  { dir: new THREE.Vector2(0.63, -0.78).normalize(), wavelength: 24.0, amplitude: 0.45, speed: 0.75, q: 0.35 },
  { dir: new THREE.Vector2(-0.95, -0.31).normalize(), wavelength: 5.5, amplitude: 0.06, speed: 2.1, q: 0.30 }
];

const WAVES: Wave[] = waveDefs.map((w) => ({
  ...w,
  k: (Math.PI * 2) / w.wavelength,
  omega: w.speed * ((Math.PI * 2) / w.wavelength)
}));

let waveTime = 0;

const heightAt = (x: number, z: number, t: number): number => {
  let h = 0;
  for (const wave of WAVES) {
    const phase = wave.k * (wave.dir.x * x + wave.dir.y * z) - wave.omega * t;
    h += wave.amplitude * Math.sin(phase);
  }
  return h;
};

const waveGLSL = WAVES.map((wave) => `
{
  vec2 dir = vec2(${wave.dir.x.toFixed(6)}, ${wave.dir.y.toFixed(6)});
  float k = ${wave.k.toFixed(6)};
  float omega = ${wave.omega.toFixed(6)};
  float phase = k * dot(dir, p) - omega * uTime;
  float s = sin(phase);
  float c = cos(phase);
  height += ${wave.amplitude.toFixed(6)} * s;
  grad += ${wave.amplitude.toFixed(6)} * k * c * dir;
  offset += dir * (${wave.q.toFixed(6)} * ${wave.amplitude.toFixed(6)} * c);
}
`).join('\n');

const oceanUniforms = {
  uTime: { value: 0 },
  uSunDir: { value: new THREE.Vector3(-0.45, 0.72, -0.53).normalize() },
  uSunColor: { value: new THREE.Color(0xfff1d0) },
  uDeepColor: { value: new THREE.Color(0x07304a) },
  uShallowColor: { value: new THREE.Color(0x2a9d9a) },
  uFogColor: { value: scene.fog.color },
  uFogNear: { value: scene.fog.near },
  uFogFar: { value: scene.fog.far }
};

const oceanVertexShader = `
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;
varying float vSlope;

void main() {
  vec3 pos = position;
  vec2 p = position.xz;
  float height = 0.0;
  vec2 grad = vec2(0.0);
  vec2 offset = vec2(0.0);

  ${waveGLSL}

  pos.xz += offset;
  pos.y += height;

  vec4 worldPos = modelMatrix * vec4(pos, 1.0);
  vWorldPos = worldPos.xyz;
  vNormal = normalize(mat3(modelMatrix) * vec3(-grad.x, 1.0, -grad.y));
  vWaveHeight = height;
  vSlope = length(grad);

  gl_Position = projectionMatrix * viewMatrix * worldPos;
}
`;

const oceanFragmentShader = `
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;
varying float vSlope;

float hash(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

float noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash(i);
  float b = hash(i + vec2(1.0, 0.0));
  float c = hash(i + vec2(0.0, 1.0));
  float d = hash(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

vec3 skyColor(vec3 dir) {
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 zenith = vec3(0.05, 0.24, 0.62);
  vec3 horizon = vec3(0.62, 0.76, 0.90);
  vec3 col = mix(horizon, zenith, pow(h, 0.55));
  float sun = pow(max(dot(normalize(dir), normalize(uSunDir)), 0.0), 800.0);
  col += uSunColor * sun * 3.0;
  return col;
}

void main() {
  vec3 N = normalize(vNormal);
  vec2 detail = vec2(
    sin(vWorldPos.x * 2.1 + uTime * 1.7),
    cos(vWorldPos.z * 2.5 - uTime * 1.3)
  );
  N = normalize(N + vec3(detail.x, 0.0, detail.y) * 0.035);

  vec3 V = normalize(cameraPosition - vWorldPos);
  float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);

  float distToIsland = length(vWorldPos.xz);
  float shallowMix = 1.0 - smoothstep(11.0, 21.0, distToIsland);
  vec3 waterColor = mix(uDeepColor, uShallowColor, shallowMix);

  vec3 R = reflect(-V, N);
  vec3 reflected = skyColor(R);
  vec3 color = mix(waterColor, reflected, fresnel * 0.9);

  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N, H), 0.0), 320.0);
  color += uSunColor * spec * 3.5;

  float n = noise(vWorldPos.xz * 1.8 + vec2(uTime * 0.35, -uTime * 0.22));
  float crest = smoothstep(0.55, 0.95, vWaveHeight) * smoothstep(0.04, 0.18, vSlope);
  float shore = (1.0 - smoothstep(16.0, 18.5, distToIsland)) * smoothstep(14.0, 16.0, distToIsland);
  float foam = clamp(
    crest * 0.9 * (0.4 + 0.8 * n) +
    shore * 0.7 * (0.3 + 0.9 * n),
    0.0,
    1.0
  );
  color = mix(color, vec3(0.92, 0.97, 1.0), foam * 0.85);

  float fogFactor = smoothstep(uFogNear, uFogFar, length(cameraPosition - vWorldPos));
  color = mix(color, uFogColor, fogFactor);

  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const oceanGeometry = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeometry.rotateX(-Math.PI / 2);

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: oceanUniforms,
  vertexShader: oceanVertexShader,
  fragmentShader: oceanFragmentShader,
  side: THREE.FrontSide
});

const oceanMesh = new THREE.Mesh(oceanGeometry, oceanMaterial);
oceanMesh.frustumCulled = false;
scene.add(oceanMesh);

function hash2(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

function valueNoise(x: number, z: number): number {
  const ix = Math.floor(x);
  const iz = Math.floor(z);
  const fx = x - ix;
  const fz = z - iz;
  const ux = fx * fx * (3 - 2 * fx);
  const uz = fz * fz * (3 - 2 * fz);
  const a = hash2(ix, iz);
  const b = hash2(ix + 1, iz);
  const c = hash2(ix, iz + 1);
  const d = hash2(ix + 1, iz + 1);
  const ab = a + (b - a) * ux;
  const cd = c + (d - c) * ux;
  return ab + (cd - ab) * uz;
}

function fbm(x: number, z: number): number {
  let v = 0;
  let amp = 0.5;
  let freq = 1;
  for (let i = 0; i < 4; i++) {
    v += valueNoise(x * freq, z * freq) * amp;
    freq *= 2;
    amp *= 0.5;
  }
  return v;
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function islandHeightAt(x: number, z: number): number {
  const dist = Math.sqrt(x * x + z * z);
  const angle = Math.atan2(z, x);
  const edge =
    16.2 +
    1.5 * Math.sin(angle * 3.0 + 0.6) +
    0.9 * Math.cos(angle * 5.0 - 1.2) +
    0.7 * Math.sin(angle * 7.0 + 2.1);
  const radial = dist / Math.max(1, edge);
  const peak = 10.5;
  let h = peak * Math.exp(-radial * radial * 2.25) - 1.2;

  const detail = fbm(x * 0.16 + 7.0, z * 0.16 - 3.0);
  h += (detail - 0.45) * 1.6 * Math.exp(-radial * radial * 0.9);

  const ridge = Math.abs(Math.sin(x * 0.22 + z * 0.08)) * 0.4 * Math.exp(-radial * radial * 1.2);
  h += ridge;

  const coastDrop = smoothstep(0.92, 1.35, radial);
  h -= 2.8 * coastDrop;

  return h;
}

const islandGeometry = new THREE.PlaneGeometry(50, 50, 128, 128);
islandGeometry.rotateX(-Math.PI / 2);

const islandPosition = islandGeometry.attributes.position;
const islandColors: number[] = [];
const sandWet = new THREE.Color(0x9a7a4f);
const sandDry = new THREE.Color(0xd8bd86);
const grassDark = new THREE.Color(0x2f5a22);
const grassLight = new THREE.Color(0x6f8f3f);
const rockColor = new THREE.Color(0x5b5b52);
const color = new THREE.Color();

for (let i = 0; i < islandPosition.count; i++) {
  const x = islandPosition.getX(i);
  const z = islandPosition.getZ(i);
  const h = islandHeightAt(x, z);
  islandPosition.setY(i, h);

  const detail = fbm(x * 0.4 + 2.0, z * 0.4 - 5.0);

  if (h < 0.2) {
    color.copy(sandWet).lerp(rockColor, 0.2);
  } else if (h < 1.4) {
    color.copy(sandWet).lerp(sandDry, smoothstep(0.2, 1.4, h));
  } else if (h < 4.5) {
    color.copy(grassDark).lerp(grassLight, smoothstep(1.4, 4.5, h));
  } else {
    color.copy(grassLight).lerp(rockColor, smoothstep(4.5, 8.5, h));
  }

  color.offsetHSL(0, 0, (detail - 0.5) * 0.08);
  islandColors.push(color.r, color.g, color.b);
}

islandPosition.needsUpdate = true;
islandGeometry.setAttribute('color', new THREE.Float32BufferAttribute(islandColors, 3));
islandGeometry.computeVertexNormals();

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0
});

const islandMesh = new THREE.Mesh(islandGeometry, islandMaterial);
islandMesh.receiveShadow = true;
islandMesh.castShadow = false;
scene.add(islandMesh);

const palmSpots: PalmSpot[] = [
  { x: -4.8, z: 2.8, height: 4.8, leanX: 0.55, leanZ: -0.25, yaw: 0.2, scale: 1.05 },
  { x: 3.5, z: -4.0, height: 4.2, leanX: -0.35, leanZ: 0.45, yaw: 1.1, scale: 0.95 },
  { x: 1.0, z: 6.5, height: 5.3, leanX: 0.35, leanZ: 0.55, yaw: 2.0, scale: 1.0 },
  { x: -6.5, z: -2.0, height: 4.5, leanX: 0.65, leanZ: 0.2, yaw: 3.1, scale: 1.1 },
  { x: 5.5, z: 4.5, height: 5.0, leanX: -0.5, leanZ: -0.35, yaw: 4.2, scale: 0.9 },
  { x: -1.0, z: -7.0, height: 4.0, leanX: 0.25, leanZ: -0.55, yaw: 5.3, scale: 0.85 }
];

const leafData: LeafData[] = [];

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2f,
  roughness: 0.9,
  metalness: 0.0
});
const coconutMaterial = new THREE.MeshStandardMaterial({
  color: 0x3b2a1a,
  roughness: 0.8,
  metalness: 0.0
});
const coconutGeometry = new THREE.SphereGeometry(0.11, 8, 6);

for (const palm of palmSpots) {
  const baseY = islandHeightAt(palm.x, palm.z);
  const palmGroup = new THREE.Group();
  palmGroup.position.set(palm.x, baseY, palm.z);

  const trunkCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(palm.leanX * 0.2, palm.height * 0.35, palm.leanZ * 0.2),
    new THREE.Vector3(palm.leanX * 0.6, palm.height * 0.7, palm.leanZ * 0.6),
    new THREE.Vector3(palm.leanX, palm.height, palm.leanZ)
  ]);

  const trunkGeometry = new THREE.TubeGeometry(
    trunkCurve,
    10,
    0.16 * palm.scale,
    6,
    false
  );
  const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  palmGroup.add(trunk);

  for (let i = 0; i < 3; i++) {
    const coconut = new THREE.Mesh(coconutGeometry, coconutMaterial);
    coconut.position.set(
      palm.leanX + Math.cos(i * 2.1) * 0.15,
      palm.height - 0.15 + Math.sin(i * 2.1) * 0.08,
      palm.leanZ + Math.sin(i * 2.1) * 0.15
    );
    coconut.castShadow = true;
    coconut.receiveShadow = true;
    palmGroup.add(coconut);
  }

  scene.add(palmGroup);

  const crown = new THREE.Vector3(
    palm.x + palm.leanX,
    baseY + palm.height,
    palm.z + palm.leanZ
  );

  const leafCount = 8;
  for (let i = 0; i < leafCount; i++) {
    const azimuth = palm.yaw + (i / leafCount) * Math.PI * 2 + (i % 2) * 0.12;
    const pitch = -0.2 + (i % 3) * 0.13;
    const scale = palm.scale * (1.65 + 0.35 * Math.sin(i * 1.7 + palm.x));
    leafData.push({
      position: crown,
      azimuth,
      pitch,
      scale,
      phase: i * 1.3 + palm.x * 0.7 + palm.z * 0.4
    });
  }
}

function createPalmLeafGeometry(): THREE.BufferGeometry {
  const segments = 18;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const z = t;
    const y = 0.18 * Math.sin(t * Math.PI * 0.85) - 0.34 * t * t;
    const taper = Math.sin(Math.PI * Math.pow(t, 0.72));
    const serration = 0.78 + 0.22 * Math.sin(t * Math.PI * 22.0);
    const width = 0.22 * taper * serration;

    positions.push(-width, y, z);
    positions.push(0, y + 0.015, z);
    positions.push(width, y, z);
  }

  for (let i = 0; i < segments; i++) {
    const a = i * 3;
    const b = (i + 1) * 3;
    indices.push(a, b, a + 1);
    indices.push(b, b + 1, a + 1);
    indices.push(a + 1, b + 1, a + 2);
    indices.push(b + 1, b + 2, a + 2);
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

const leavesGeometry = createPalmLeafGeometry();
const leavesMaterial = new THREE.MeshStandardMaterial({
  color: 0x2f7d32,
  roughness: 0.8,
  metalness: 0.0,
  side: THREE.DoubleSide
});
const leavesMesh = new THREE.InstancedMesh(leavesGeometry, leavesMaterial, leafData.length);
leavesMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leavesMesh.castShadow = true;
leavesMesh.receiveShadow = true;
leavesMesh.frustumCulled = false;
scene.add(leavesMesh);

const leafDummy = new THREE.Object3D();
leafDummy.rotation.order = 'YXZ';

function updateLeaves(time: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const leaf = leafData[i];
    const sway =
      Math.sin(time * 1.8 + leaf.phase) * 0.11 +
      Math.sin(time * 3.1 + leaf.phase * 1.7) * 0.045;
    const flutter = Math.sin(time * 4.2 + leaf.phase * 2.3) * 0.035;

    leafDummy.position.copy(leaf.position);
    leafDummy.rotation.set(leaf.pitch + flutter, leaf.azimuth + sway, 0, 'YXZ');
    leafDummy.scale.setScalar(leaf.scale);
    leafDummy.updateMatrix();

    leavesMesh.setMatrixAt(i, leafDummy.matrix);
  }
  leavesMesh.instanceMatrix.needsUpdate = true;
}

updateLeaves(0);

const rockMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b6b60,
  roughness: 0.95,
  metalness: 0.0
});
const rockGeometry = new THREE.DodecahedronGeometry(1, 0);
const rockSpots = [
  { x: -8.5, z: 5.5, s: 0.8, ry: 0.5 },
  { x: 7.0, z: -6.0, s: 1.1, ry: 2.1 },
  { x: -3.0, z: -9.0, s: 0.6, ry: 1.2 },
  { x: 9.5, z: 1.5, s: 0.7, ry: 3.0 },
  { x: 2.0, z: 9.0, s: 0.5, ry: 4.0 },
  { x: -10.0, z: -4.0, s: 0.9, ry: 5.0 }
];

for (const spot of rockSpots) {
  const baseY = islandHeightAt(spot.x, spot.z);
  const rock = new THREE.Mesh(rockGeometry, rockMaterial);
  rock.position.set(spot.x, baseY + spot.s * 0.4, spot.z);
  rock.scale.set(spot.s * 1.2, spot.s * 0.8, spot.s);
  rock.rotation.set(spot.ry * 0.3, spot.ry, spot.ry * 0.2);
  rock.castShadow = true;
  rock.receiveShadow = true;
  scene.add(rock);
}

const boat = new THREE.Group();
boat.position.set(12, 0, 14);
boat.rotation.order = 'YXZ';

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a4b2a,
  roughness: 0.55,
  metalness: 0.05
});
const deckMaterial = new THREE.MeshStandardMaterial({
  color: 0xc9a46a,
  roughness: 0.75,
  metalness: 0.0
});
const cabinMaterial = new THREE.MeshStandardMaterial({
  color: 0xf1ead9,
  roughness: 0.6,
  metalness: 0.0
});
const roofMaterial = new THREE.MeshStandardMaterial({
  color: 0x8f2f2f,
  roughness: 0.6,
  metalness: 0.0
});
const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4b2e,
  roughness: 0.7,
  metalness: 0.0
});
const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xf4efe2,
  roughness: 0.8,
  metalness: 0.0,
  side: THREE.DoubleSide
});
const flagMaterial = new THREE.MeshStandardMaterial({
  color: 0xb72b2b,
  roughness: 0.7,
  metalness: 0.0,
  side: THREE.DoubleSide
});
const windowMaterial = new THREE.MeshStandardMaterial({
  color: 0x18384a,
  roughness: 0.2,
  metalness: 0.1
});

const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), hullMaterial);
hull.scale.set(0.88, 0.55, 2.1);
hull.position.y = 0.06;
boat.add(hull);

const deck = new THREE.Mesh(new THREE.BoxGeometry(1.25, 0.1, 2.9), deckMaterial);
deck.position.y = 0.46;
boat.add(deck);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.55, 1.05), cabinMaterial);
cabin.position.set(0, 0.77, -0.55);
boat.add(cabin);

const roof = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.08, 1.2), roofMaterial);
roof.position.set(0, 1.06, -0.55);
boat.add(roof);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 3.3, 8), mastMaterial);
mast.position.set(0, 2.05, -0.15);
boat.add(mast);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.9, 6), mastMaterial);
boom.rotation.x = Math.PI / 2;
boom.position.set(0, 0.58, 0.75);
boat.add(boom);

const sailShape = new THREE.Shape();
sailShape.moveTo(0, 0);
sailShape.lineTo(0, 2.75);
sailShape.quadraticCurveTo(0.55, 1.3, 1.7, 0.25);
sailShape.lineTo(0, 0);
const sailGeometry = new THREE.ShapeGeometry(sailShape, 16);
sailGeometry.rotateY(-Math.PI / 2);
const sail = new THREE.Mesh(sailGeometry, sailMaterial);
sail.position.set(0, 0.58, -0.12);
boat.add(sail);

const jibShape = new THREE.Shape();
jibShape.moveTo(0, 0);
jibShape.lineTo(0, 1.9);
jibShape.quadraticCurveTo(0.4, 0.8, 1.1, 0.2);
jibShape.lineTo(0, 0);
const jibGeometry = new THREE.ShapeGeometry(jibShape, 12);
jibGeometry.rotateY(-Math.PI / 2);
const jib = new THREE.Mesh(jibGeometry, sailMaterial);
jib.position.set(0, 0.62, 0.95);
boat.add(jib);

const flagGeometry = new THREE.PlaneGeometry(0.55, 0.28, 4, 1);
flagGeometry.translate(0.275, 0, 0);
const flag = new THREE.Mesh(flagGeometry, flagMaterial);
flag.position.set(0, 3.55, -0.15);
flag.rotation.y = -0.2;
boat.add(flag);

const window1 = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.18, 0.35), windowMaterial);
window1.position.set(0.44, 0.82, -0.55);
boat.add(window1);

const window2 = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.18, 0.35), windowMaterial);
window2.position.set(-0.44, 0.82, -0.55);
boat.add(window2);

const windshield = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.2, 0.02), windowMaterial);
windshield.position.set(0, 0.82, -0.02);
boat.add(windshield);

boat.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});

scene.add(boat);

const boatBase = new THREE.Vector2(12, 14);
const boatYaw = 0.42;

function updateBoat(time: number): void {
  const drift = 1.2;
  const driftAngle = time * 0.035;
  const x = boatBase.x + Math.cos(driftAngle) * drift;
  const z = boatBase.y + Math.sin(driftAngle) * drift;

  const h = heightAt(x, z, time);
  boat.position.set(x, h + 0.18, z);

  const forwardX = Math.sin(boatYaw);
  const forwardZ = Math.cos(boatYaw);
  const rightX = Math.cos(boatYaw);
  const rightZ = -Math.sin(boatYaw);

  const halfLen = 1.9;
  const halfBeam = 0.8;

  const hFront = heightAt(x + forwardX * halfLen, z + forwardZ * halfLen, time);
  const hBack = heightAt(x - forwardX * halfLen, z - forwardZ * halfLen, time);
  const hRight = heightAt(x + rightX * halfBeam, z + rightZ * halfBeam, time);
  const hLeft = heightAt(x - rightX * halfBeam, z - rightZ * halfBeam, time);

  let pitch = -Math.atan2(hFront - hBack, 2 * halfLen);
  let roll = Math.atan2(hRight - hLeft, 2 * halfBeam);

  pitch = THREE.MathUtils.clamp(pitch, -0.35, 0.35);
  roll = THREE.MathUtils.clamp(roll, -0.35, 0.35);

  boat.rotation.set(pitch, boatYaw, roll, 'YXZ');
}

const sunDirection = new THREE.Vector3(-0.45, 0.72, -0.53).normalize();
oceanUniforms.uSunDir.value.copy(sunDirection);

const sky = new Sky();
sky.scale.setScalar(450000);
sky.frustumCulled = false;
sky.renderOrder = -1;

const skyMaterial = sky.material as THREE.ShaderMaterial;
skyMaterial.uniforms.turbidity.value = 8;
skyMaterial.uniforms.rayleigh.value = 2;
skyMaterial.uniforms.mieCoefficient.value = 0.005;
skyMaterial.uniforms.mieDirectionalG.value = 0.8;
skyMaterial.uniforms.sunPosition.value.copy(sunDirection);
skyMaterial.depthWrite = false;
scene.add(sky);

const sun = new THREE.DirectionalLight(0xfff1d0, 3.0);
sun.position.copy(sunDirection).multiplyScalar(90);
sun.target.position.set(0, 0, 0);
sun.castShadow = true;

sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -32;
sun.shadow.camera.right = 32;
sun.shadow.camera.top = 32;
sun.shadow.camera.bottom = -32;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 200;
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias = -0.0002;
sun.shadow.normalBias = 0.02;
sun.shadow.radius = 2;

scene.add(sun, sun.target);

const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a2a, 0.8);
scene.add(hemi);

const ambient = new THREE.AmbientLight(0xffffff, 0.2);
scene.add(ambient);

const clock = new THREE.Clock();
let hasRendered = false;

function animate(): void {
  const delta = clock.getDelta();
  const dt = Math.min(delta, 0.05);
  waveTime += dt;

  oceanUniforms.uTime.value = waveTime;
  updateBoat(waveTime);
  updateLeaves(waveTime);

  renderer.render(scene, camera);

  if (!hasRendered) {
    hasRendered = true;
    (window as any).__ready = true;
  }
}

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt,
  time: (): number => waveTime
};
(window as any).__boat = boat;
(window as any).__island = islandMesh;
(window as any).__leaves = leavesMesh;
(window as any).__sun = sun;
(window as any).__ready = false;

renderer.setAnimationLoop(animate);
```