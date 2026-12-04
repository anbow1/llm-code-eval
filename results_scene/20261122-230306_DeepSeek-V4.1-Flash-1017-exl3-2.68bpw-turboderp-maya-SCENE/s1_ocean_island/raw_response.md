```ts
import * as THREE from 'three';

const TWO_PI = Math.PI * 2;

interface WaveParam {
  amp: number;
  dirX: number;
  dirZ: number;
  k: number;
  omega: number;
  phase: number;
}

const waveParams: WaveParam[] = [
  { amp: 0.42, dirX: 0.82, dirZ: 0.57, k: TWO_PI / 32.0, omega: 1.05, phase: 0.0 },
  { amp: 0.28, dirX: -0.62, dirZ: 0.78, k: TWO_PI / 20.0, omega: 1.45, phase: 1.9 },
  { amp: 0.18, dirX: 0.95, dirZ: -0.32, k: TWO_PI / 13.0, omega: 1.95, phase: 4.1 },
  { amp: 0.10, dirX: -0.25, dirZ: -0.97, k: TWO_PI / 9.0, omega: 2.55, phase: 2.6 }
];

for (const w of waveParams) {
  const len = Math.hypot(w.dirX, w.dirZ);
  w.dirX /= len;
  w.dirZ /= len;
}

function waveHeightAt(x: number, z: number, t: number): number {
  let h = 0.0;
  for (let i = 0; i < waveParams.length; i++) {
    const w = waveParams[i];
    h += w.amp * Math.sin(w.k * (w.dirX * x + w.dirZ * z) + w.omega * t + w.phase);
  }
  return h;
}

function hash(n: number): number {
  const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return v - Math.floor(v);
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(Math.max((x - edge0) / (edge1 - edge0), 0.0), 1.0);
  return t * t * (3.0 - 2.0 * t);
}

function islandHeight(x: number, z: number): number {
  const angle = Math.atan2(z, x);
  const r = Math.hypot(x, z);
  const warpedR = r + 1.1 * Math.sin(angle * 3.0 + 0.4) + 0.6 * Math.sin(angle * 5.0 - 0.8);
  const base = 10.0 * Math.exp(-(warpedR * warpedR) / 100.0) - 1.0;
  const inland = Math.exp(-(x * x + z * z) / 180.0);
  const bumps =
    0.35 * Math.sin(x * 0.6 + z * 0.18) +
    0.22 * Math.sin(z * 0.83 - x * 0.31 + 1.4) +
    0.12 * Math.sin(x * 1.5 + z * 1.1 + 2.7);
  return base + bumps * inland;
}

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.85;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const fogColor = new THREE.Color(0xb9dfea);
scene.fog = new THREE.Fog(fogColor, 75, 280);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 2000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const sunDirection = new THREE.Vector3().setFromSphericalCoords(
  1,
  THREE.MathUtils.degToRad(78),
  THREE.MathUtils.degToRad(225)
);

const skyVertexShader = `
varying vec3 vDirection;

