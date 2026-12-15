```ts
import * as THREE from 'three';

interface WaveDef {
  dirX: number;
  dirZ: number;
  wavelength: number;
  speed: number;
  amplitude: number;
  phase: number;
}

const RAW_WAVES: WaveDef[] = [
  { dirX: 1.0, dirZ: 0.18, wavelength: 24.0, speed: 1.05, amplitude: 0.42, phase: 0.0 },
  { dirX: 0.65, dirZ: 0.76, wavelength: 13.0, speed: 1.35, amplitude: 0.30, phase: 1.7 },
  { dirX: -0.45, dirZ: 0.89, wavelength: 7.5, speed: 1.75, amplitude: 0.18, phase: 3.1 },
  { dirX: 0.2, dirZ: -0.98, wavelength: 4.2, speed: 2.2, amplitude: 0.07, phase: 0.4 }
];

const WAVES: WaveDef[] = RAW_WAVES.map((w) => {
  const len = Math.hypot(w.dirX, w.dirZ);
  return {
    ...w,
    dirX: w.dirX / len,
    dirZ: w.dirZ / len
  };
});

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    const k = (Math.PI * 2.0) / w.wavelength;
    h += w.amplitude * Math.sin((w.dirX * x + w.dirZ * z) * k + w.phase - w.speed * t);
  }
  return h;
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

function islandRadiusAt(theta: number): number {
  return (
    22.0 +
    Math.sin(theta * 3.0 + 0.8) * 1.4 +
    Math.sin(theta * 7.0 - 0.4) * 0.7 +
    Math.cos(theta * 11.0 + 1.7) * 0.4
  );
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const theta = Math.atan2(z, x);
  const radius = islandRadiusAt(theta);

  if (r >= radius) {
    return -2.2 - (r - radius) * 0.22;
  }

  const t = 1.0 - r / radius;
  let h = 11.0 * Math.pow(t, 1.65);
  h += 1.8 * Math.exp(-(x * x + z * z) / 70.0);

  const detail =
    (Math.sin(x * 0.55 + 1.2) * Math.cos(z * 0.48 - 0.7) * 0.55 +
      Math.sin(x * 1.25 + z * 0.85 + 2.1) * 0.18) *
    Math.min(1.0, t * 4.0);

  return h + detail;
}

function createLeafGeometry(): THREE.BufferGeometry {
  const segments = 8;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const w = Math.sin(Math.PI * t) * 0.16 + 0.008;
    const y = -0.18 * t * t;
    positions.push(-w, y, t, w, y, t);
  }

  for (let i = 0; i < segments; i++) {
    const a = i * 2;
    const b = a + 1;
    const c = a + 2;
    const d = a + 3;
    indices.push(a, b, c, b, d, c);
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance'
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0xbfd9e8, 1);
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xbfd9e8);
scene.fog = new THREE.FogExp2(0xbfd9e8, 0.0055);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.1,
  1200
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const sunDir = new THREE.Vector3(-0.55, 0.62, -0.35).normalize();

const sun = new THREE.DirectionalLight(0xfff1cf, 3.0);
sun.position.copy(sunDir).multiplyScalar(120);
sun.target.position.set(0, 0, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45;
sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45;
sun.shadow.camera.bottom = -45;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 260;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x4a5a3a, 1.1);
scene.add(hemi);

const skyUniforms = {
  uSunDir: { value: sunDir.clone() },
  uHorizon: { value: new THREE.Color(0xbfd9e8) },
  uZenith: { value: new THREE.Color(0x2f6fb0) },
  uSunColor: { value: new THREE.Color(0xfff1cf) }
};

const skyVertexShader = `
varying vec3 vWorldPosition;
void main() {
  vec4 worldPosition = modelMatrix * vec4(position, 1.0);
  vWorldPosition = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;

const skyFragmentShader = `
uniform vec3 uSunDir;
uniform vec3 uHorizon;
uniform vec3 uZenith;
uniform vec3 uSunColor;
varying vec3 vWorldPosition;

void main() {
  vec3 dir = normalize(vWorldPosition - cameraPosition);
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 sky = mix(uHorizon, uZenith, pow(h, 0.55));

  float sunDot = max(dot(dir, uSunDir), 0.0);
  float disk = smoothstep(0.9996, 0.99995, sunDot);
  float glow = pow(sunDot, 220.0) * 0.8 + pow(sunDot, 18.0) * 0.12;

  vec3 color = sky + uSunColor * (disk * 4.0 + glow);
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
  depthWrite: false
});

const sky = new THREE.Mesh(new THREE.SphereGeometry(700, 32, 16), skyMaterial);
sky.renderOrder = -1;
sky.frustumCulled = false;
scene.add(sky);

const waveHeightGLSL = `
float waveHeight(vec2 p) {
  float h = 0.0;
${WAVES.map((w) => {
  const k = (Math.PI * 2.0 / w.wavelength).toFixed(8);
  return `  h += ${w.amplitude.toFixed(6)} * sin(dot(vec2(${w.dirX.toFixed(8)}, ${w.dirZ.toFixed(8)}), p) * ${k} + ${w.phase.toFixed(6)} - ${w.speed.toFixed(6)} * uTime);`;
}).join('\n')}
  return h;
}
`;

const waveGradientGLSL = `
vec2 waveGradient(vec2 p) {
  vec2 g = vec2(0.0);
${WAVES.map((w) => {
  const k = (Math.PI * 2.0 / w.wavelength).toFixed(8);
  return `  g += vec2(${w.dirX.toFixed(8)}, ${w.dirZ.toFixed(8)}) * (${w.amplitude.toFixed(6)} * ${k} * cos(dot(vec2(${w.dirX.toFixed(8)}, ${w.dirZ.toFixed(8)}), p) * ${k} + ${w.phase.toFixed(6)} - ${w.speed.toFixed(6)} * uTime));`;
}).join('\n')}
  return g;
}
`;

const oceanUniforms = {
  uTime: { value: 0 },
  uDeepColor: { value: new THREE.Color(0x073b52) },
  uShallowColor: { value: new THREE.Color(0x1f8f86) },
  uSkyHorizon: { value: new THREE.Color(0xbfd9e8) },
  uSkyZenith: { value: new THREE.Color(0x2f6fb0) },
  uSunColor: { value: new THREE.Color(0xfff1cf) },
  uSunDir: { value: sunDir.clone() },
  uFogColor: { value: new THREE.Color(0xbfd9e8) },
  uFogDensity: { value: 0.0055 }
};

const oceanVertexShader = `
uniform float uTime;
${waveHeightGLSL}
${waveGradientGLSL}

varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;

void main() {
  vec3 displaced = position;
  float h = waveHeight(position.xz);
  vec2 grad = waveGradient(position.xz);
  displaced.y += h;

  vWaveHeight = h;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));

  vec4 worldPosition = modelMatrix * vec4(displaced, 1.0);
  vWorldPos = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;

