```ts
import * as THREE from 'three';

interface WaveDef {
  dx: number;
  dz: number;
  amp: number;
  k: number;
  speed: number;
  phase: number;
}

interface LeafData {
  position: THREE.Vector3;
  yaw: number;
  tiltX: number;
  tiltZ: number;
  length: number;
  width: number;
  phase: number;
}

const waves: WaveDef[] = [
  { dx: 0.8, dz: 0.6, amp: 0.34, k: (Math.PI * 2) / 22, speed: 1.15, phase: 0.0 },
  { dx: -0.5, dz: 0.8660254, amp: 0.22, k: (Math.PI * 2) / 13, speed: 1.45, phase: 1.7 },
  { dx: 0.9486833, dz: -0.3162278, amp: 0.13, k: (Math.PI * 2) / 8, speed: 1.8, phase: 3.1 },
  { dx: -0.2, dz: -0.9797959, amp: 0.07, k: (Math.PI * 2) / 5, speed: 2.2, phase: 4.2 },
];

function oceanHeightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of waves) {
    h += w.amp * Math.sin((w.dx * x + w.dz * z) * w.k - w.speed * t + w.phase);
  }
  return h;
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function islandRadius(angle: number): number {
  return (
    16.2 +
    2.0 * Math.sin(angle * 3.0 + 0.6) +
    1.1 * Math.sin(angle * 5.0 - 1.1) +
    0.6 * Math.sin(angle * 7.0 + 2.2)
  );
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const a = Math.atan2(z, x);
  const R = islandRadius(a);
  const q = r / R;

  if (q < 1.0) {
    const base = Math.pow(1.0 - q * q, 1.35) * 10.5;
    const n =
      0.55 * Math.sin(x * 0.55 + 1.3) * Math.cos(z * 0.48 - 0.7) +
      0.28 * Math.sin(x * 1.3 + z * 0.9) +
      0.15 * Math.cos(x * 2.1 - z * 1.7);
    return base + n * smoothstep(0.0, 0.2, 1.0 - q);
  }

  return -(r - R) * 0.45 - 0.05;
}

function createLeafGeometry(): THREE.BufferGeometry {
  const segments = 10;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const x = t;
    const w = 0.5 * Math.sin(Math.PI * Math.pow(t, 0.75)) * (1.0 - 0.2 * t);
    const y = 0.18 * Math.sin(Math.PI * t) - 0.35 * t * t;
    positions.push(x, y, -w, x, y, w);
    uvs.push(t, 0, t, 1);
  }

  for (let i = 0; i < segments; i++) {
    const a = i * 2;
    const b = a + 1;
    const c = a + 2;
    const d = a + 3;
    indices.push(a, c, b, b, c, d);
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

let seed = 1337;
function rand(): number {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
}

let waveTime = 0;
const uTime = { value: 0 };
const sunDir = new THREE.Vector3(0.35, 0.52, -0.78).normalize();
const uSunDirection = { value: sunDir };
const uSunColor = { value: new THREE.Color(0xfff1cf) };

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0xb9d7e6, 1);
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#b9d7e6';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xb9d7e6);
scene.fog = new THREE.Fog(0xb9d7e6, 70, 280);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  2000,
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x5a4a2a, 0.75);
scene.add(hemi);

const ambient = new THREE.AmbientLight(0xffffff, 0.12);
scene.add(ambient);

const sun = new THREE.DirectionalLight(0xfff1cf, 3.0);
sun.position.copy(sunDir).multiplyScalar(120);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55;
sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55;
sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 250;
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias = -0.0003;
sun.shadow.normalBias = 0.03;
scene.add(sun);
scene.add(sun.target);

const waveHeightGLSL = waves
  .map(
    (w) =>
      `  h += ${w.amp.toFixed(5)} * sin(dot(vec2(${w.dx.toFixed(5)}, ${w.dz.toFixed(
        5,
      )}), p) * ${w.k.toFixed(7)} - ${w.speed.toFixed(5)} * t + ${w.phase.toFixed(5)});`,
  )
  .join('\n');

const waveNormalGLSL = waves
  .map(
    (w) =>
      `  { vec2 dir = vec2(${w.dx.toFixed(5)}, ${w.dz.toFixed(
        5,
      )}); float ph = dot(dir, p) * ${w.k.toFixed(7)} - ${w.speed.toFixed(
        5,
      )} * t + ${w.phase.toFixed(5)}; float c = cos(ph); dx += ${w.amp.toFixed(
        5,
      )} * c * dir.x * ${w.k.toFixed(7)}; dz += ${w.amp.toFixed(
        5,
      )} * c * dir.y * ${w.k.toFixed(7)}; }`,
  )
  .join('\n');

const waterVert = `
uniform float uTime;
varying vec3 vWorldPosition;
varying vec2 vWavePos;
varying float vHeight;