void main() {
  vec4 worldPosition = modelMatrix * vec4(position, 1.0);
  vDirection = normalize(worldPosition.xyz - cameraPosition);
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;

const skyFragmentShader = `
varying vec3 vDirection;

uniform vec3 uSunDir;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform vec3 uSunColor;

void main() {
  vec3 dir = normalize(vDirection);
  float height = clamp(dir.y, 0.0, 1.0);

  vec3 color = mix(uHorizon, uZenith, pow(height, 0.55));

  float sunDot = max(dot(dir, uSunDir), 0.0);
  color += uSunColor * pow(sunDot, 6.0) * 0.12;

  float disk = smoothstep(0.9994, 0.9998, sunDot);
  color = mix(color, uSunColor * 3.0, disk);

  float horizonBlend = smoothstep(-0.18, 0.02, dir.y);
  color = mix(uHorizon * 0.85, color, horizonBlend);

  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const skyMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uSunDir: { value: sunDirection.clone() },
    uZenith: { value: new THREE.Color(0x1d5f9e) },
    uHorizon: { value: new THREE.Color(0xc6e9f5) },
    uSunColor: { value: new THREE.Color(0xffe6b0) }
  },
  vertexShader: skyVertexShader,
  fragmentShader: skyFragmentShader,
  side: THREE.BackSide,
  depthWrite: false,
  fog: false
});

const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(500, 32, 16), skyMaterial);
skyMesh.frustumCulled = false;
skyMesh.renderOrder = -1;
skyMesh.castShadow = false;
skyMesh.receiveShadow = false;
scene.add(skyMesh);

const sun = new THREE.DirectionalLight(0xffd9a0, 3.2);
sun.position.copy(sunDirection).multiplyScalar(80);
sun.target.position.set(0, 0, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45;
sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45;
sun.shadow.camera.bottom = -45;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 250;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.07;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbfe9ff, 0x4b5a3f, 0.55);
scene.add(hemi);
const ambient = new THREE.AmbientLight(0xffffff, 0.10);
scene.add(ambient);

const oceanVertexShader = `
uniform float uTime;

varying vec3 vWorldPosition;
varying vec3 vNormalW;
varying float vHeight;

#define TWO_PI 6.283185307179586

void sampleWaves(vec2 p, out float h, out vec2 grad) {
  h = 0.0;
  grad = vec2(0.0);

  vec2 d1 = normalize(vec2(0.82, 0.57));
  float k1 = TWO_PI / 32.0;
  float ph1 = k1 * dot(d1, p) + uTime * 1.05 + 0.0;
  h += 0.42 * sin(ph1);
  grad += 0.42 * cos(ph1) * k1 * d1;

  vec2 d2 = normalize(vec2(-0.62, 0.78));
  float k2 = TWO_PI / 20.0;
  float ph2 = k2 * dot(d2, p) + uTime * 1.45 + 1.9;
  h += 0.28 * sin(ph2);
  grad += 0.28 * cos(ph2) * k2 * d2;

  vec2 d3 = normalize(vec2(0.95, -0.32));
  float k3 = TWO_PI / 13.0;
  float ph3 = k3 * dot(d3, p) + uTime * 1.95 + 4.1;
  h += 0.18 * sin(ph3);
  grad += 0.18 * cos(ph3) * k3 * d3;

  vec2 d4 = normalize(vec2(-0.25, -0.97));
  float k4 = TWO_PI / 9.0;
  float ph4 = k4 * dot(d4, p) + uTime * 2.55 + 2.6;
  h += 0.10 * sin(ph4);
  grad += 0.10 * cos(ph4) * k4 * d4;
}

void main() {
  vec2 p = position.xz;
  float h;
  vec2 grad;
  sampleWaves(p, h, grad);

  vec3 n = normalize(vec3(-grad.x, 1.0, -grad.y));
  vec4 world = modelMatrix * vec4(position.x, h, position.z, 1.0);

  vWorldPosition = world.xyz;
  vNormalW = normalize(mat3(modelMatrix) * n);
  vHeight = h;

  gl_Position = projectionMatrix * viewMatrix * world;
}
`;

const oceanFragmentShader = `
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSkyTop;
uniform vec3 uSkyHorizon;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSunColor;
uniform vec3 uFoamColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;

varying vec3 vWorldPosition;
varying vec3 vNormalW;
varying float vHeight;

void main() {
  vec2 p = vWorldPosition.xz;
  vec3 normal = normalize(vNormalW);

  float d1 = sin(p.x * 2.7 + p.y * 1.9 + uTime * 2.2);
  float d2 = sin(p.x * 4.1 - p.y * 3.3 + uTime * 2.7);
  float d3 = sin(p.x * 1.3 + p.y * 3.7 - uTime * 1.8);
  normal = normalize(normal + vec3(-d1 * 0.035 - d2 * 0.018, 0.0, -d3 * 0.030));

  vec3 viewDir = normalize(cameraPosition - vWorldPosition);
  float fresnel = pow(1.0 - max(dot(normal, viewDir), 0.0), 4.0);

  vec3 reflectDir = reflect(-viewDir, normal);
  float skyAmount = clamp(reflectDir.y * 1.6 + 0.35, 0.0, 1.0);
  vec3 skyReflection = mix(uSkyHorizon, uSkyTop, skyAmount);

  vec3 halfDir = normalize(uSunDir + viewDir);
  float specular = pow(max(dot(normal, halfDir), 0.0), 220.0);
  float sunGlow = pow(max(dot(normal, uSunDir), 0.0), 8.0);

  float shoreDist = length(p);
  float shallow = 1.0 - smoothstep(16.0, 32.0, shoreDist);
  vec3 base = mix(uDeepColor, uShallowColor, shallow * 0.8);

  float crest = smoothstep(0.25, 0.9, vHeight);
  base = mix(base, uShallowColor, crest * 0.30);

  vec3 color = base;
  color = mix(color, skyReflection, fresnel * 0.68);
  color += uSunColor * (specular * 2.8 + sunGlow * 0.06);

  float foamPattern = 0.5 + 0.5 * sin(p.x * 1.9 + p.y * 1.4 + uTime * 2.1)
                          * sin(p.x * 3.7 - p.y * 2.6 - uTime * 1.6);

  float crestFoam = smoothstep(0.55, 0.95, vHeight) * (0.35 + 0.65 * foamPattern);
  float shoreBand = smoothstep(13.0, 16.0, shoreDist) * (1.0 - smoothstep(17.5, 24.0, shoreDist));
  float shoreFoam = shoreBand * (0.45 + 0.55 * foamPattern);

  float foam = clamp(crestFoam * 0.6 + shoreFoam * 0.8, 0.0, 1.0);
  color = mix(color, uFoamColor, foam * 0.65);

  float camDist = distance(cameraPosition, vWorldPosition);
  float fogFactor = smoothstep(uFogNear, uFogFar, camDist);
  color = mix(color, uFogColor, fogFactor);

  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const oceanUniforms = {
  uTime: { value: 0.0 },
  uSunDir: { value: sunDirection.clone() },
  uSkyTop: { value: new THREE.Color(0x1d5f9e) },
  uSkyHorizon: { value: new THREE.Color(0xc6e9f5) },
  uDeepColor: { value: new THREE.Color(0x063b5f) },
  uShallowColor: { value: new THREE.Color(0x26b0aa) },
  uSunColor: { value: new THREE.Color(0xffd9a0) },
  uFoamColor: { value: new THREE.Color(0xeafcff) },
  uFogColor: { value: fogColor },
  uFogNear: { value: 75.0 },
  uFogFar: { value: 280.0 }
};

const oceanGeometry = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeometry.rotateX(-Math.PI / 2);

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: oceanUniforms,
  vertexShader: oceanVertexShader,
  fragmentShader: oceanFragmentShader,
  side: THREE.FrontSide,
  fog: false
});

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
ocean.name = 'ocean';
ocean.frustumCulled = false;
scene.add(ocean);