const oceanFragmentShader = `
uniform float uTime;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyHorizon;
uniform vec3 uSkyZenith;
uniform vec3 uSunColor;
uniform vec3 uSunDir;
uniform vec3 uFogColor;
uniform float uFogDensity;

varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;

void main() {
  vec3 N = normalize(vNormal);

  float micro = sin(vWorldPos.x * 2.7 + uTime * 1.9) * cos(vWorldPos.z * 2.3 - uTime * 1.4);
  N = normalize(N + vec3(micro * 0.025, 0.0, micro * 0.018));

  vec3 V = normalize(cameraPosition - vWorldPos);
  float ndv = clamp(dot(N, V), 0.0, 1.0);
  float fresnel = mix(0.02, 1.0, pow(1.0 - ndv, 5.0));

  vec3 R = reflect(-V, N);
  float skyY = clamp(R.y, 0.0, 1.0);
  vec3 skyRef = mix(uSkyHorizon, uSkyZenith, pow(skyY, 0.55));

  float sunDot = max(dot(R, uSunDir), 0.0);
  float spec = pow(sunDot, 320.0) * 2.4;
  float broad = pow(sunDot, 32.0) * 0.22;

  float dist = length(vWorldPos.xz);
  float shallow = 1.0 - smoothstep(16.0, 42.0, dist);
  vec3 water = mix(uDeepColor, uShallowColor, shallow * 0.7);
  water += vec3(0.015, 0.06, 0.05) * smoothstep(-0.3, 0.9, vWaveHeight);

  float crest = smoothstep(0.55, 0.95, vWaveHeight);
  float shoreFoam = (1.0 - smoothstep(18.0, 30.0, dist)) * smoothstep(0.0, 0.55, vWaveHeight) * 0.55;
  float foam = clamp(crest * 0.55 + shoreFoam, 0.0, 1.0);

  vec3 color = mix(water, skyRef, fresnel * 0.78);
  color += uSunColor * (spec + broad);
  color = mix(color, vec3(0.88, 0.94, 0.94), foam * 0.62);

  float fogDist = length(cameraPosition - vWorldPos);
  float fogFactor = 1.0 - exp(-uFogDensity * uFogDensity * fogDist * fogDist);
  color = mix(color, uFogColor, clamp(fogFactor, 0.0, 1.0));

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
  fragmentShader: oceanFragmentShader
});

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
scene.add(ocean);

const islandGeometry = new THREE.PlaneGeometry(56, 56, 160, 160);
islandGeometry.rotateX(-Math.PI / 2);

const islandPosition = islandGeometry.getAttribute('position') as THREE.BufferAttribute;
const colors: number[] = [];

const sand = new THREE.Color(0xd9c08a);
const wetSand = new THREE.Color(0x9b7a4f);
const grass = new THREE.Color(0x3f7a2e);
const grassDark = new THREE.Color(0x244b1d);
const rock = new THREE.Color(0x6b665c);
const color = new THREE.Color();

for (let i = 0; i < islandPosition.count; i++) {
  const x = islandPosition.getX(i);
  const z = islandPosition.getZ(i);
  const h = islandHeight(x, z);
  islandPosition.setY(i, h);

  const eps = 0.6;
  const hx = islandHeight(x + eps, z) - islandHeight(x - eps, z);
  const hz = islandHeight(x, z + eps) - islandHeight(x, z - eps);
  const slope = Math.hypot(hx, hz) / (2.0 * eps);

  if (h < 1.5) {
    const wet = 1.0 - THREE.MathUtils.smoothstep(h, -0.4, 1.5);
    color.copy(sand).lerp(wetSand, wet * 0.65);
  } else if (h < 7.5 && slope < 1.25) {
    const gm = THREE.MathUtils.smoothstep(h, 1.5, 7.0);
    color.copy(grassDark).lerp(grass, gm);
  } else {
    color.copy(rock);
  }

  const variation = 0.82 + 0.18 * (0.5 + 0.5 * Math.sin(x * 3.7 + z * 5.1));
  color.multiplyScalar(variation);
  colors.push(color.r, color.g, color.b);
}

islandPosition.needsUpdate = true;
islandGeometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
islandGeometry.computeVertexNormals();
islandGeometry.computeBoundingSphere();

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0
});

const islandMesh = new THREE.Mesh(islandGeometry, islandMaterial);
islandMesh.castShadow = true;
islandMesh.receiveShadow = true;
scene.add(islandMesh);

const palmGroup = new THREE.Group();
scene.add(palmGroup);

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2f,
  roughness: 0.9,
  metalness: 0.0
});

const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0x2f7d32,
  roughness: 0.8,
  metalness: 0.0,
  side: THREE.DoubleSide
});

interface LeafBase {
  position: THREE.Vector3;
  quaternion: THREE.Quaternion;
  scale: THREE.Vector3;
  phase: number;
}

const leafBases: LeafBase[] = [];
const LEAVES_PER_PALM = 7;
const palmPositions: [number, number][] = [
  [-8, -6],
  [7, -9],
  [12, 4],
  [-13, 8],
  [2, 14],
  [-4, -15]
];

const rand = mulberry32(0x9e3779b9);
let palmIndex = 0;

for (const [x, z] of palmPositions) {
  const baseY = islandHeight(x, z) + 0.05;
  const height = 4.6 + rand() * 1.8;
  const leanX = (rand() - 0.5) * 1.8;
  const leanZ = (rand() - 0.5) * 1.8;

  const base = new THREE.Vector3(x, baseY, z);
  const p1 = base.clone().add(new THREE.Vector3(leanX * 0.15, height * 0.32, leanZ * 0.15));
  const p2 = base.clone().add(new THREE.Vector3(leanX * 0.55, height * 0.68, leanZ * 0.55));
  const p3 = base.clone().add(new THREE.Vector3(leanX * 0.85, height * 0.88, leanZ * 0.85));
  const top = base.clone().add(new THREE.Vector3(leanX, height, leanZ));

  const curve = new THREE.CatmullRomCurve3([base, p1, p2, p3, top]);
  const trunkGeometry = new THREE.TubeGeometry(curve, 18, 0.13 + rand() * 0.05, 6, false);
  const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  palmGroup.add(trunk);

  for (let j = 0; j < LEAVES_PER_PALM; j++) {
    const angle = (j / LEAVES_PER_PALM) * Math.PI * 2.0 + palmIndex * 0.8 + rand() * 0.25;
    const tilt = 0.12 + rand() * 0.38;
    const length = 2.4 + rand() * 1.4;
    const widthScale = 0.9 + rand() * 0.45;

    const pos = top.clone().add(
      new THREE.Vector3(
        (rand() - 0.5) * 0.18,
        (rand() - 0.5) * 0.12,
        (rand() - 0.5) * 0.18
      )
    );

    const quat = new THREE.Quaternion().setFromEuler(
      new THREE.Euler(tilt, angle, 0, 'YXZ')
    );

    leafBases.push({
      position: pos,
      quaternion: quat,
      scale: new THREE.Vector3(widthScale, 1.0, length),
      phase: rand() * Math.PI * 2.0
    });
  }

  palmIndex++;
}

const leafGeometry = createLeafGeometry();
const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafBases.length);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
scene.add(leaves);

const dummy = new THREE.Object3D();
const windEuler = new THREE.Euler();
const windQuat = new THREE.Quaternion();

function updateLeaves(t: number): void {
  for (let i = 0; i < leafBases.length; i++) {
    const base = leafBases[i];
    const sway = Math.sin(t * 1.35 + base.phase) * 0.08;
    const sway2 = Math.cos(t * 1.05 + base.phase * 1.7) * 0.05;

    dummy.position.copy(base.position);
    dummy.position.x += sway * 0.12;
    dummy.position.z += sway2 * 0.1;

    windEuler.set(sway2, sway, 0, 'YXZ');
    windQuat.setFromEuler(windEuler);

    dummy.quaternion.copy(base.quaternion).multiply(windQuat);
    dummy.scale.copy(base.scale);
    dummy.updateMatrix();

    leaves.setMatrixAt(i, dummy.matrix);
  }

  leaves.instanceMatrix.needsUpdate = true;
}

const boat = new THREE.Group();

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0xf5f2e8,
  roughness: 0.55,
  metalness: 0.05
});

const deckMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a5a2b,
  roughness: 0.8,
  metalness: 0.0
});

const cabinMaterial = new THREE.MeshStandardMaterial({
  color: 0xf7f4ea,
  roughness: 0.6,
  metalness: 0.0
});

const roofMaterial = new THREE.MeshStandardMaterial({
  color: 0x3a6f8f,
  roughness: 0.55,
  metalness: 0.05
});

const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2f,
  roughness: 0.85,
  metalness: 0.0
});

const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xfff7e0,
  roughness: 0.75,
  metalness: 0.0,
  side: THREE.DoubleSide
});

const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), hullMaterial);
hull.scale.set(2.1, 0.75, 1.05);
hull.position.set(0, 0.05, 0);

const deck = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.12, 1.35), deckMaterial);
deck.position.set(0, 0.55, 0);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.65, 0.9), cabinMaterial);
cabin.position.set(-0.55, 0.9, 0);

const roof = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.08, 1.0), roofMaterial);
roof.position.set(-0.55, 1.25, 0);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.075, 3.2, 8), mastMaterial);
mast.position.set(0.55, 2.0, 0);

const sail = new THREE.Mesh(new THREE.CircleGeometry(1.35, 3), sailMaterial);
sail.scale.set(1.0, 1.35, 1.0);
sail.position.set(0.55, 2.25, 0.03);

boat.add(hull, deck, cabin, roof, mast, sail);
boat.position.set(12, 0, 14);
boat.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});
scene.add(boat);

const boatX = 12;
const boatZ = 14;

function updateBoat(t: number): void {
  const h = heightAt(boatX, boatZ, t);
  const hFront = heightAt(boatX + 2.2, boatZ, t);
  const hBack = heightAt(boatX - 2.2, boatZ, t);
  const hSidePos = heightAt(boatX, boatZ + 1.1, t);
  const hSideNeg = heightAt(boatX, boatZ - 1.1, t);

  const pitch = Math.atan2(hFront - hBack, 4.4);
  const roll = -Math.atan2(hSidePos - hSideNeg, 2.2);

  boat.position.set(boatX, h + 0.18, boatZ);
  boat.rotation.set(roll, 0, pitch);
}

let waveTime = 0;
let hasRendered = false;

const animate = (time: number): void => {
  const elapsed = time * 0.001;
  waveTime = elapsed;

  oceanUniforms.uTime.value = waveTime;
  updateBoat(waveTime);
  updateLeaves(waveTime);

  renderer.render(scene, camera);

  if (!hasRendered) {
    hasRendered = true;
    (window as any).__ready = true;
  }
};

const onResize = (): void => {
  const width = window.innerWidth;
  const height = window.innerHeight;
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(width, height);
};

window.addEventListener('resize', onResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt,
  time: () => waveTime
};
(window as any).__boat = boat;
(window as any).__leaves = leaves;
(window as any).__island = islandMesh;
(window as any).__sun = sun;

renderer.setAnimationLoop(animate);
```