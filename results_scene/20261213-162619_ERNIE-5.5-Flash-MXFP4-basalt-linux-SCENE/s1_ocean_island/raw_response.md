```ts
import * as THREE from 'three';

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));
renderer.setSize(window.innerWidth, window.innerHeight);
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
scene.background = new THREE.Color(0x87b7d9);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  2000,
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

let waveTime = 0;

const horizonColor = new THREE.Color(0xb9d8ea);
const skyTopColor = new THREE.Color(0x2f6fb0);
const sunColor = new THREE.Color(0xfff2cc);
const deepWaterColor = new THREE.Color(0x063b52);
const shallowWaterColor = new THREE.Color(0x1b8a9a);

const sunDirection = new THREE.Vector3(-0.45, 0.52, -0.72).normalize();

scene.fog = new THREE.Fog(horizonColor, 110, 430);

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
  return (
    a * (1 - u) * (1 - v) +
    b * u * (1 - v) +
    c * (1 - u) * v +
    d * u * v
  );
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

function mulberry32(seed: number): () => number {
  let a = seed;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const t = THREE.MathUtils.clamp(1 - r / 23, 0, 1);
  let h = 11.2 * Math.pow(t, 1.55);
  const n = fbm(x * 0.16 + 11.3, z * 0.16 - 7.1);
  h += (n - 0.47) * 2.4 * Math.min(1, t * 2.8);
  h += (fbm(x * 0.55 - 3.2, z * 0.55 + 8.4) - 0.5) * 0.35 * t;
  h -= 2.4 * smoothstep(20, 27.5, r);
  return h;
}

interface WaveDef {
  dx: number;
  dz: number;
  wavelength: number;
  amplitude: number;
  speed: number;
}

interface Wave extends WaveDef {
  k: number;
  omega: number;
}

const rawWaves: WaveDef[] = [
  { dx: 1.0, dz: 0.35, wavelength: 18.0, amplitude: 0.42, speed: 1.3 },
  { dx: -0.55, dz: 1.0, wavelength: 11.0, amplitude: 0.22, speed: 1.8 },
  { dx: 0.8, dz: -0.6, wavelength: 7.0, amplitude: 0.12, speed: 2.4 },
  { dx: -0.2, dz: -1.0, wavelength: 26.0, amplitude: 0.3, speed: 0.9 },
];

const waves: Wave[] = rawWaves.map((w) => {
  const len = Math.hypot(w.dx, w.dz);
  const k = (Math.PI * 2) / w.wavelength;
  return {
    dx: w.dx / len,
    dz: w.dz / len,
    wavelength: w.wavelength,
    amplitude: w.amplitude,
    speed: w.speed,
    k,
    omega: w.speed * k,
  };
});

function oceanHeightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of waves) {
    const phase = (x * w.dx + z * w.dz) * w.k - t * w.omega;
    h += w.amplitude * Math.sin(phase);
  }
  return h;
}

const waveHeightGLSL = waves
  .map(
    (w) =>
      `  h += ${w.amplitude.toFixed(6)} * sin(dot(p, vec2(${w.dx.toFixed(
        6,
      )}, ${w.dz.toFixed(6)})) * ${w.k.toFixed(6)} - t * ${w.omega.toFixed(
        6,
      )});`,
  )
  .join('\n');

const waveGradientGLSL = waves
  .map(
    (w) =>
      `  grad += vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(
        6,
      )}) * (${w.amplitude.toFixed(6)} * ${w.k.toFixed(
        6,
      )} * cos(dot(p, vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(
        6,
      )})) * ${w.k.toFixed(6)} - t * ${w.omega.toFixed(6)}));`,
  )
  .join('\n');

const waveFunctions = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
${waveHeightGLSL}
  return h;
}

vec2 waveGradient(vec2 p, float t) {
  vec2 grad = vec2(0.0);
${waveGradientGLSL}
  return grad;
}
`;

const skyVertexShader = `
varying vec3 vWorldPosition;

void main() {
  vec4 worldPosition = modelMatrix * vec4(position, 1.0);
  vWorldPosition = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;

const skyFragmentShader = `
uniform vec3 uSunDirection;
uniform vec3 uTopColor;
uniform vec3 uHorizonColor;
uniform vec3 uSunColor;

varying vec3 vWorldPosition;

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}