const islandGroup = new THREE.Group();
islandGroup.name = 'island';
islandGroup.receiveShadow = true;

const islandGeometry = new THREE.PlaneGeometry(52, 52, 128, 128);
islandGeometry.rotateX(-Math.PI / 2);

const islandPositions = islandGeometry.getAttribute('position') as THREE.BufferAttribute;
const terrainColors: number[] = [];

const sandColor = new THREE.Color(0xd8c28a);
const wetSandColor = new THREE.Color(0xb29a6b);
const grassColor = new THREE.Color(0x4f8b3a);
const darkGrassColor = new THREE.Color(0x2b5f2a);
const rockColor = new THREE.Color(0x7f786b);

const terrainColor = new THREE.Color();

for (let i = 0; i < islandPositions.count; i++) {
  const x = islandPositions.getX(i);
  const z = islandPositions.getZ(i);
  const h = islandHeight(x, z);
  islandPositions.setY(i, h);

  const hx = (islandHeight(x + 0.8, z) - islandHeight(x - 0.8, z)) / 1.6;
  const hz = (islandHeight(x, z + 0.8) - islandHeight(x, z - 0.8)) / 1.6;
  const slope = Math.hypot(hx, hz);

  const sandMix = 1.0 - smoothstep(1.15, 2.8, h);
  terrainColor.copy(grassColor).lerp(darkGrassColor, smoothstep(2.3, 7.0, h));
  terrainColor.lerp(sandColor, sandMix);
  if (h < 0.25) {
    terrainColor.lerp(wetSandColor, 1.0 - smoothstep(-0.7, 0.25, h));
  }

  const rockMix = Math.max(smoothstep(6.0, 8.8, h), smoothstep(0.75, 1.5, slope) * 0.75);
  terrainColor.lerp(rockColor, rockMix);

  const tint = 0.92 + 0.08 * Math.sin(x * 2.1 + z * 1.7);
  terrainColor.multiplyScalar(tint);

  terrainColors.push(terrainColor.r, terrainColor.g, terrainColor.b);
}

