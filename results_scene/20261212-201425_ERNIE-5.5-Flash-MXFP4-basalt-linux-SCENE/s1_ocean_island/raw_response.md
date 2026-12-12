```ts
import * as THREE from 'three';

/* -------------------------------------------------------------------------- */
/*  Small procedural helpers                                                   */
/* -------------------------------------------------------------------------- */

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function hash2(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

function valueNoise(x: number, z: number): number {
  const xi = Math.floor(x);
  const zi = Math.floor(z);
  const xf = x - xi;
  const zf = z - zi;
  const u = xf * xf * (3 - 2 * xf);
  const v = zf * zf * (3 - 2 * zf);
  const a = hash2(xi, zi);
  const b = hash2(xi + 1, zi);
  const c = hash2(xi, zi + 1);
  const d = hash2(xi + 1, zi + 1);
  return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}

function fbm(x: number, z: number): number {
  let value = 0;
  let amplitude = 0.5;
  let frequency = 1;
  for (let i = 0; i < 4; i++) {
    value += amplitude * valueNoise(x * frequency, z * frequency);
    frequency *= 2.03;
    amplitude *= 0.5;
  }
  return value;
}

let randomSeed = 1337;
function rand(): number {
  randomSeed = (randomSeed * 1664525 + 1013904223) >>> 0;
  return randomSeed / 4294967296;
}

/* -------------------------------------------------------------------------- */
/*  Island height field                                                       */
/* -------------------------------------------------------------------------- */

function islandHeightAt(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const angle = Math.atan2(z, x);
  const edgeNoise = fbm(Math.cos(angle) * 2.3 + 7.1, Math.sin(angle) * 2.3 - 3.7);
  const edge = 21.5 * (0.88 + 0.18 * edgeNoise);
  const rn = r / edge;
  const radial = Math.max(0, 1 - rn);

  let h = 10.8 * Math.pow(radial, 1.75);
  h += (fbm(x * 0.22 + 3.2, z * 0.22 - 7.4) - 0.5) * 2.6 * smoothstep(0.04, 0.55, radial);
  h += (fbm(x * 0.55 - 2.1, z * 0.55 + 4.8) - 0.5) * 0.7 * smoothstep(0.15, 0.75, radial);
  h -= 1.7 * smoothstep(0.82, 1.12, rn);
  return h;
}

/* -------------------------------------------------------------------------- */
/*  Ocean wave function (must match GLSL below)                               */
/* -------------------------------------------------------------------------- */

const WAVES = [
  { amp: 0.38, dx: 0.8, dz: 0.6, k: 0.1745, omega: 1.3, phase: 0.0 },
  { amp: 0.26, dx: -0.6, dz: 0.8, k: 0.2856, omega: 1.67, phase: 1.7 },
  { amp: 0.15, dx: 0.96, dz: -0.28, k: 0.4488, omega: 2.1, phase: 4.1 },
  { amp: 0.09, dx: -0.8, dz: -0.6, k: 0.6614, omega: 2.55, phase: 2.3 },
  { amp: 0.05, dx: 0.28, dz: 0.96, k: 0.7854, omega: 2.77, phase: 5.2 },
];

function oceanHeightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    h += w.amp * Math.sin((x * w.dx + z * w.dz) * w.k - t * w.omega + w.phase);
  }
  return h;
}

/* -------------------------------------------------------------------------- */
/*  Renderer, scene, camera                                                   */
/* -------------------------------------------------------------------------- */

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
renderer.setClearColor(0xcfe6f2, 1);
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xcfe6f2, 70, 240);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.1,
  1000,
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

/* -------------------------------------------------------------------------- */
/*  Sun direction and sky                                                     */
/* -------------------------------------------------------------------------- */

const sunDirection = new THREE.Vector3(-0.55, 0.22, -0.8).normalize();

const skyUniforms = {
  uSunDir: { value: sunDirection },
  uZenithColor: { value: new THREE.Color(0x2f6fae) },
  uHorizonColor: { value: new THREE.Color(0xcfe6f2) },
  uSunColor: { value: new THREE.Color(0xffe2b0) },
};

const skyVertexShader = /* glsl */ `
  varying vec3 vWorldPosition;

  void main() {
    vec4 world = modelMatrix * vec4(position, 1.0);
    vWorldPosition = world.xyz;
    gl_Position = projectionMatrix * viewMatrix * world;
  }