float noise21(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm21(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 4; i++) {
    v += a * noise21(p);
    p = p * 2.03 + 17.1;
    a *= 0.5;
  }
  return v;
}

void main() {
  vec3 dir = normalize(vWorldPosition - cameraPosition);
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 sky = mix(uHorizonColor, uTopColor, pow(h, 0.55));

  if (dir.y > 0.015) {
    vec2 cuv = dir.xz / (dir.y + 0.18);
    float clouds = fbm21(cuv * 1.35 + vec2(3.2, 1.7));
    clouds = smoothstep(0.52, 0.78, clouds);
    clouds *= smoothstep(0.015, 0.18, dir.y);
    vec3 cloudColor = mix(
      vec3(0.70, 0.77, 0.84),
      vec3(1.0, 0.98, 0.94),
      smoothstep(0.35, 0.9, clouds)
    );
    sky = mix(sky, cloudColor, clouds * 0.55);
  }

  float sunDot = max(dot(dir, uSunDirection), 0.0);
  float disk = smoothstep(0.9993, 0.99985, sunDot);
  float glow = pow(sunDot, 96.0) * 0.45 + pow(sunDot, 12.0) * 0.08;
  sky += uSunColor * (disk * 7.0 + glow);

  gl_FragColor = vec4(sky, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const skyMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uSunDirection: { value: sunDirection },
    uTopColor: { value: skyTopColor },
    uHorizonColor: { value: horizonColor },
    uSunColor: { value: sunColor },
  },
  vertexShader: skyVertexShader,
  fragmentShader: skyFragmentShader,
  side: THREE.BackSide,
  depthWrite: false,
  fog: false,
});

const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(1200, 32, 16), skyMaterial);
skyMesh.renderOrder = -1;
scene.add(skyMesh);

const sun = new THREE.DirectionalLight(0xfff1d0, 3.0);
sun.position.copy(sunDirection).multiplyScalar(120);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55;
sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55;
sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 300;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.04;
sun.shadow.camera.updateProjectionMatrix();
sun.target.position.set(0, 0, 0);
scene.add(sun);
scene.add(sun.target);
(window as any).__sun = sun;

const hemi = new THREE.HemisphereLight(0xbcd9ff, 0x4a5a3a, 1.1);
scene.add(hemi);

const oceanVertexShader = `
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;

${waveFunctions}

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float h = waveHeight(p, uTime);
  pos.y += h;

  vec2 grad = waveGradient(p, uTime);
  vec4 world = modelMatrix * vec4(pos, 1.0);

  vWorldPos = world.xyz;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vWaveHeight = h;

  gl_Position = projectionMatrix * viewMatrix * world;
}
`;