islandPositions.needsUpdate = true;
islandGeometry.setAttribute('color', new THREE.Float32BufferAttribute(terrainColors, 3));
islandGeometry.computeVertexNormals();

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0
});

const terrainMesh = new THREE.Mesh(islandGeometry, islandMaterial);
terrainMesh.name = 'island-terrain';
terrainMesh.castShadow = true;
terrainMesh.receiveShadow = true;
islandGroup.add(terrainMesh);

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2b,
  roughness: 0.88,
  metalness: 0.0
});

const coconutMaterial = new THREE.MeshStandardMaterial({
  color: 0x5a3a20,
  roughness: 0.8,
  metalness: 0.0
});

const rockMaterial = new THREE.MeshStandardMaterial({
  color: 0x6f6d66,
  roughness: 0.96,
  metalness: 0.0
});

interface LeafInstanceData {
  base: THREE.Vector3;
  angle: number;
  tilt: number;
  scale: number;
  phase: number;
}

const leafData: LeafInstanceData[] = [];
const palmSpots: Array<[number, number]> = [
  [5.5, 4.0],
  [-7.0, 4.5],
  [1.5, -7.5],
  [-5.0, -5.0],
  [9.0, -3.0],
  [-10.0, -1.0],
  [3.0, 8.0]
];

for (let p = 0; p < palmSpots.length; p++) {
  const sx = palmSpots[p][0];
  const sz = palmSpots[p][1];
  const ground = islandHeight(sx, sz);
  const palmHeight = 4.6 + hash(p * 7.0 + 3.0) * 1.8;
  const leanAngle = hash(p * 9.0 + 1.0) * TWO_PI;
  const leanAmount = 0.6 + hash(p * 5.0 + 2.0) * 1.2;
  const leanX = Math.cos(leanAngle) * leanAmount;
  const leanZ = Math.sin(leanAngle) * leanAmount;

  const p0 = new THREE.Vector3(sx, ground, sz);
  const p1 = new THREE.Vector3(sx + leanX * 0.25, ground + palmHeight * 0.35, sz + leanZ * 0.25);
  const p2 = new THREE.Vector3(sx + leanX * 0.65, ground + palmHeight * 0.70, sz + leanZ * 0.65);
  const p3 = new THREE.Vector3(sx + leanX, ground + palmHeight, sz + leanZ);

  const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);
  const trunkGeometry = new THREE.TubeGeometry(curve, 20, 0.16, 8, false);
  const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  islandGroup.add(trunk);

  const crown = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), coconutMaterial);
  crown.position.copy(p3).add(new THREE.Vector3(0, 0.12, 0));
  crown.castShadow = true;
  crown.receiveShadow = true;
  islandGroup.add(crown);

  const leafCount = 9;
  for (let i = 0; i < leafCount; i++) {
    const angle = (i / leafCount) * TWO_PI + (hash(p * 19.0 + i) - 0.5) * 0.35;
    const tilt = -0.10 + hash(p * 29.0 + i) * 0.25;
    const scale = 0.85 + hash(p * 41.0 + i) * 0.32;
    leafData.push({
      base: new THREE.Vector3(p3.x, p3.y + 0.15, p3.z),
      angle,
      tilt,
      scale,
      phase: hash(p * 53.0 + i) * TWO_PI
    });
  }
}

const rockSpots: Array<[number, number]> = [
  [8.0, -10.0],
  [-11.0, 4.0],
  [5.0, 11.0],
  [-6.0, -11.0],
  [11.0, 1.0],
  [-2.0, 13.0]
];

const rockGeometry = new THREE.IcosahedronGeometry(1, 1);

for (let i = 0; i < rockSpots.length; i++) {
  const rx = rockSpots[i][0];
  const rz = rockSpots[i][1];
  const g = islandHeight(rx, rz);
  if (g > -0.4) {
    const rock = new THREE.Mesh(rockGeometry, rockMaterial);
    rock.position.set(rx, Math.max(g, 0.1) + 0.25, rz);
    rock.scale.set(
      1.2 + hash(i * 3.0) * 0.8,
      0.6 + hash(i * 3.0 + 1.0) * 0.7,
      1.0 + hash(i * 3.0 + 2.0) * 0.6
    );
    rock.rotation.set(
      hash(i * 3.0 + 3.0) * Math.PI,
      hash(i * 3.0 + 4.0) * Math.PI,
      hash(i * 3.0 + 5.0) * Math.PI
    );
    rock.castShadow = true;
    rock.receiveShadow = true;
    islandGroup.add(rock);
  }
}