`;

const skyFragmentShader = /* glsl */ `
  uniform vec3 uSunDir;
  uniform vec3 uZenithColor;
  uniform vec3 uHorizonColor;
  uniform vec3 uSunColor;

  varying vec3 vWorldPosition;

  void main() {
    vec3 dir = normalize(vWorldPosition);
    float h = clamp(dir.y, 0.0, 1.0);
    vec3 sky = mix(uHorizonColor, uZenithColor, pow(h, 0.55));

    if (dir.y < 0.0) {
      sky = mix(uHorizonColor, uHorizonColor * 0.8, clamp(-dir.y * 4.0, 0.0, 1.0));
    }

    float sunDot = max(dot(dir, uSunDir), 0.0);
    float disc = smoothstep(0.9994, 0.9998, sunDot);
    float glow = pow(sunDot, 180.0) * 0.55 + pow(sunDot, 12.0) * 0.06;

    vec3 color = sky + uSunColor * (disc * 5.0 + glow);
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
skyMaterial.fog = false;

const sky = new THREE.Mesh(new THREE.SphereGeometry(450, 32, 16), skyMaterial);
sky.renderOrder = -1;
sky.frustumCulled = false;
scene.add(sky);

/* -------------------------------------------------------------------------- */
/*  Lights                                                                    */
/* -------------------------------------------------------------------------- */

const sun = new THREE.DirectionalLight(0xfff1d0, 3.0);
sun.position.copy(sunDirection).multiplyScalar(120);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50;
sun.shadow.camera.right = 50;
sun.shadow.camera.top = 50;
sun.shadow.camera.bottom = -50;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 300;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
sun.shadow.camera.updateProjectionMatrix();
sun.target.position.set(0, 0, 0);
scene.add(sun);
scene.add(sun.target);

const hemisphere = new THREE.HemisphereLight(0x9fc7e8, 0x4a5a3a, 1.15);
scene.add(hemisphere);

const fillLight = new THREE.DirectionalLight(0xbfe3ff, 0.85);
fillLight.position.set(30, 20, 30);
scene.add(fillLight);

const ambient = new THREE.AmbientLight(0xffffff, 0.12);
scene.add(ambient);

/* -------------------------------------------------------------------------- */
/*  Ocean                                                                     */
/* -------------------------------------------------------------------------- */

const oceanUniforms = {
  uTime: { value: 0 },
  uSunDir: { value: sunDirection },
  uDeepColor: { value: new THREE.Color(0x052a3a) },
  uShallowColor: { value: new THREE.Color(0x0e8f8f) },
  uSkyColor: { value: new THREE.Color(0x9fd4e8) },
  uHorizonColor: { value: new THREE.Color(0xcfe6f2) },
  uFoamColor: { value: new THREE.Color(0xeaf7f5) },
  uFogColor: { value: new THREE.Color(0xcfe6f2) },
  uFogNear: { value: 70 },
  uFogFar: { value: 240 },
};

const oceanVertexShader = /* glsl */ `
  uniform float uTime;

  varying vec3 vWorldPos;
  varying vec3 vNormal;
  varying float vHeight;
  varying float vCrest;

  float waveHeight(vec2 p, float t) {
    float h = 0.0;
    h += 0.38 * sin(dot(p, vec2(0.8, 0.6)) * 0.1745 - t * 1.30 + 0.0);
    h += 0.26 * sin(dot(p, vec2(-0.6, 0.8)) * 0.2856 - t * 1.67 + 1.7);
    h += 0.15 * sin(dot(p, vec2(0.96, -0.28)) * 0.4488 - t * 2.10 + 4.1);
    h += 0.09 * sin(dot(p, vec2(-0.8, -0.6)) * 0.6614 - t * 2.55 + 2.3);
    h += 0.05 * sin(dot(p, vec2(0.28, 0.96)) * 0.7854 - t * 2.77 + 5.2);
    return h;
  }

  vec2 waveGradient(vec2 p, float t) {
    vec2 g = vec2(0.0);
    float ph;

    ph = dot(p, vec2(0.8, 0.6)) * 0.1745 - t * 1.30 + 0.0;
    g += 0.38 * 0.1745 * vec2(0.8, 0.6) * cos(ph);

    ph = dot(p, vec2(-0.6, 0.8)) * 0.2856 - t * 1.67 + 1.7;
    g += 0.26 * 0.2856 * vec2(-0.6, 0.8) * cos(ph);

    ph = dot(p, vec2(0.96, -0.28)) * 0.4488 - t * 2.10 + 4.1;
    g += 0.15 * 0.4488 * vec2(0.96, -0.28) * cos(ph);

    ph = dot(p, vec2(-0.8, -0.6)) * 0.6614 - t * 2.55 + 2.3;
    g += 0.09 * 0.6614 * vec2(-0.8, -0.6) * cos(ph);

    ph = dot(p, vec2(0.28, 0.96)) * 0.7854 - t * 2.77 + 5.2;
    g += 0.05 * 0.7854 * vec2(0.28, 0.96) * cos(ph);

    return g;
  }

  void main() {
    vec2 p = position.xz;
    float h = waveHeight(p, uTime);
    vec3 displaced = vec3(position.x, h, position.z);
    vec4 world = modelMatrix * vec4(displaced, 1.0);

    vWorldPos = world.xyz;
    vHeight = h;

    vec2 grad = waveGradient(p, uTime);
    vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
    vCrest = smoothstep(0.45, 0.9, h);

    gl_Position = projectionMatrix * viewMatrix * world;
  }
`;

const oceanFragmentShader = /* glsl */ `
  uniform float uTime;
  uniform vec3 uSunDir;
  uniform vec3 uDeepColor;
  uniform vec3 uShallowColor;
  uniform vec3 uSkyColor;
  uniform vec3 uHorizonColor;
  uniform vec3 uFoamColor;
  uniform vec3 uFogColor;
  uniform float uFogNear;
  uniform float uFogFar;

  varying vec3 vWorldPos;
  varying vec3 vNormal;
  varying float vHeight;
  varying float vCrest;

  void main() {
    vec3 N = normalize(vNormal);
    vec2 p = vWorldPos.xz;
    float t = uTime;

    float d1 = cos(p.x * 1.7 + p.y * 0.9 + t * 2.1);
    float d2 = cos(p.y * 1.9 - p.x * 0.7 + t * 1.7);
    float d3 = cos(p.x * 3.1 - p.y * 2.2 - t * 3.0);
    float d4 = cos(p.y * 3.3 + p.x * 1.4 + t * 2.6);

    N = normalize(N + vec3(-0.035 * d1 - 0.02 * d3, 0.0, -0.035 * d2 - 0.02 * d4));

    vec3 V = normalize(cameraPosition - vWorldPos);
    float NdotV = clamp(dot(N, V), 0.0, 1.0);
    float fresnel = 0.02 + 0.98 * pow(1.0 - NdotV, 5.0);

    vec3 R = reflect(-V, N);
    vec3 skyRef = mix(uHorizonColor, uSkyColor, smoothstep(0.0, 0.65, R.y));

    float shore = 1.0 - smoothstep(17.0, 32.0, length(p));
    float shallowMix = clamp(shore * 0.75 + (vHeight + 0.9) * 0.18, 0.0, 1.0);
    vec3 water = mix(uDeepColor, uShallowColor, shallowMix);
    water += uShallowColor * pow(max(vHeight, 0.0), 2.0) * 0.25;

    vec3 color = mix(water, skyRef, fresnel * 0.9);

    vec3 H = normalize(uSunDir + V);
    float spec = pow(max(dot(N, H), 0.0), 260.0) * 3.0
               + pow(max(dot(N, H), 0.0), 28.0) * 0.18;
    color += vec3(1.0, 0.82, 0.58) * spec;

    float crestFoam = smoothstep(0.52, 0.88, vHeight);
    float n = sin(p.x * 2.1 + t * 1.3) * sin(p.y * 2.7 - t * 1.1);
    float foamPattern = smoothstep(0.15, 0.85, n * 0.5 + 0.5);
    float crest = crestFoam * (0.35 + 0.65 * foamPattern);

    float r = length(p);
    float ring = smoothstep(18.5, 20.5, r) * (1.0 - smoothstep(22.0, 26.0, r));
    float shoreFoam = ring * (0.45 + 0.55 * (0.5 + 0.5 * sin(r * 2.2 - t * 1.8)));

    float foam = clamp(crest + shoreFoam * 0.8, 0.0, 1.0);
    color = mix(color, uFoamColor, foam * 0.75);

    float dist = distance(cameraPosition, vWorldPos);
    float fogFactor = smoothstep(uFogNear, uFogFar, dist);
    color = mix(color, uFogColor, fogFactor);

    gl_FragColor = vec4(color, 1.0);

    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: oceanUniforms,
  vertexShader: oceanVertexShader,
  fragmentShader: oceanFragmentShader,
  side: THREE.FrontSide,
});
oceanMaterial.fog = false;

const oceanGeometry = new THREE.PlaneGeometry(500, 500, 256, 256);
oceanGeometry.rotateX(-Math.PI / 2);

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
ocean.frustumCulled = false;
scene.add(ocean);

/* -------------------------------------------------------------------------- */
/*  Island                                                                    */
/* -------------------------------------------------------------------------- */

const islandGeometry = new THREE.PlaneGeometry(52, 52, 160, 160);
islandGeometry.rotateX(-Math.PI / 2);

const islandPosition = islandGeometry.getAttribute('position') as THREE.BufferAttribute;
for (let i = 0; i < islandPosition.count; i++) {
  const x = islandPosition.getX(i);
  const z = islandPosition.getZ(i);
  islandPosition.setY(i, islandHeightAt(x, z));
}
islandPosition.needsUpdate = true;
islandGeometry.computeVertexNormals();

const islandNormal = islandGeometry.getAttribute('normal') as THREE.BufferAttribute;
const islandColors = new Float32Array(islandPosition.count * 3);

const wetSand = new THREE.Color(0x9b8a63);
const sand = new THREE.Color(0xd8c08a);
const grass = new THREE.Color(0x3f7a2a);
const darkGrass = new THREE.Color(0x2b5a1e);
const rock = new THREE.Color(0x5b554c);
const tempColor = new THREE.Color();

for (let i = 0; i < islandPosition.count; i++) {
  const x = islandPosition.getX(i);
  const z = islandPosition.getZ(i);
  const h = islandPosition.getY(i);
  const slope = 1 - islandNormal.getY(i);

  if (h < 0.35) {
    tempColor.copy(wetSand);
  } else if (h < 1.7) {
    tempColor.copy(sand);
  } else if (h < 2.6) {
    tempColor.copy(sand).lerp(grass, smoothstep(1.7, 2.6, h));
  } else {
    tempColor.copy(grass).lerp(darkGrass, fbm(x * 0.4 + 1.0, z * 0.4 - 2.0));
  }

  if (slope > 0.28) {
    tempColor.lerp(rock, smoothstep(0.28, 0.65, slope) * 0.85);
  }
  if (h > 8.2) {
    tempColor.lerp(rock, smoothstep(8.2, 11.5, h) * 0.35);
  }

  const variation = 0.9 + fbm(x * 0.7 - 4.0, z * 0.7 + 2.0) * 0.2;
  tempColor.multiplyScalar(variation);

  islandColors[i * 3] = tempColor.r;
  islandColors[i * 3 + 1] = tempColor.g;
  islandColors[i * 3 + 2] = tempColor.b;
}

islandGeometry.setAttribute('color', new THREE.BufferAttribute(islandColors, 3));

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0,
});

const island = new THREE.Mesh(islandGeometry, islandMaterial);
island.castShadow = true;
island.receiveShadow = true;
scene.add(island);

/* -------------------------------------------------------------------------- */
/*  Palm trees and one instanced leaf mesh                                    */
/* -------------------------------------------------------------------------- */

interface LeafData {
  position: THREE.Vector3;
  yaw: number;
  droop: number;
  scale: number;
  phase: number;
}

function createLeafGeometry(): THREE.BufferGeometry {
  const segments = 8;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const x = t * 2.5;
    const width = 0.38 * Math.pow(Math.sin(Math.PI * t), 0.65);
    const y = 0.12 * Math.sin(Math.PI * t) - 0.35 * t * t;
    positions.push(x, y, -width);
    positions.push(x, y, width);
  }

  for (let i = 0; i < segments; i++) {
    const a = i * 2;
    const b = a + 1;
    const c = a + 2;
    const d = a + 3;
    indices.push(a, c, b, b, c, d);
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

const palmSpots = [
  { x: -8.5, z: -6.5, scale: 1.0, phase: 0.3 },
  { x: 7.5, z: -9.0, scale: 0.92, phase: 1.7 },
  { x: 10.5, z: 4.5, scale: 1.05, phase: 3.1 },
  { x: -6.0, z: 8.5, scale: 0.95, phase: 4.4 },
  { x: 0.5, z: -13.0, scale: 0.86, phase: 2.2 },
  { x: -12.0, z: 1.5, scale: 0.9, phase: 5.3 },
  { x: 3.5, z: 12.0, scale: 0.82, phase: 0.9 },
];

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2f,
  roughness: 0.92,
  metalness: 0.0,
});

const leafData: LeafData[] = [];

for (const spot of palmSpots) {
  const baseY = islandHeightAt(spot.x, spot.z);
  const height = (4.2 + rand() * 1.4) * spot.scale;
  const leanAngle = rand() * Math.PI * 2;
  const lean = 0.6 + rand() * 0.8;

  const base = new THREE.Vector3(spot.x, baseY - 0.1, spot.z);
  const p1 = new THREE.Vector3(
    spot.x + Math.cos(leanAngle) * lean * 0.2,
    baseY + height * 0.35,
    spot.z + Math.sin(leanAngle) * lean * 0.2,
  );
  const p2 = new THREE.Vector3(
    spot.x + Math.cos(leanAngle) * lean * 0.6,
    baseY + height * 0.7,
    spot.z + Math.sin(leanAngle) * lean * 0.6,
  );
  const top = new THREE.Vector3(
    spot.x + Math.cos(leanAngle) * lean,
    baseY + height,
    spot.z + Math.sin(leanAngle) * lean,
  );

  const curve = new THREE.CatmullRomCurve3([base, p1, p2, top]);
  const trunkGeometry = new THREE.TubeGeometry(curve, 14, 0.11 * spot.scale, 6, false);
  const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);

  const leavesPerPalm = 9;
  for (let j = 0; j < leavesPerPalm; j++) {
    const yaw = (j / leavesPerPalm) * Math.PI * 2 + spot.phase + (rand() - 0.5) * 0.25;
    const droop = 0.18 + (j % 3) * 0.1 + rand() * 0.12;
    const leafScale = (0.8 + rand() * 0.35) * spot.scale;

    leafData.push({
      position: top.clone(),
      yaw,
      droop,
      scale: leafScale,
      phase: rand() * Math.PI * 2,
    });
  }
}

const leafGeometry = createLeafGeometry();
const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.8,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafData.length);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;

for (let i = 0; i < leafData.length; i++) {
  const color = new THREE.Color();
  color.setHSL(0.27 + rand() * 0.05, 0.55, 0.28 + rand() * 0.12);
  leaves.setColorAt(i, color);
}
if (leaves.instanceColor) {
  leaves.instanceColor.needsUpdate = true;
}

scene.add(leaves);

const leafDummy = new THREE.Object3D();
const leafEuler = new THREE.Euler();
const leafQuaternion = new THREE.Quaternion();

function updateLeaves(time: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const leaf = leafData[i];
    const sway =
      Math.sin(time * 1.6 + leaf.phase) * 0.09 +
      Math.sin(time * 2.7 + leaf.phase * 1.7) * 0.035;

    const yaw = leaf.yaw + sway * 0.6;
    const droop = leaf.droop + Math.sin(time * 1.9 + leaf.phase * 0.8) * 0.06;

    leafEuler.set(0, yaw, -droop, 'YXZ');
    leafQuaternion.setFromEuler(leafEuler);

    leafDummy.position.copy(leaf.position);
    leafDummy.position.x += Math.sin(time * 1.3 + leaf.phase) * 0.04;
    leafDummy.position.z += Math.cos(time * 1.1 + leaf.phase) * 0.04;
    leafDummy.quaternion.copy(leafQuaternion);
    leafDummy.scale.setScalar(leaf.scale);
    leafDummy.updateMatrix();

    leaves.setMatrixAt(i, leafDummy.matrix);
  }

  leaves.instanceMatrix.needsUpdate = true;
}

/* -------------------------------------------------------------------------- */
/*  Boat                                                                      */
/* -------------------------------------------------------------------------- */

const boat = new THREE.Group();
boat.name = 'Boat';
boat.rotation.order = 'YXZ';

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0xf4f1e8,
  roughness: 0.42,
  metalness: 0.05,
});

const hullGeometry = new THREE.SphereGeometry(
  1,
  32,
  16,
  0,
  Math.PI * 2,
  Math.PI / 2,
  Math.PI / 2,
);
const hull = new THREE.Mesh(hullGeometry, hullMaterial);
hull.scale.set(0.78, 0.55, 2.05);
hull.position.y = 0.02;
boat.add(hull);

const deckMaterial = new THREE.MeshStandardMaterial({
  color: 0x8b5a2b,
  roughness: 0.7,
  metalness: 0.0,
});
const deck = new THREE.Mesh(new THREE.BoxGeometry(1.35, 0.1, 3.5), deckMaterial);
deck.position.y = 0.03;
boat.add(deck);

const cabinMaterial = new THREE.MeshStandardMaterial({
  color: 0xf7f3e8,
  roughness: 0.5,
  metalness: 0.02,
});
const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.5, 1.0), cabinMaterial);
cabin.position.set(0, 0.33, -0.55);
boat.add(cabin);

const cabinRoof = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.08, 1.1), cabinMaterial);
cabinRoof.position.set(0, 0.62, -0.55);
boat.add(cabinRoof);

const windowMaterial = new THREE.MeshStandardMaterial({
  color: 0x16313d,
  roughness: 0.18,
  metalness: 0.25,
});
const cabinWindow = new THREE.Mesh(new THREE.BoxGeometry(0.86, 0.18, 0.02), windowMaterial);
cabinWindow.position.set(0, 0.4, -0.04);
boat.add(cabinWindow);

const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2f,
  roughness: 0.8,
  metalness: 0.0,
});
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 3.0, 8), mastMaterial);
mast.position.set(0, 1.55, 0.35);
boat.add(mast);

const sailShape = new THREE.Shape();
sailShape.moveTo(0, 0);
sailShape.lineTo(0, 2.5);
sailShape.quadraticCurveTo(1.1, 1.5, 1.75, 0.08);
sailShape.lineTo(0, 0);

const sailGeometry = new THREE.ShapeGeometry(sailShape, 12);
const sailPosition = sailGeometry.getAttribute('position') as THREE.BufferAttribute;
for (let i = 0; i < sailPosition.count; i++) {
  const x = sailPosition.getX(i);
  const y = sailPosition.getY(i);
  const billow =
    0.12 *
    Math.sin((x / 1.75) * Math.PI) *
    Math.sin((y / 2.5) * Math.PI);
  sailPosition.setZ(i, billow);
}
sailPosition.needsUpdate = true;
sailGeometry.computeVertexNormals();

const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xfff7e6,
  roughness: 0.85,
  metalness: 0.0,
  side: THREE.DoubleSide,
});
const sail = new THREE.Mesh(sailGeometry, sailMaterial);
sail.position.set(0.06, 0.45, 0.38);
boat.add(sail);

boat.traverse((object) => {
  if (object instanceof THREE.Mesh) {
    object.castShadow = true;
    object.receiveShadow = true;
  }
});

scene.add(boat);

function updateBoat(time: number): void {
  const bx = 12 + Math.sin(time * 0.035) * 0.7;
  const bz = 14 + Math.cos(time * 0.028) * 0.5;
  const yaw = -0.65 + Math.sin(time * 0.02) * 0.08;

  const h = oceanHeightAt(bx, bz, time);

  const forwardX = Math.sin(yaw);
  const forwardZ = Math.cos(yaw);
  const rightX = Math.cos(yaw);
  const rightZ = -Math.sin(yaw);

  const hFront = oceanHeightAt(bx + forwardX * 1.6, bz + forwardZ * 1.6, time);
  const hBack = oceanHeightAt(bx - forwardX * 1.6, bz - forwardZ * 1.6, time);
  const hRight = oceanHeightAt(bx + rightX * 0.65, bz + rightZ * 0.65, time);
  const hLeft = oceanHeightAt(bx - rightX * 0.65, bz - rightZ * 0.65, time);

  const pitch = THREE.MathUtils.clamp(-Math.atan2(hFront - hBack, 3.2), -0.35, 0.35);
  const roll = THREE.MathUtils.clamp(Math.atan2(hRight - hLeft, 1.3), -0.35, 0.35);

  boat.position.set(bx, h + 0.42, bz);
  boat.rotation.set(pitch, yaw, roll);
}

/* -------------------------------------------------------------------------- */
/*  Resize                                                                    */
/* -------------------------------------------------------------------------- */

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onResize);

/* -------------------------------------------------------------------------- */
/*  Animation loop                                                            */
/* -------------------------------------------------------------------------- */

const clock = new THREE.Clock();
let waveTime = 0;
let ready = false;

updateBoat(0);
updateLeaves(0);

function animate(): void {
  const delta = Math.min(clock.getDelta(), 0.05);
  waveTime += delta;

  oceanUniforms.uTime.value = waveTime;
  updateBoat(waveTime);
  updateLeaves(waveTime);

  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
}

renderer.setAnimationLoop(animate);

/* -------------------------------------------------------------------------- */
/*  Testing hooks                                                             */
/* -------------------------------------------------------------------------- */

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sun = sun;
(window as any).__island = island;
(window as any).__boat = boat;
(window as any).__leaves = leaves;
(window as any).__ocean = {
  heightAt: oceanHeightAt,
  time: () => waveTime,
};
```