float waveHeight(vec2 p, float t) {
  float h = 0.0;
${waveHeightGLSL}
  return h;
}

void main() {
  vec3 pos = position;
  float h = waveHeight(pos.xz, uTime);
  pos.y += h;
  vWavePos = pos.xz;
  vHeight = h;
  vec4 worldPosition = modelMatrix * vec4(pos, 1.0);
  vWorldPosition = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;

const waterFrag = `
uniform float uTime;
uniform vec3 uSunDirection;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyTopColor;
uniform vec3 uSkyHorizonColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;

varying vec3 vWorldPosition;
varying vec2 vWavePos;
varying float vHeight;

vec3 waveNormal(vec2 p, float t) {
  float dx = 0.0;
  float dz = 0.0;
${waveNormalGLSL}
  dx += 0.035 * cos(p.x * 2.1 + p.y * 1.3 + t * 1.7) * 2.1;
  dz += 0.035 * cos(p.x * 2.1 + p.y * 1.3 + t * 1.7) * 1.3;
  dx += 0.02 * cos(p.x * 4.7 - p.y * 3.1 - t * 2.3) * 4.7;
  dz += 0.02 * cos(p.x * 4.7 - p.y * 3.1 - t * 2.3) * -3.1;
  return normalize(vec3(-dx, 1.0, -dz));
}

float islandRadius(float a) {
  return 16.2 + 2.0 * sin(a * 3.0 + 0.6) + 1.1 * sin(a * 5.0 - 1.1) + 0.6 * sin(a * 7.0 + 2.2);
}

void main() {
  vec3 N = waveNormal(vWavePos, uTime);
  vec3 V = normalize(cameraPosition - vWorldPosition);

  float fresnel = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 5.0);
  fresnel = mix(0.03, 1.0, fresnel);

  vec3 R = reflect(-V, N);
  vec3 skyRef = mix(uSkyHorizonColor, uSkyTopColor, pow(clamp(R.y, 0.0, 1.0), 0.55));

  float r = length(vWavePos);
  float ang = atan(vWavePos.y, vWavePos.x);
  float RIsland = islandRadius(ang);

  float shallow = 1.0 - smoothstep(RIsland - 1.0, RIsland + 9.0, r);
  float heightMix = smoothstep(-0.5, 0.7, vHeight);
  vec3 water = mix(
    uDeepColor,
    uShallowColor,
    clamp(shallow * 0.75 + heightMix * 0.25, 0.0, 1.0)
  );

  vec3 color = mix(water, skyRef, fresnel * 0.72);

  vec3 H = normalize(V + uSunDirection);
  float spec = pow(max(dot(N, H), 0.0), 220.0);
  float specBroad = pow(max(dot(N, H), 0.0), 24.0);
  color += uSunColor * (spec * 2.8 + specBroad * 0.12);

  float crest = smoothstep(0.42, 0.72, vHeight);
  float pattern =
    0.5 +
    0.5 *
      sin(vWavePos.x * 2.7 + vWavePos.y * 3.3 + uTime * 1.7) *
      sin(vWavePos.x * 1.3 - vWavePos.y * 2.1 - uTime * 1.1);
  float foam = crest * smoothstep(0.35, 0.85, pattern) * 0.55;

  float shorePattern = 0.5 + 0.5 * sin(ang * 11.0 + r * 1.7 + uTime * 0.9);
  float shore =
    (1.0 - smoothstep(RIsland - 0.5, RIsland + 4.5, r)) *
    smoothstep(0.25, 0.9, shorePattern);
  foam += shore * 0.65;
  foam = clamp(foam, 0.0, 1.0);

  color = mix(color, vec3(0.92, 0.97, 1.0), foam);

  float dist = length(vWorldPosition - cameraPosition);
  float fogFactor = smoothstep(uFogNear, uFogFar, dist);
  color = mix(color, uFogColor, fogFactor);

  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);

const oceanMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime,
    uSunDirection,
    uSunColor,
    uDeepColor: { value: new THREE.Color(0x052f3f) },
    uShallowColor: { value: new THREE.Color(0x0f7f86) },
    uSkyTopColor: { value: new THREE.Color(0x2f6fa8) },
    uSkyHorizonColor: { value: new THREE.Color(0xcfe8f5) },
    uFogColor: { value: new THREE.Color(0xb9d7e6) },
    uFogNear: { value: 70 },
    uFogFar: { value: 280 },
  },
  vertexShader: waterVert,
  fragmentShader: waterFrag,
});

const oceanMesh = new THREE.Mesh(oceanGeo, oceanMat);
oceanMesh.frustumCulled = false;
scene.add(oceanMesh);

const skyVert = `
varying vec3 vWorldPosition;
void main() {
  vWorldPosition = position;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

const skyFrag = `
uniform float uTime;
uniform vec3 uSunDirection;
uniform vec3 uSunColor;
uniform vec3 uTopColor;
uniform vec3 uHorizonColor;
varying vec3 vWorldPosition;

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += vec2(dot(p, p + vec2(45.32)));
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 4; i++) {
    v += a * noise2(p);
    p = p * 2.03 + vec2(17.1);
    a *= 0.5;
  }
  return v;
}

void main() {
  vec3 dir = normalize(vWorldPosition);
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 col = mix(uHorizonColor, uTopColor, pow(h, 0.55));

  if (dir.y > 0.0) {
    vec2 uv = dir.xz / (dir.y + 0.18);
    float clouds = fbm(uv * 1.4 + vec2(uTime * 0.004, 0.0));
    float mask = smoothstep(0.52, 0.78, clouds) * smoothstep(0.02, 0.22, dir.y);
    col = mix(col, vec3(0.95, 0.97, 1.0), mask * 0.45);
  }

  float sunDot = max(dot(dir, uSunDirection), 0.0);
  col += uSunColor * pow(sunDot, 1800.0) * 5.0;
  col += uSunColor * pow(sunDot, 28.0) * 0.35;

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const skyMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime,
    uSunDirection,
    uSunColor,
    uTopColor: { value: new THREE.Color(0x2f6fa8) },
    uHorizonColor: { value: new THREE.Color(0xcfe8f5) },
  },
  vertexShader: skyVert,
  fragmentShader: skyFrag,
  side: THREE.BackSide,
  depthWrite: false,
  fog: false,
});

const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(1200, 48, 24), skyMat);
skyMesh.renderOrder = -1;
skyMesh.frustumCulled = false;
scene.add(skyMesh);

const islandGeo = new THREE.PlaneGeometry(60, 60, 128, 128);
islandGeo.rotateX(-Math.PI / 2);

const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;
const colors: number[] = [];

const wetSand = new THREE.Color(0x9b8355);
const sand = new THREE.Color(0xd8c08a);
const grass1 = new THREE.Color(0x4f7a2a);
const grass2 = new THREE.Color(0x6f9f3a);
const rock = new THREE.Color(0x7c7568);
const color = new THREE.Color();

for (let i = 0; i < posAttr.count; i++) {
  const x = posAttr.getX(i);
  const z = posAttr.getZ(i);
  const h = islandHeight(x, z);
  posAttr.setY(i, h);

  const eps = 0.6;
  const hx = islandHeight(x + eps, z) - islandHeight(x - eps, z);
  const hz = islandHeight(x, z + eps) - islandHeight(x, z - eps);
  const slope = Math.hypot(hx, hz) / (2 * eps);
  const n = 0.5 + 0.5 * Math.sin(x * 1.7 + z * 2.3) * Math.cos(x * 0.9 - z * 1.1);

  if (h < 0.35) {
    color.copy(wetSand).lerp(sand, smoothstep(-0.2, 0.6, h));
  } else if (h < 1.6) {
    color.copy(sand).lerp(grass1, smoothstep(0.9, 1.7, h));
  } else if (h < 6.2 && slope < 1.6) {
    color.copy(grass1).lerp(grass2, smoothstep(1.5, 5.5, h) * 0.8 + n * 0.2);
  } else {
    color.copy(rock).lerp(grass1, (1.0 - smoothstep(5.0, 8.0, h)) * 0.35);
  }

  color.multiplyScalar(0.9 + 0.2 * n);
  colors.push(color.r, color.g, color.b);
}

posAttr.needsUpdate = true;
islandGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
islandGeo.computeVertexNormals();

const islandMat = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0,
});

const islandMesh = new THREE.Mesh(islandGeo, islandMat);
islandMesh.castShadow = true;
islandMesh.receiveShadow = true;
scene.add(islandMesh);

const rockGeo = new THREE.DodecahedronGeometry(1, 0);
const rockMat = new THREE.MeshStandardMaterial({ color: 0x7c7568, roughness: 0.95 });

for (let i = 0; i < 10; i++) {
  const angle = rand() * Math.PI * 2;
  const radius = 11.5 + rand() * 4.0;
  const x = Math.cos(angle) * radius;
  const z = Math.sin(angle) * radius;
  const y = islandHeight(x, z);
  if (y < 0.2) continue;

  const rock = new THREE.Mesh(rockGeo, rockMat);
  rock.position.set(x, y + 0.1, z);
  rock.scale.set(0.5 + rand() * 0.9, 0.4 + rand() * 0.7, 0.5 + rand() * 0.9);
  rock.rotation.set(rand() * Math.PI, rand() * Math.PI, rand() * Math.PI);
  rock.castShadow = true;
  rock.receiveShadow = true;
  scene.add(rock);
}

const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6b4a2f, roughness: 0.9 });
const leafData: LeafData[] = [];
const palmSpecs = [
  { angle: 0.25, radius: 7.2, height: 4.8 },
  { angle: 1.25, radius: 10.4, height: 5.2 },
  { angle: 2.35, radius: 8.4, height: 4.6 },
  { angle: 3.45, radius: 10.8, height: 5.5 },
  { angle: 4.55, radius: 7.0, height: 4.4 },
  { angle: 5.55, radius: 9.4, height: 5.0 },
];
const leavesPerPalm = 8;

for (const spec of palmSpecs) {
  const x = Math.cos(spec.angle) * spec.radius;
  const z = Math.sin(spec.angle) * spec.radius;
  const h = islandHeight(x, z);
  const palmBase = new THREE.Vector3(x, h - 0.1, z);
  const height = spec.height + (rand() - 0.5) * 0.6;
  const lean = 0.8 + rand() * 0.8;
  const leanX = Math.cos(spec.angle + 1.3) * lean;
  const leanZ = Math.sin(spec.angle + 1.3) * lean;
  const crown = palmBase.clone().add(new THREE.Vector3(leanX, height, leanZ));

  const p0 = palmBase.clone();
  const p1 = palmBase
    .clone()
    .add(new THREE.Vector3(leanX * 0.15, height * 0.35, leanZ * 0.15));
  const p2 = palmBase
    .clone()
    .add(new THREE.Vector3(leanX * 0.55, height * 0.72, leanZ * 0.55));
  const curve = new THREE.CatmullRomCurve3([p0, p1, p2, crown]);
  const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.16, 6, false);
  const trunk = new THREE.Mesh(trunkGeo, trunkMat);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);

  for (let j = 0; j < leavesPerPalm; j++) {
    const yaw = (j / leavesPerPalm) * Math.PI * 2 + rand() * 0.6;
    const tiltX = (rand() - 0.5) * 0.55;
    const tiltZ = -0.12 - rand() * 0.38;
    const length = 2.2 + rand() * 1.2;
    const width = 0.9 + rand() * 0.5;
    const phase = rand() * Math.PI * 2;
    const leafPos = crown
      .clone()
      .add(
        new THREE.Vector3(
          (rand() - 0.5) * 0.25,
          (rand() - 0.5) * 0.15,
          (rand() - 0.5) * 0.25,
        ),
      );

    leafData.push({ position: leafPos, yaw, tiltX, tiltZ, length, width, phase });
  }
}

const leafGeo = createLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.75,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;

const baseLeafColor = new THREE.Color(0x2f7d32);
for (let i = 0; i < leafData.length; i++) {
  const c = baseLeafColor.clone().multiplyScalar(0.8 + rand() * 0.5);
  leaves.setColorAt(i, c);
}
if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
scene.add(leaves);

const dummy = new THREE.Object3D();

function updateLeaves(t: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const leaf = leafData[i];
    const sway =
      Math.sin(t * 1.6 + leaf.phase) * 0.1 +
      Math.sin(t * 2.7 + leaf.phase * 1.7) * 0.035;

    dummy.position.copy(leaf.position);
    dummy.rotation.set(
      leaf.tiltX + sway * 0.55,
      leaf.yaw + sway * 0.35,
      leaf.tiltZ + sway,
      'YXZ',
    );
    dummy.scale.set(leaf.length, 1.0, leaf.width);
    dummy.updateMatrix();
    leaves.setMatrixAt(i, dummy.matrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

const boat = new THREE.Group();
boat.position.set(12, 0, 14);
boat.rotation.order = 'YXZ';

const hullMat = new THREE.MeshStandardMaterial({
  color: 0xf2efe6,
  roughness: 0.35,
  metalness: 0.05,
});
const deckMat = new THREE.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.8 });
const cabinMat = new THREE.MeshStandardMaterial({ color: 0xf7f3e8, roughness: 0.55 });
const mastMat = new THREE.MeshStandardMaterial({ color: 0x5a3a22, roughness: 0.8 });
const sailMat = new THREE.MeshStandardMaterial({
  color: 0xfff8e7,
  roughness: 0.8,
  side: THREE.DoubleSide,
});

const hullGeo = new THREE.SphereGeometry(
  1,
  32,
  16,
  0,
  Math.PI * 2,
  Math.PI / 2,
  Math.PI / 2,
);
const hull = new THREE.Mesh(hullGeo, hullMat);
hull.scale.set(0.95, 0.55, 2.1);
boat.add(hull);

const deck = new THREE.Mesh(new THREE.BoxGeometry(1.55, 0.12, 3.4), deckMat);
deck.position.set(0, 0.03, 0);
boat.add(deck);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.65, 1.1), cabinMat);
cabin.position.set(0, 0.4, -0.55);
boat.add(cabin);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 3.2, 8), mastMat);
mast.position.set(0, 1.65, 0.25);
boat.add(mast);

const sailGeo = new THREE.BufferGeometry();
sailGeo.setAttribute(
  'position',
  new THREE.Float32BufferAttribute([0, 0, 0, 0, 2.3, 0, 0, 0.1, 1.8], 3),
);
sailGeo.computeVertexNormals();
const sail = new THREE.Mesh(sailGeo, sailMat);
sail.position.set(0, 0.25, 0.25);
boat.add(sail);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.9, 6), mastMat);
boom.rotation.x = Math.PI / 2;
boom.position.set(0, 0.25, 1.2);
boat.add(boom);

const windowMat = new THREE.MeshStandardMaterial({
  color: 0x1b2a33,
  roughness: 0.2,
  metalness: 0.1,
});
const windowGeo = new THREE.BoxGeometry(0.02, 0.18, 0.35);
const windowL = new THREE.Mesh(windowGeo, windowMat);
windowL.position.set(-0.54, 0.45, -0.55);
boat.add(windowL);
const windowR = new THREE.Mesh(windowGeo, windowMat);
windowR.position.set(0.54, 0.45, -0.55);
boat.add(windowR);

boat.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});
scene.add(boat);

function updateBoat(t: number): void {
  const bx = 12 + Math.sin(t * 0.045) * 1.1;
  const bz = 14 + Math.cos(t * 0.038) * 0.9;
  const yaw = 0.55 + Math.sin(t * 0.035) * 0.12;
  const h = oceanHeightAt(bx, bz, t);

  boat.position.set(bx, h + 0.22, bz);

  const fx = Math.sin(yaw);
  const fz = Math.cos(yaw);
  const rx = Math.cos(yaw);
  const rz = -Math.sin(yaw);
  const halfLen = 1.6;
  const halfBeam = 0.8;

  const hF = oceanHeightAt(bx + fx * halfLen, bz + fz * halfLen, t);
  const hB = oceanHeightAt(bx - fx * halfLen, bz - fz * halfLen, t);
  const hR = oceanHeightAt(bx + rx * halfBeam, bz + rz * halfBeam, t);
  const hL = oceanHeightAt(bx - rx * halfBeam, bz - rz * halfBeam, t);

  const pitch = -Math.atan2(hF - hB, halfLen * 2.0);
  const roll = Math.atan2(hR - hL, halfBeam * 2.0);
  boat.rotation.set(pitch, yaw, roll, 'YXZ');
}

const onResize = () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
};
window.addEventListener('resize', onResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt: oceanHeightAt,
  time: () => waveTime,
};
(window as any).__boat = boat;
(window as any).__island = islandMesh;
(window as any).__leaves = leaves;
(window as any).__sun = sun;

let firstFrame = true;

renderer.setAnimationLoop((timeMs: number) => {
  const t = timeMs * 0.001;
  waveTime = t;
  uTime.value = t;

  updateBoat(t);
  updateLeaves(t);

  renderer.render(scene, camera);

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```