function createLeafGeometry(): THREE.BufferGeometry {
  const length = 3.6;
  const segments = 8;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const x = t * length;
    const y = -0.65 * t * t;
    const width = 0.26 * Math.sin(Math.PI * t) + 0.015;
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

const leafGeometry = createLeafGeometry();
const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.68,
  metalness: 0.0,
  side: THREE.DoubleSide
});

const leafMesh = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafData.length);
leafMesh.name = 'palm-leaves';
leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leafMesh.castShadow = true;
leafMesh.receiveShadow = true;
leafMesh.frustumCulled = false;

const leafColor = new THREE.Color();
for (let i = 0; i < leafData.length; i++) {
  leafColor.setHSL(
    0.27 + hash(i * 3.0) * 0.06,
    0.48 + hash(i * 5.0) * 0.15,
    0.32 + hash(i * 7.0) * 0.12
  );
  leafMesh.setColorAt(i, leafColor);
}
if (leafMesh.instanceColor) {
  leafMesh.instanceColor.needsUpdate = true;
}

islandGroup.add(leafMesh);
scene.add(islandGroup);

const leafDummy = new THREE.Object3D();
const leafQuatY = new THREE.Quaternion();
const leafQuatZ = new THREE.Quaternion();
const leafAxisY = new THREE.Vector3(0, 1, 0);
const leafAxisZ = new THREE.Vector3(0, 0, 1);

function updateLeafMatrices(t: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const d = leafData[i];
    const sway = Math.sin(t * 1.6 + d.phase) * 0.10 + Math.sin(t * 2.7 + d.phase * 1.7) * 0.04;
    const lift = Math.sin(t * 1.2 + d.phase * 0.8) * 0.06;

    leafQuatY.setFromAxisAngle(leafAxisY, d.angle + sway * 0.5);
    leafQuatZ.setFromAxisAngle(leafAxisZ, d.tilt + lift);
    leafQuatY.multiply(leafQuatZ);

    leafDummy.position.copy(d.base);
    leafDummy.position.y += Math.sin(t * 1.8 + d.phase) * 0.03;
    leafDummy.quaternion.copy(leafQuatY);
    leafDummy.scale.setScalar(d.scale);
    leafDummy.updateMatrix();

    leafMesh.setMatrixAt(i, leafDummy.matrix);
  }
  leafMesh.instanceMatrix.needsUpdate = true;
}

updateLeafMatrices(0.0);