const oceanFragmentShader = `
uniform float uTime;
uniform vec3 uSunDirection;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uHorizonColor;
uniform vec3 uSunColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;

varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float ndv = max(dot(N, V), 0.0);

  float fresnel = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
  float heightMix = smoothstep(-0.9, 0.9, vWaveHeight);
  vec3 base = mix(uDeepColor, uShallowColor, heightMix * 0.65 + 0.1);

  vec3 R = reflect(-V, N);
  float skyFactor = smoothstep(-0.05, 0.65, R.y);
  vec3 reflected = mix(uHorizonColor, uSkyColor, skyFactor);
  vec3 color = mix(base, reflected, fresnel * 0.85);

  vec3 H = normalize(uSunDirection + V);
  float spec = pow(max(dot(N, H), 0.0), 180.0) * 2.8;
  spec += pow(max(dot(N, H), 0.0), 24.0) * 0.12;
  color += uSunColor * spec;

  float foamPattern =
    0.55 +
    0.45 * sin(vWorldPos.x * 2.7 + vWorldPos.z * 3.3 + uTime * 1.8);
  float foam = smoothstep(0.72, 1.02, vWaveHeight) * foamPattern;
  foam *= smoothstep(0.0, 0.35, vWaveHeight);
  color = mix(color, vec3(0.92, 0.96, 0.95), clamp(foam, 0.0, 0.65));

  float dist = length(cameraPosition - vWorldPos);
  float fogFactor = smoothstep(uFogNear, uFogFar, dist);
  color = mix(color, uFogColor, fogFactor);

  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const oceanUniforms = {
  uTime: { value: 0 },
  uSunDirection: { value: sunDirection },
  uDeepColor: { value: deepWaterColor },
  uShallowColor: { value: shallowWaterColor },
  uSkyColor: { value: skyTopColor },
  uHorizonColor: { value: horizonColor },
  uSunColor: { value: sunColor },
  uFogColor: { value: horizonColor },
  uFogNear: { value: 110 },
  uFogFar: { value: 430 },
};

const oceanGeometry = new THREE.PlaneGeometry(800, 800, 256, 256);
oceanGeometry.rotateX(-Math.PI / 2);

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: oceanUniforms,
  vertexShader: oceanVertexShader,
  fragmentShader: oceanFragmentShader,
});

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
scene.add(ocean);

(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number) => oceanHeightAt(x, z, t),
  time: () => waveTime,
};

const islandGroup = new THREE.Group();
scene.add(islandGroup);

const terrainGeometry = new THREE.PlaneGeometry(48, 48, 128, 128);
terrainGeometry.rotateX(-Math.PI / 2);

const terrainPositions = terrainGeometry.attributes.position as THREE.BufferAttribute;
const terrainColors: number[] = [];

const wetSandColor = new THREE.Color(0x9b8a62);
const sandColor = new THREE.Color(0xd8c08a);
const grassColor = new THREE.Color(0x4f7a2a);
const darkGrassColor = new THREE.Color(0x2f5d22);
const rockColor = new THREE.Color(0x6f6a5e);
const tempColor = new THREE.Color();

for (let i = 0; i < terrainPositions.count; i++) {
  const x = terrainPositions.getX(i);
  const z = terrainPositions.getZ(i);
  const h = islandHeight(x, z);
  terrainPositions.setY(i, h);

  if (h < 0.35) {
    tempColor.copy(wetSandColor).lerp(sandColor, smoothstep(-1.0, 0.35, h));
  } else if (h < 1.6) {
    tempColor.copy(sandColor).lerp(grassColor, smoothstep(0.35, 1.6, h));
  } else if (h < 6.8) {
    tempColor.copy(grassColor).lerp(darkGrassColor, smoothstep(1.6, 6.8, h) * 0.65);
  } else {
    tempColor.copy(darkGrassColor).lerp(rockColor, smoothstep(6.8, 10.5, h));
  }

  const variation = 0.9 + 0.2 * fbm(x * 0.9 + 4.0, z * 0.9 - 2.0);
  tempColor.multiplyScalar(variation);
  terrainColors.push(tempColor.r, tempColor.g, tempColor.b);
}

terrainPositions.needsUpdate = true;
terrainGeometry.setAttribute(
  'color',
  new THREE.Float32BufferAttribute(terrainColors, 3),
);
terrainGeometry.computeVertexNormals();

const terrainMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0,
});

const terrain = new THREE.Mesh(terrainGeometry, terrainMaterial);
terrain.castShadow = true;
terrain.receiveShadow = true;
islandGroup.add(terrain);

const rand = mulberry32(0x9e3779b9);

const rockGeometry = new THREE.DodecahedronGeometry(1, 0);
const rockMaterial = new THREE.MeshStandardMaterial({
  color: 0x6f6a5e,
  roughness: 0.95,
  metalness: 0.0,
  flatShading: true,
});

for (let i = 0; i < 12; i++) {
  const angle = rand() * Math.PI * 2;
  const radius = 6 + rand() * 14;
  const x = Math.cos(angle) * radius;
  const z = Math.sin(angle) * radius;
  const y = islandHeight(x, z);
  if (y < 0.2) continue;

  const s = 0.35 + rand() * 0.9;
  const rock = new THREE.Mesh(rockGeometry, rockMaterial);
  rock.position.set(x, y + s * 0.25, z);
  rock.scale.set(s, s * (0.6 + rand() * 0.5), s);
  rock.rotation.set(rand() * Math.PI, rand() * Math.PI, rand() * Math.PI);
  rock.castShadow = true;
  rock.receiveShadow = true;
  islandGroup.add(rock);
}

interface Palm {
  top: THREE.Vector3;
  phase: number;
  angleOffset: number;
}

interface LeafData {
  palmIndex: number;
  angle: number;
  phase: number;
  scale: number;
  tilt: number;
}

const palms: Palm[] = [];
const leavesData: LeafData[] = [];

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2f,
  roughness: 0.9,
  metalness: 0.0,
});

const palmPositions = [
  { x: 5, z: 6 },
  { x: -7, z: 4 },
  { x: 2, z: -9 },
  { x: -9, z: -5 },
  { x: 9, z: -3 },
  { x: -3, z: 11 },
];

for (let p = 0; p < palmPositions.length; p++) {
  const pos = palmPositions[p]!;
  const baseY = islandHeight(pos.x, pos.z) - 0.05;
  const height = 4.2 + rand() * 1.6;
  const leanX = (rand() - 0.5) * 1.2;
  const leanZ = (rand() - 0.5) * 1.2;

  const base = new THREE.Vector3(pos.x, baseY, pos.z);
  const mid = new THREE.Vector3(
    pos.x + leanX * 0.35,
    baseY + height * 0.55,
    pos.z + leanZ * 0.35,
  );
  const top = new THREE.Vector3(
    pos.x + leanX,
    baseY + height,
    pos.z + leanZ,
  );

  const curve = new THREE.CatmullRomCurve3([base, mid, top]);
  const trunkGeometry = new THREE.TubeGeometry(curve, 10, 0.14, 6, false);
  const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  islandGroup.add(trunk);

  const phase = rand() * Math.PI * 2;
  const angleOffset = rand() * Math.PI * 2;
  palms.push({ top, phase, angleOffset });

  for (let i = 0; i < 7; i++) {
    leavesData.push({
      palmIndex: p,
      angle: (i / 7) * Math.PI * 2 + angleOffset,
      phase: phase + i * 0.7,
      scale: 0.85 + rand() * 0.3,
      tilt: -0.12 + (rand() - 0.5) * 0.15,
    });
  }
}

function createLeafGeometry(): THREE.BufferGeometry {
  const segments = 10;
  const length = 2.6;
  const maxWidth = 0.62;
  const positions: number[] = [];
  const colors: number[] = [];
  const indices: number[] = [];

  const baseColor = new THREE.Color(0x1f5d24);
  const tipColor = new THREE.Color(0x6fae3a);

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const x = t * length;
    const width =
      Math.sin(Math.PI * t) * maxWidth * (1.0 - 0.18 * t) + 0.015;
    const y = -0.62 * t * t + 0.06 * Math.sin(t * Math.PI);
    const ridge = 0.045 * (1.0 - t);

    positions.push(x, y, -width * 0.5);
    positions.push(x, y + ridge, 0);
    positions.push(x, y, width * 0.5);

    const c = baseColor.clone().lerp(tipColor, t);
    for (let j = 0; j < 3; j++) {
      colors.push(c.r, c.g, c.b);
    }
  }

  for (let i = 0; i < segments; i++) {
    const a = i * 3;
    const b = a + 1;
    const c = a + 2;
    const d = (i + 1) * 3;
    const e = d + 1;
    const f = d + 2;
    indices.push(a, b, d, b, e, d, b, c, e, c, f, e);
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

const leafGeometry = createLeafGeometry();
const leafMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  side: THREE.DoubleSide,
  roughness: 0.75,
  metalness: 0.0,
});

const leafMesh = new THREE.InstancedMesh(
  leafGeometry,
  leafMaterial,
  leavesData.length,
);
leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leafMesh.castShadow = true;
leafMesh.receiveShadow = true;
leafMesh.frustumCulled = false;
scene.add(leafMesh);
(window as any).__leaves = leafMesh;

(window as any).__island = islandGroup;

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
boat.position.set(12, 0.3, 14);
scene.add(boat);

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b3f22,
  roughness: 0.65,
  metalness: 0.05,
});
const deckMaterial = new THREE.MeshStandardMaterial({
  color: 0xb98a55,
  roughness: 0.8,
  metalness: 0.0,
});
const cabinMaterial = new THREE.MeshStandardMaterial({
  color: 0xe8e2d2,
  roughness: 0.7,
  metalness: 0.0,
});
const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0x5a3a22,
  roughness: 0.6,
  metalness: 0.0,
});
const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xf7f1df,
  roughness: 0.9,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const hullGeometry = new THREE.CapsuleGeometry(0.62, 2.7, 8, 16);
hullGeometry.rotateX(Math.PI / 2);
const hull = new THREE.Mesh(hullGeometry, hullMaterial);
hull.scale.set(1.05, 0.55, 1.0);
boat.add(hull);

const deck = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.1, 2.6), deckMaterial);
deck.position.set(0, 0.26, 0);
boat.add(deck);

const cabin = new THREE.Mesh(
  new THREE.BoxGeometry(0.85, 0.55, 0.95),
  cabinMaterial,
);
cabin.position.set(0, 0.55, -0.55);
boat.add(cabin);

const cabinRoof = new THREE.Mesh(
  new THREE.BoxGeometry(0.95, 0.08, 1.05),
  cabinMaterial,
);
cabinRoof.position.set(0, 0.86, -0.55);
boat.add(cabinRoof);

const mast = new THREE.Mesh(
  new THREE.CylinderGeometry(0.045, 0.06, 3.0, 8),
  mastMaterial,
);
mast.position.set(0, 1.75, 0.1);
boat.add(mast);

const sailGeometry = new THREE.BufferGeometry();
sailGeometry.setAttribute(
  'position',
  new THREE.Float32BufferAttribute(
    [0.08, 0.45, -0.25, 0.08, 2.95, -0.25, 0.08, 0.55, 1.55],
    3,
  ),
);
sailGeometry.computeVertexNormals();
const sail = new THREE.Mesh(sailGeometry, sailMaterial);
boat.add(sail);

const boom = new THREE.Mesh(
  new THREE.CylinderGeometry(0.035, 0.035, 1.9, 6),
  mastMaterial,
);
boom.rotation.x = Math.PI / 2;
boom.position.set(0.08, 0.5, 0.65);
boat.add(boom);

boat.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});

(window as any).__boat = boat;

const leafDummy = new THREE.Object3D();
leafDummy.rotation.order = 'YXZ';

const clock = new THREE.Clock();
let firstFrame = true;

function animate(): void {
  const delta = Math.min(clock.getDelta(), 0.05);
  waveTime += delta;

  oceanUniforms.uTime.value = waveTime;

  for (let i = 0; i < leavesData.length; i++) {
    const leaf = leavesData[i]!;
    const palm = palms[leaf.palmIndex]!;
    const sway =
      Math.sin(waveTime * 1.35 + leaf.phase) * 0.11 +
      Math.sin(waveTime * 2.2 + leaf.phase * 1.7) * 0.035;

    leafDummy.position.copy(palm.top);
    leafDummy.rotation.set(
      0,
      leaf.angle + sway * 0.55,
      leaf.tilt + sway,
    );
    leafDummy.scale.setScalar(leaf.scale);
    leafDummy.updateMatrix();
    leafMesh.setMatrixAt(i, leafDummy.matrix);
  }
  leafMesh.instanceMatrix.needsUpdate = true;

  const bx = 12 + Math.sin(waveTime * 0.035) * 1.2;
  const bz = 14 + Math.cos(waveTime * 0.028) * 0.8;
  const yaw = -0.65 + Math.sin(waveTime * 0.05) * 0.025;

  const forwardX = Math.sin(yaw);
  const forwardZ = Math.cos(yaw);
  const rightX = Math.cos(yaw);
  const rightZ = -Math.sin(yaw);

  const halfLength = 1.7;
  const halfBeam = 0.75;

  const centerHeight = oceanHeightAt(bx, bz, waveTime);
  const frontHeight = oceanHeightAt(
    bx + forwardX * halfLength,
    bz + forwardZ * halfLength,
    waveTime,
  );
  const backHeight = oceanHeightAt(
    bx - forwardX * halfLength,
    bz - forwardZ * halfLength,
    waveTime,
  );
  const rightHeight = oceanHeightAt(
    bx + rightX * halfBeam,
    bz + rightZ * halfBeam,
    waveTime,
  );
  const leftHeight = oceanHeightAt(
    bx - rightX * halfBeam,
    bz - rightZ * halfBeam,
    waveTime,
  );

  const pitch = THREE.MathUtils.clamp(
    -Math.atan2(frontHeight - backHeight, halfLength * 2),
    -0.35,
    0.35,
  );
  const roll = THREE.MathUtils.clamp(
    Math.atan2(rightHeight - leftHeight, halfBeam * 2),
    -0.35,
    0.35,
  );

  boat.position.set(bx, centerHeight + 0.28, bz);
  boat.rotation.set(pitch, yaw, roll, 'YXZ');

  renderer.render(scene, camera);

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
}

function onResize(): void {
  const width = window.innerWidth;
  const height = window.innerHeight;
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));
  renderer.setSize(width, height);
}

window.addEventListener('resize', onResize);
renderer.setAnimationLoop(animate);
```