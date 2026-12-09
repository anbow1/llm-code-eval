```ts
import * as THREE from 'three';

interface Wave {
  dirX: number;
  dirZ: number;
  wavelength: number;
  amplitude: number;
  omega: number;
}

const WAVES: Wave[] = [
  { dirX: 0.8660254038, dirZ: 0.5, wavelength: 11.0, amplitude: 0.46, omega: 1.05 },
  { dirX: -0.4472135955, dirZ: 0.894427191, wavelength: 7.0, amplitude: 0.26, omega: 1.45 },
  { dirX: 0.2672612419, dirZ: -0.9638448074, wavelength: 4.3, amplitude: 0.14, omega: 2.1 },
];

function glslFloat(value: number): string {
  return value.toFixed(8);
}

const waveHeightGLSL = `
float waveHeight(vec2 p) {
  float h = 0.0;
  ${WAVES.map((wave) => {
    const k = (Math.PI * 2) / wave.wavelength;
    return `{ float k = ${glslFloat(k)}; float phase = k * dot(vec2(${glslFloat(wave.dirX)}, ${glslFloat(wave.dirZ)}), p) - ${glslFloat(wave.omega)} * uTime; h += ${glslFloat(wave.amplitude)} * sin(phase); }`;
  }).join('\n  ')}
  return h;
}
`;

const waveNormalGLSL = `
vec3 waveNormal(vec2 p) {
  vec2 grad = vec2(0.0);
  ${WAVES.map((wave) => {
    const k = (Math.PI * 2) / wave.wavelength;
    return `{ float k = ${glslFloat(k)}; float phase = k * dot(vec2(${glslFloat(wave.dirX)}, ${glslFloat(wave.dirZ)}), p) - ${glslFloat(wave.omega)} * uTime; grad += vec2(${glslFloat(wave.dirX)}, ${glslFloat(wave.dirZ)}) * (${glslFloat(wave.amplitude)} * k * cos(phase)); }`;
  }).join('\n  ')}
  return normalize(vec3(-grad.x, 1.0, -grad.y));
}
`;

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const wave of WAVES) {
    const k = (Math.PI * 2) / wave.wavelength;
    const phase = k * (wave.dirX * x + wave.dirZ * z) - wave.omega * t;
    h += wave.amplitude * Math.sin(phase);
  }
  return h;
}

function hash2(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

function smooth(t: number): number {
  return t * t * (3 - 2 * t);
}

function valueNoise(x: number, z: number): number {
  const xi = Math.floor(x);
  const zi = Math.floor(z);
  const xf = x - xi;
  const zf = z - zi;
  const u = smooth(xf);
  const v = smooth(zf);
  const a = hash2(xi, zi);
  const b = hash2(xi + 1, zi);
  const c = hash2(xi, zi + 1);
  const d = hash2(xi + 1, zi + 1);
  return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}

function islandRadius(angle: number): number {
  return (
    16.8 +
    1.2 * Math.sin(angle * 3.0 + 0.7) +
    0.8 * Math.sin(angle * 5.0 - 1.2) +
    0.5 * Math.cos(angle * 7.0 + 0.3)
  );
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const angle = Math.atan2(z, x);
  const radius = islandRadius(angle);

  if (r > radius) {
    return -1.2 - (r - radius) * 0.35;
  }

  const t = Math.max(0, 1 - r / radius);
  let h = 12.5 * Math.pow(t, 1.45);
  h += 1.8 * Math.exp(-(r * r) / 22.0);
  h += (valueNoise(x * 0.16 + 10, z * 0.16 - 4) - 0.5) * 2.0 * t;
  h += (valueNoise(x * 0.45 - 3, z * 0.45 + 7) - 0.5) * 0.6 * t;
  return h;
}

let waveTime = 0;

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xbfd9e6);
scene.fog = new THREE.Fog(0xbfd9e6, 90, 360);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  1000,
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const sunDir = new THREE.Vector3(-0.62, 0.16, -0.62).normalize();

const skyUniforms = {
  uSunDir: { value: sunDir.clone() },
  uHorizon: { value: new THREE.Color(0xbfd9e6) },
  uZenith: { value: new THREE.Color(0x2f6fb0) },
  uSunColor: { value: new THREE.Color(0xffe6b0) },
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
  vec3 color = mix(uHorizon, uZenith, pow(h, 0.55));

  float sunDot = max(dot(dir, uSunDir), 0.0);
  float disc = smoothstep(0.9994, 0.9998, sunDot);
  float glow = pow(sunDot, 220.0) * 0.9 + pow(sunDot, 18.0) * 0.12;
  color += uSunColor * (disc * 7.0 + glow);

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

const sky = new THREE.Mesh(new THREE.SphereGeometry(500, 32, 16), skyMaterial);
sky.frustumCulled = false;
sky.renderOrder = -1;
scene.add(sky);

const oceanUniforms = {
  uTime: { value: 0 },
  uSunDir: { value: sunDir.clone() },
  uDeepColor: { value: new THREE.Color(0x031a2a) },
  uShallowColor: { value: new THREE.Color(0x0b6f73) },
  uSkyHorizon: { value: new THREE.Color(0xbfd9e6) },
  uSkyZenith: { value: new THREE.Color(0x2f6fb0) },
  uFogColor: { value: new THREE.Color(0xbfd9e6) },
  uFogNear: { value: 90 },
  uFogFar: { value: 360 },
};

const oceanVertexShader = `
uniform float uTime;

varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vWaveHeight;

${waveHeightGLSL}

${waveNormalGLSL}

void main() {
  vec3 p = position;
  float h = waveHeight(p.xz);
  p.y += h;

  vec3 n = waveNormal(p.xz);
  vec4 worldPosition = modelMatrix * vec4(p, 1.0);

  vWorldPosition = worldPosition.xyz;
  vNormal = n;
  vWaveHeight = h;

  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;

const oceanFragmentShader = `
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyHorizon;
uniform vec3 uSkyZenith;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;

varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vWaveHeight;

vec3 skyColor(vec3 dir) {
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 color = mix(uSkyHorizon, uSkyZenith, pow(h, 0.55));
  float sunDot = max(dot(normalize(dir), uSunDir), 0.0);
  color += vec3(1.0, 0.86, 0.62) * pow(sunDot, 180.0) * 1.5;
  return color;
}

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPosition);

  float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
  vec3 R = reflect(-V, N);
  vec3 sky = skyColor(R);

  float depthMix = smoothstep(-0.6, 0.9, vWaveHeight);
  vec3 base = mix(uDeepColor, uShallowColor, depthMix * 0.65);
  vec3 color = mix(base, sky, clamp(fresnel, 0.0, 0.92));

  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N, H), 0.0), 220.0);
  color += vec3(1.0, 0.9, 0.7) * spec * 4.0;

  float foam = smoothstep(0.55, 0.85, vWaveHeight) *
    (0.55 + 0.45 * sin(vWorldPosition.x * 2.7 + vWorldPosition.z * 3.1 + uTime * 1.8));
  foam += smoothstep(0.78, 0.95, vWaveHeight) * 0.35;
  color = mix(color, vec3(0.9, 0.95, 0.95), clamp(foam, 0.0, 0.8));

  float dist = distance(cameraPosition, vWorldPosition);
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
});

const oceanGeometry = new THREE.PlaneGeometry(500, 500, 256, 256);
oceanGeometry.rotateX(-Math.PI / 2);

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
ocean.frustumCulled = false;
scene.add(ocean);

const islandGeometry = new THREE.PlaneGeometry(54, 54, 128, 128);
islandGeometry.rotateX(-Math.PI / 2);

const islandPosition = islandGeometry.getAttribute('position') as THREE.BufferAttribute;
const islandColors = new Float32Array(islandPosition.count * 3);

const wetSandColor = new THREE.Color(0x8f7a4e);
const sandColor = new THREE.Color(0xd8c08a);
const grassColor = new THREE.Color(0x3f7a2e);
const rockColor = new THREE.Color(0x6b6a63);
const tempColor = new THREE.Color();

for (let i = 0; i < islandPosition.count; i++) {
  const x = islandPosition.getX(i);
  const z = islandPosition.getZ(i);
  const h = islandHeight(x, z);
  islandPosition.setY(i, h);

  if (h < 0.25) {
    tempColor.copy(wetSandColor).lerp(sandColor, THREE.MathUtils.smoothstep(h, -0.8, 0.4));
  } else if (h < 1.8) {
    tempColor.copy(sandColor).lerp(grassColor, THREE.MathUtils.smoothstep(h, 0.8, 1.8));
  } else if (h < 8.5) {
    tempColor.copy(grassColor).lerp(rockColor, THREE.MathUtils.smoothstep(h, 6.0, 10.0));
  } else {
    tempColor.copy(rockColor);
  }

  const variation = 0.85 + 0.3 * valueNoise(x * 0.7 + 20, z * 0.7 - 11);
  tempColor.multiplyScalar(variation);

  islandColors[i * 3] = tempColor.r;
  islandColors[i * 3 + 1] = tempColor.g;
  islandColors[i * 3 + 2] = tempColor.b;
}

islandPosition.needsUpdate = true;
islandGeometry.setAttribute('color', new THREE.BufferAttribute(islandColors, 3));
islandGeometry.computeVertexNormals();

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0,
});

const island = new THREE.Mesh(islandGeometry, islandMaterial);
island.receiveShadow = true;
scene.add(island);

const palmSpecs = [
  { x: 8.5, z: 3.0 },
  { x: 2.0, z: 10.5 },
  { x: -8.0, z: 6.0 },
  { x: -10.5, z: -5.0 },
  { x: 0.5, z: -9.5 },
  { x: 10.0, z: -6.5 },
];

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2b,
  roughness: 0.9,
  metalness: 0.0,
});

const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0x2f8f3a,
  roughness: 0.8,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const leafGeometry = new THREE.PlaneGeometry(0.55, 2.6, 1, 8);
leafGeometry.translate(0, 1.3, 0);

const leafPosition = leafGeometry.getAttribute('position') as THREE.BufferAttribute;
for (let i = 0; i < leafPosition.count; i++) {
  const y = leafPosition.getY(i);
  const t = THREE.MathUtils.clamp(y / 2.6, 0, 1);
  const taper = 1.0 - 0.82 * t;
  leafPosition.setX(i, leafPosition.getX(i) * taper);
  leafPosition.setZ(i, Math.sin(t * Math.PI) * 0.38 + t * t * 0.12);
}
leafPosition.needsUpdate = true;
leafGeometry.computeVertexNormals();

const leavesPerPalm = 8;
const leafCount = palmSpecs.length * leavesPerPalm;
const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafCount);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
scene.add(leaves);

interface LeafData {
  position: THREE.Vector3;
  baseQuaternion: THREE.Quaternion;
  scale: THREE.Vector3;
  phase: number;
}

const leafData: LeafData[] = [];

for (let i = 0; i < palmSpecs.length; i++) {
  const spec = palmSpecs[i];
  const baseY = islandHeight(spec.x, spec.z);
  const height = 4.2 + (i % 3) * 0.55;
  const leanX = Math.cos(i * 1.7 + 0.4) * 0.9;
  const leanZ = Math.sin(i * 1.7 + 0.4) * 0.9;

  const p0 = new THREE.Vector3(spec.x, baseY - 0.15, spec.z);
  const p1 = new THREE.Vector3(
    spec.x + leanX * 0.18,
    baseY + height * 0.35,
    spec.z + leanZ * 0.18,
  );
  const p2 = new THREE.Vector3(
    spec.x + leanX * 0.62,
    baseY + height * 0.7,
    spec.z + leanZ * 0.62,
  );
  const p3 = new THREE.Vector3(spec.x + leanX, baseY + height, spec.z + leanZ);

  const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);
  const trunkGeometry = new THREE.TubeGeometry(curve, 14, 0.16, 6, false);
  const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);

  const crown = curve.getPoint(1);

  for (let j = 0; j < leavesPerPalm; j++) {
    const yaw = (j / leavesPerPalm) * Math.PI * 2 + i * 0.9;
    const tilt = 0.85 + 0.32 * Math.sin(j * 1.7 + i * 0.8);
    const baseQuaternion = new THREE.Quaternion().setFromEuler(
      new THREE.Euler(tilt, yaw, 0, 'YXZ'),
    );
    const scale = new THREE.Vector3(
      0.9 + 0.12 * Math.sin(j * 2.1 + i),
      0.9 + 0.18 * Math.cos(j * 1.3 + i * 0.7),
      1.0,
    );

    const position = crown.clone();
    position.y += 0.05;

    leafData.push({
      position,
      baseQuaternion,
      scale,
      phase: i * 1.7 + j * 0.9,
    });
  }
}

const leafMatrix = new THREE.Matrix4();
const leafSwayEuler = new THREE.Euler();
const leafSwayQuaternion = new THREE.Quaternion();
const leafQuaternion = new THREE.Quaternion();

function updateLeaves(t: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const data = leafData[i];
    leafSwayEuler.set(
      Math.sin(t * 1.35 + data.phase) * 0.075,
      0,
      Math.cos(t * 1.05 + data.phase * 1.3) * 0.055,
    );
    leafSwayQuaternion.setFromEuler(leafSwayEuler);
    leafQuaternion.copy(data.baseQuaternion).multiply(leafSwayQuaternion);
    leafMatrix.compose(data.position, leafQuaternion, data.scale);
    leaves.setMatrixAt(i, leafMatrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

const boat = new THREE.Group();
boat.position.set(12, 0, 14);
boat.rotation.order = 'YXZ';
boat.rotation.y = 0.55;
boat.position.y = heightAt(12, 14, 0) + 0.18;

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0xf4f1e8,
  roughness: 0.4,
  metalness: 0.05,
});

const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), hullMaterial);
hull.scale.set(0.72, 0.42, 2.05);
hull.position.y = 0.05;
boat.add(hull);

const deckMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a5a2b,
  roughness: 0.7,
  metalness: 0.0,
});

const deck = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.12, 3.25), deckMaterial);
deck.position.y = 0.38;
boat.add(deck);

const cabinMaterial = new THREE.MeshStandardMaterial({
  color: 0xf7f4ea,
  roughness: 0.5,
  metalness: 0.0,
});

const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.55, 1.1), cabinMaterial);
cabin.position.set(0, 0.72, -0.35);
boat.add(cabin);

const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2b,
  roughness: 0.8,
  metalness: 0.0,
});

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 3.2, 8), mastMaterial);
mast.position.set(0, 2.0, 0.25);
boat.add(mast);

const sailShape = new THREE.Shape();
sailShape.moveTo(0, 0);
sailShape.lineTo(0, 2.6);
sailShape.lineTo(1.5, 0.15);
sailShape.closePath();

const sailGeometry = new THREE.ShapeGeometry(sailShape);
const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xf7f2df,
  roughness: 0.85,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const sail = new THREE.Mesh(sailGeometry, sailMaterial);
sail.position.set(0.05, 0.55, 0.25);
boat.add(sail);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.55, 6), mastMaterial);
boom.rotation.z = Math.PI / 2;
boom.position.set(0.75, 0.55, 0.25);
boat.add(boom);

boat.traverse((object) => {
  const mesh = object as THREE.Mesh;
  if (mesh.isMesh) {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
  }
});

scene.add(boat);

function updateBoat(t: number): void {
  const x = boat.position.x;
  const z = boat.position.z;
  const yaw = boat.rotation.y;

  const forwardX = Math.sin(yaw);
  const forwardZ = Math.cos(yaw);
  const rightX = Math.cos(yaw);
  const rightZ = -Math.sin(yaw);

  const halfLength = 1.7;
  const halfBeam = 0.65;

  const hF = heightAt(x + forwardX * halfLength, z + forwardZ * halfLength, t);
  const hB = heightAt(x - forwardX * halfLength, z - forwardZ * halfLength, t);
  const hR = heightAt(x + rightX * halfBeam, z + rightZ * halfBeam, t);
  const hL = heightAt(x - rightX * halfBeam, z - rightZ * halfBeam, t);

  const slopeForward = (hF - hB) / (halfLength * 2);
  const slopeRight = (hR - hL) / (halfBeam * 2);

  boat.position.y = heightAt(x, z, t) + 0.18;
  boat.rotation.x = THREE.MathUtils.clamp(-Math.atan(slopeForward), -0.32, 0.32);
  boat.rotation.z = THREE.MathUtils.clamp(Math.atan(slopeRight), -0.32, 0.32);
}

const sun = new THREE.DirectionalLight(0xffe6b0, 3.2);
sun.position.copy(sunDir).multiplyScalar(90);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50;
sun.shadow.camera.right = 50;
sun.shadow.camera.top = 50;
sun.shadow.camera.bottom = -50;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 220;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);

const hemisphere = new THREE.HemisphereLight(0xbdd7ff, 0x4a5a3a, 1.0);
scene.add(hemisphere);

const ambient = new THREE.AmbientLight(0xffffff, 0.12);
scene.add(ambient);

updateBoat(0);
updateLeaves(0);

const clock = new THREE.Clock();
let ready = false;

function animate(): void {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;

  oceanUniforms.uTime.value = waveTime;
  updateBoat(waveTime);
  updateLeaves(waveTime);

  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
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
  time: () => waveTime,
};
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__sun = sun;
(window as any).__ready = false;

renderer.setAnimationLoop(animate);
```