function createBoat(): THREE.Group {
  const boat = new THREE.Group();
  boat.name = 'boat';

  const hullMaterial = new THREE.MeshStandardMaterial({
    color: 0x9e3b2c,
    roughness: 0.42,
    metalness: 0.08
  });

  const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 18), hullMaterial);
  hull.scale.set(0.82, 0.5, 1.95);
  hull.position.y = 0.14;
  boat.add(hull);

  const deckMaterial = new THREE.MeshStandardMaterial({
    color: 0x8a5a34,
    roughness: 0.75,
    metalness: 0.0
  });

  const deck = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.12, 3.1), deckMaterial);
  deck.position.set(0, 0.5, 0);
  boat.add(deck);

  const cabinMaterial = new THREE.MeshStandardMaterial({
    color: 0xe8dfc8,
    roughness: 0.5,
    metalness: 0.0
  });

  const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.78, 0.45, 1.0), cabinMaterial);
  cabin.position.set(0, 0.78, -0.35);
  boat.add(cabin);

  const windowMaterial = new THREE.MeshStandardMaterial({
    color: 0x182a32,
    roughness: 0.2,
    metalness: 0.25
  });

  for (const side of [-1, 1]) {
    const win = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.16, 0.45), windowMaterial);
    win.position.set(side * 0.4, 0.82, -0.35);
    boat.add(win);
  }

  const mastMaterial = new THREE.MeshStandardMaterial({
    color: 0x5b3a22,
    roughness: 0.8,
    metalness: 0.0
  });

  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.07, 3.3, 10), mastMaterial);
  mast.position.set(0, 2.0, 0.35);
  boat.add(mast);

  const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.9, 8), mastMaterial);
  boom.rotation.x = Math.PI / 2;
  boom.position.set(0, 1.1, -0.55);
  boat.add(boom);

  const sailMaterial = new THREE.MeshStandardMaterial({
    color: 0xf6f1e4,
    roughness: 0.65,
    metalness: 0.0,
    side: THREE.DoubleSide
  });

  const sailGeometry = new THREE.BufferGeometry();
  sailGeometry.setAttribute(
    'position',
    new THREE.BufferAttribute(
      new Float32Array([
        0, 0.0, 0,
        0, 2.95, 0,
        0, 0.15, -1.85
      ]),
      3
    )
  );
  sailGeometry.setIndex([0, 2, 1]);
  sailGeometry.computeVertexNormals();

  const sail = new THREE.Mesh(sailGeometry, sailMaterial);
  sail.position.set(0, 0.62, 0.35);
  boat.add(sail);

  const jibGeometry = new THREE.BufferGeometry();
  jibGeometry.setAttribute(
    'position',
    new THREE.BufferAttribute(
      new Float32Array([
        0, 0.0, 0,
        0, 2.4, 0,
        0, 0.1, 1.25
      ]),
      3
    )
  );
  jibGeometry.setIndex([0, 1, 2]);
  jibGeometry.computeVertexNormals();

  const jib = new THREE.Mesh(jibGeometry, sailMaterial);
  jib.position.set(0, 1.05, 0.35);
  boat.add(jib);

  const flagGeometry = new THREE.BufferGeometry();
  flagGeometry.setAttribute(
    'position',
    new THREE.BufferAttribute(
      new Float32Array([
        0, 0, 0,
        0, 0.28, 0,
        0, 0.14, 0.5
      ]),
      3
    )
  );
  flagGeometry.setIndex([0, 2, 1]);
  flagGeometry.computeVertexNormals();

  const flagMaterial = new THREE.MeshStandardMaterial({
    color: 0xc7352f,
    roughness: 0.7,
    metalness: 0.0,
    side: THREE.DoubleSide
  });

  const flag = new THREE.Mesh(flagGeometry, flagMaterial);
  flag.position.set(0, 3.45, 0.35);
  boat.add(flag);

  boat.traverse((child) => {
    if ((child as THREE.Mesh).isMesh) {
      child.castShadow = true;
      child.receiveShadow = true;
    }
  });

  return boat;
}

const boat = createBoat();
boat.position.set(12, 0.18, 14);
boat.rotation.order = 'YXZ';
scene.add(boat);

const clock = new THREE.Clock();
let waveTime = 0.0;
let firstFrame = true;

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt: waveHeightAt,
  time: () => waveTime
};
(window as any).__boat = boat;
(window as any).__island = islandGroup;
(window as any).__leaves = leafMesh;
(window as any).__sun = sun;

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onResize);

renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 0.05);
  waveTime += delta;
  oceanUniforms.uTime.value = waveTime;

  const boatX = 12.0 + Math.sin(waveTime * 0.045) * 1.5;
  const boatZ = 14.0 + Math.sin(waveTime * 0.037) * 1.5;
  const boatYaw = 2.4 + Math.sin(waveTime * 0.03) * 0.08;

  const centerHeight = waveHeightAt(boatX, boatZ, waveTime);
  boat.position.set(boatX, centerHeight + 0.18, boatZ);

  const fwdX = Math.sin(boatYaw);
  const fwdZ = Math.cos(boatYaw);
  const rightX = Math.cos(boatYaw);
  const rightZ = -Math.sin(boatYaw);

  const hFront = waveHeightAt(boatX + fwdX * 2.0, boatZ + fwdZ * 2.0, waveTime);
  const hBack = waveHeightAt(boatX - fwdX * 2.0, boatZ - fwdZ * 2.0, waveTime);
  const hRight = waveHeightAt(boatX + rightX * 1.2, boatZ + rightZ * 1.2, waveTime);
  const hLeft = waveHeightAt(boatX - rightX * 1.2, boatZ - rightZ * 1.2, waveTime);

  const pitch = -Math.atan2(hFront - hBack, 4.0);
  const roll = Math.atan2(hRight - hLeft, 2.4);
  boat.rotation.set(pitch, boatYaw, roll, 'YXZ');

  updateLeafMatrices(waveTime);

  renderer.render(scene, camera);

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```