```ts
import * as THREE from 'three';

type Wave = {
  dirX: number;
  dirZ: number;
  amplitude: number;
  wavelength: number;
  speed: number;
  phase: number;
};

interface LeafInstanceData {
  position: THREE.Vector3;
  yaw: number;
  droop: number;
  scale: number;
  phase: number;
}

const waves: Wave[] = [
  { dirX: 0.8, dirZ: 0.6, amplitude: 0.35, wavelength: 20.0, speed: 1.05, phase: 0.25 },
  { dirX: -0.6, dirZ: 0.8, amplitude: 0.27, wavelength: 13.0, speed: 1.65, phase: 1.7 },
  { dirX: 0.96, dirZ: -0.28, amplitude: 0.18, wavelength: 9.0, speed: 2.25, phase: 0.9 },
  { dirX: -0.5, dirZ: -0.866, amplitude: 0.12, wavelength: 6.5, speed: 3.0, phase: 2.6 }
];

function heightAt(x: number, z: number, t: number): number {
  let height = 0.0;
  for (const w of waves) {
    const k = (Math.PI * 2.0) / w.wavelength;
    const phase = (w.dirX * x + w.dirZ * z) * k - w.speed * t + w.phase;
    height += w.amplitude * Math.sin(phase);
  }
  return height;
}

function islandHeightAt(x: number, z: number): number {
  const radius = Math.hypot(x, z);
  const theta = Math.atan2(z, x);
  const edge =
    16.5 +
    2.5 * Math.sin(theta * 3.0 + 0.7) +
    1.0 * Math.cos(theta * 5.0 - 0.4);

  if (radius >= edge) {
    return -Math.min(7.0, 0.25 + (radius - edge) * 0.35);
  }

  const t = 1.0 - radius / edge;
  const base = 10.5 * Math.pow(t, 1.55);
  const ridge =
    1.9 *
    Math.max(0, Math.sin(x * 0.22 + z * 0.17 + 0.9)) *
    Math.pow(t, 3.0);
  const ripple =
    0.55 *
    Math.sin(x * 0.55 + 0.5) *
    Math.cos(z * 0.45 - 0.2) *
    Math.pow(t, 2.2);

  return Math.max(-0.2, base + ridge + ripple);
}

function buildWaveGLSL(): string {
  let glsl = '';
  for (const w of waves) {
    glsl += `
      {
        vec2 d = vec2(${w.dirX.toFixed(6)}, ${w.dirZ.toFixed(6)});
        float k = 6.28318530718 / ${w.wavelength.toFixed(6)};
        float ph = dot(p, d) * k - ${w.speed.toFixed(6)} * t + ${w.phase.toFixed(6)};
        float c = cos(ph);
        h += ${w.amplitude.toFixed(6)} * sin(ph);
        grad += ${w.amplitude.toFixed(6)} * k * d * c;
      }`;
  }
  return glsl;
}

function createLeafGeometry(): THREE.BufferGeometry {
  const segments = 8;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const z = t * 2.0;
    const width = 0.06 + 0.45 * Math.sin(Math.PI * t);
    const y = 0.08 * Math.sin(Math.PI * t) - 0.18 * t * t;
    positions.push(-width, y, z);
    positions.push(width, y, z);
  }

  for (let i = 0; i < segments; i++) {
    const a = i * 2;
    const b = a + 1;
    const c = a + 2;
    const d = a + 3;
    indices.push(a, b, d, a, d, c);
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
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xb8d4e2, 80, 340);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  1200
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ready = false;

let oceanTime = 0.0;

const sunDir = new THREE.Vector3();
const sunElevation = THREE.MathUtils.degToRad(12);
const sunAzimuth = THREE.MathUtils.degToRad(230);
sunDir.setFromSphericalCoords(1, Math.PI / 2 - sunElevation, sunAzimuth);
sunDir.normalize();

const skyVertexShader = `
  varying vec3 vWorldPosition;

  void main() {
    vec4 worldPosition = modelMatrix * vec4(position, 1.0);
    vWorldPosition = worldPosition.xyz;
    gl_Position = projectionMatrix * viewMatrix * worldPosition;
  }
`;

const skyFragmentShader = `
  precision highp float;
  #include <common>

  varying vec3 vWorldPosition;

  uniform vec3 uSunDir;
  uniform vec3 uTopColor;
  uniform vec3 uHorizonColor;
  uniform vec3 uSunColor;

  void main() {
    vec3 dir = normalize(vWorldPosition - cameraPosition);
    float t = smoothstep(-0.02, 0.75, dir.y);
    vec3 color = mix(uHorizonColor, uTopColor, t);

    float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
    float disc = smoothstep(0.99955, 0.9999, sunDot);
    float glow = pow(sunDot, 90.0);
    color += uSunColor * (disc * 4.0 + glow * 0.4);

    gl_FragColor = vec4(color, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

const skyUniforms = {
  uSunDir: { value: sunDir.clone() },
  uTopColor: { value: new THREE.Color(0x2b6fa8) },
  uHorizonColor: { value: new THREE.Color(0xddebf3) },
  uSunColor: { value: new THREE.Color(0xffe1a8) }
};

const skyMaterial = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  vertexShader: skyVertexShader,
  fragmentShader: skyFragmentShader,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  fog: false
});

const sky = new THREE.Mesh(new THREE.SphereGeometry(800, 32, 16), skyMaterial);
sky.renderOrder = -1;
sky.frustumCulled = false;
scene.add(sky);

const sunLight = new THREE.DirectionalLight(0xfff0cf, 2.6);
sunLight.position.copy(sunDir).multiplyScalar(140);
sunLight.target.position.set(0, 2, 0);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -60;
sunLight.shadow.camera.right = 60;
sunLight.shadow.camera.top = 60;
sunLight.shadow.camera.bottom = -60;
sunLight.shadow.camera.near = 1;
sunLight.shadow.camera.far = 320;
sunLight.shadow.camera.updateProjectionMatrix();
sunLight.shadow.bias = -0.00025;
sunLight.shadow.normalBias = 0.025;

scene.add(sunLight);
scene.add(sunLight.target);
(window as any).__sun = sunLight;

const fillLight = new THREE.HemisphereLight(0xa7cce8, 0x42502f, 0.55);
scene.add(fillLight);

const waveGLSL = buildWaveGLSL();

const waterVertexShader = `
  precision highp float;
  #include <common>
  #include <fog_pars_vertex>

  uniform float uTime;

  varying vec3 vWorldPosition;
  varying vec3 vNormal;
  varying float vHeight;

  float waveHeight(vec2 p, float t, out vec2 grad) {
    float h = 0.0;
    grad = vec2(0.0);
    ${waveGLSL}
    return h;
  }

  void main() {
    vec2 p = position.xz;
    vec2 grad;
    float h = waveHeight(p, uTime, grad);

    vec3 displaced = vec3(position.x, h, position.z);
    vec4 worldPosition = modelMatrix * vec4(displaced, 1.0);

    vWorldPosition = worldPosition.xyz;
    vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
    vHeight = h;

    vec4 mvPosition = viewMatrix * worldPosition;
    gl_Position = projectionMatrix * mvPosition;

    #include <fog_vertex>
  }
`;

const waterFragmentShader = `
  precision highp float;
  #include <common>
  #include <fog_pars_fragment>

  uniform float uTime;
  uniform vec3 uSunDir;
  uniform vec3 uDeepColor;
  uniform vec3 uShallowColor;
  uniform vec3 uSkyTop;
  uniform vec3 uHorizonColor;
  uniform vec3 uFoamColor;

  varying vec3 vWorldPosition;
  varying vec3 vNormal;
  varying float vHeight;

  void main() {
    vec3 N = normalize(vNormal);
    vec3 V = normalize(cameraPosition - vWorldPosition);
    vec3 L = normalize(uSunDir);

    float ndv = max(dot(N, V), 0.0);
    float fresnel = pow(1.0 - ndv, 4.0);
    vec3 R = reflect(-V, N);

    vec3 reflection = mix(
      uHorizonColor,
      uSkyTop,
      smoothstep(-0.05, 0.75, R.y)
    );

    float depthMix = smoothstep(-0.85, 0.85, vHeight);
    vec3 base = mix(uDeepColor, uShallowColor, 0.2 + 0.55 * depthMix);

    vec3 H = normalize(L + V);
    float spec = pow(max(dot(N, H), 0.0), 140.0) * 3.0;
    float glint = pow(max(dot(R, L), 0.0), 180.0) * 1.4;

    vec3 color = mix(
      base,
      reflection,
      clamp(0.14 + fresnel * 0.86, 0.0, 1.0)
    );
    color += vec3(1.0, 0.86, 0.58) * (spec + glint);

    float crest = smoothstep(0.52, 0.9, vHeight);

    float dist = length(vWorldPosition.xz);
    float shore =
      smoothstep(12.0, 18.0, dist) *
      (1.0 - smoothstep(19.0, 28.0, dist));

    float pattern =
      0.5 +
      0.5 *
        sin(vWorldPosition.x * 2.3 + uTime * 1.7) *
        sin(vWorldPosition.z * 1.9 - uTime * 1.3);

    float shoreFoam =
      shore *
      smoothstep(-0.1, 0.5, vHeight) *
      (0.25 + 0.55 * pattern);

    float foamAmount = clamp(crest * 0.55 + shoreFoam, 0.0, 0.9);
    vec3 foam = mix(uFoamColor, vec3(1.0), 0.25);
    color = mix(color, foam, foamAmount);

    gl_FragColor = vec4(color, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    #include <fog_fragment>
  }
`;

const waterUniforms = {
  fogColor: { value: new THREE.Color(0xb8d4e2) },
  fogNear: { value: 80 },
  fogFar: { value: 340 },
  fogDensity: { value: 0.0 },
  uTime: { value: 0 },
  uSunDir: { value: sunDir.clone() },
  uDeepColor: { value: new THREE.Color(0x05384f) },
  uShallowColor: { value: new THREE.Color(0x1a8f9d) },
  uSkyTop: { value: new THREE.Color(0x3b78a7) },
  uHorizonColor: { value: new THREE.Color(0xd8e9f2) },
  uFoamColor: { value: new THREE.Color(0xf0fcff) }
};

const waterMaterial = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: waterVertexShader,
  fragmentShader: waterFragmentShader,
  fog: true
});

const oceanGeometry = new THREE.PlaneGeometry(600, 600, 220, 220);
oceanGeometry.rotateX(-Math.PI / 2);

const ocean = new THREE.Mesh(oceanGeometry, waterMaterial);
ocean.frustumCulled = false;
scene.add(ocean);

(window as any).__ocean = {
  heightAt,
  time: (): number => oceanTime
};

const islandGeometry = new THREE.PlaneGeometry(64, 64, 96, 96);
islandGeometry.rotateX(-Math.PI / 2);

const positionAttr = islandGeometry.getAttribute('position') as THREE.BufferAttribute;
const islandColors = new Float32Array(positionAttr.count * 3);

const wetSand = new THREE.Color(0x9b8357);
const sand = new THREE.Color(0xd6bd82);
const grass = new THREE.Color(0x477a36);
const rock = new THREE.Color(0x77705e);
const underwater = new THREE.Color(0x344642);
const tmpColor = new THREE.Color();

for (let i = 0; i < positionAttr.count; i++) {
  const x = positionAttr.getX(i);
  const z = positionAttr.getZ(i);
  const y = islandHeightAt(x, z);

  positionAttr.setY(i, y);

  if (y < -0.2) {
    tmpColor.copy(underwater);
  } else if (y < 1.0) {
    tmpColor.copy(wetSand);
    tmpColor.lerp(sand, THREE.MathUtils.smoothstep(y, -0.2, 1.0));
  } else if (y < 3.8) {
    tmpColor.copy(sand);
    tmpColor.lerp(grass, THREE.MathUtils.smoothstep(y, 1.0, 3.8));
  } else {
    tmpColor.copy(grass);
    tmpColor.lerp(rock, THREE.MathUtils.smoothstep(y, 4.0, 9.5));
  }

  const shade = 0.94 + 0.06 * Math.sin(x * 1.1 + z * 0.7);
  tmpColor.multiplyScalar(shade);

  islandColors[i * 3] = tmpColor.r;
  islandColors[i * 3 + 1] = tmpColor.g;
  islandColors[i * 3 + 2] = tmpColor.b;
}

positionAttr.needsUpdate = true;
islandGeometry.setAttribute('color', new THREE.BufferAttribute(islandColors, 3));
islandGeometry.computeVertexNormals();

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0
});

const islandMesh = new THREE.Mesh(islandGeometry, islandMaterial);
islandMesh.receiveShadow = true;
islandMesh.castShadow = true;

const islandGroup = new THREE.Group();
islandGroup.add(islandMesh);
scene.add(islandGroup);

(window as any).__island = islandMesh;

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6a4b2f,
  roughness: 0.9,
  metalness: 0.0
});

const palmLocations: Array<[number, number]> = [
  [-4.5, -2.0],
  [5.5, -6.0],
  [-9.0, 7.0],
  [8.0, 5.0],
  [10.5, -3.0],
  [-10.0, -5.0]
];

const leafData: LeafInstanceData[] = [];
const leafCountPerPalm = 10;

for (let i = 0; i < palmLocations.length; i++) {
  const [x, z] = palmLocations[i];
  const baseY = islandHeightAt(x, z);
  const height = 4.4 + (i % 3) * 0.45;
  const leanX = Math.sin(i * 2.1) * 1.15;
  const leanZ = Math.cos(i * 1.7) * 0.95;

  const p0 = new THREE.Vector3(x, baseY + 0.05, z);
  const p1 = new THREE.Vector3(
    x + leanX * 0.25,
    baseY + height * 0.35,
    z + leanZ * 0.25
  );
  const p2 = new THREE.Vector3(
    x + leanX * 0.55,
    baseY + height * 0.68,
    z + leanZ * 0.55
  );
  const p3 = new THREE.Vector3(x + leanX, baseY + height, z + leanZ);

  const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);
  const trunkGeometry = new THREE.TubeGeometry(curve, 10, 0.16, 6, false);
  const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  islandGroup.add(trunk);

  for (let j = 0; j < leafCountPerPalm; j++) {
    const angle = (j / leafCountPerPalm) * Math.PI * 2 + i * 0.37;
    const droop = 0.24 + 0.1 * Math.sin(j * 1.3 + i * 0.8);
    const scale = 0.85 + 0.1 * Math.sin(j * 0.7 + i);

    const position = p3.clone();
    position.x += Math.cos(angle) * 0.18;
    position.z += Math.sin(angle) * 0.18;
    position.y += -0.05 - (j % 3) * 0.03;

    leafData.push({
      position,
      yaw: angle,
      droop,
      scale,
      phase: i * 1.7 + j * 0.6
    });
  }
}

const leafGeometry = createLeafGeometry();
const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.8,
  metalness: 0.0,
  side: THREE.DoubleSide
});

const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafData.length);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);

for (let i = 0; i < leafData.length; i++) {
  const leafColor = new THREE.Color();
  leafColor.setHSL(
    0.27 + 0.035 * Math.sin(i * 1.7),
    0.55,
    0.22 + 0.06 * Math.sin(i * 2.3)
  );
  leaves.setColorAt(i, leafColor);
}

if (leaves.instanceColor !== null) {
  leaves.instanceColor.needsUpdate = true;
}

scene.add(leaves);
(window as any).__leaves = leaves;

const yAxis = new THREE.Vector3(0, 1, 0);
const xAxis = new THREE.Vector3(1, 0, 0);
const yawQuat = new THREE.Quaternion();
const droopQuat = new THREE.Quaternion();
const leafQuat = new THREE.Quaternion();
const leafPos = new THREE.Vector3();
const leafScale = new THREE.Vector3();
const leafMatrix = new THREE.Matrix4();

function updateLeaves(t: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const data = leafData[i];

    const yaw = data.yaw + Math.sin(t * 1.1 + data.phase) * 0.07;
    const droop = data.droop + Math.sin(t * 1.8 + data.phase * 1.3) * 0.035;

    yawQuat.setFromAxisAngle(yAxis, yaw);
    droopQuat.setFromAxisAngle(xAxis, droop);
    leafQuat.copy(yawQuat).multiply(droopQuat);

    leafPos.copy(data.position);
    leafPos.y += Math.sin(t * 2.1 + data.phase) * 0.025;

    leafScale.set(data.scale, data.scale, data.scale);
    leafMatrix.compose(leafPos, leafQuat, leafScale);

    leaves.setMatrixAt(i, leafMatrix);
  }

  leaves.instanceMatrix.needsUpdate = true;
}

updateLeaves(0);

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0x3e2a1d,
  roughness: 0.65,
  metalness: 0.05
});
const deckMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a5a36,
  roughness: 0.75,
  metalness: 0.0
});
const cabinMaterial = new THREE.MeshStandardMaterial({
  color: 0xe8e0cf,
  roughness: 0.6,
  metalness: 0.0
});
const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4f31,
  roughness: 0.8,
  metalness: 0.0
});
const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xf5f2e6,
  roughness: 0.75,
  metalness: 0.0,
  side: THREE.DoubleSide
});
const glassMaterial = new THREE.MeshStandardMaterial({
  color: 0x22343c,
  roughness: 0.3,
  metalness: 0.1
});

const hull = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.85, 2.8), hullMaterial);
hull.position.set(0, -0.05, -0.1);
boat.add(hull);

const bow = new THREE.Mesh(new THREE.ConeGeometry(0.85, 1.1, 8), hullMaterial);
bow.rotation.x = Math.PI / 2;
bow.scale.set(1, 1, 0.6);
bow.position.set(0, -0.05, 1.85);
boat.add(bow);

const deck = new THREE.Mesh(new THREE.BoxGeometry(1.35, 0.12, 2.2), deckMaterial);
deck.position.set(0, 0.43, -0.2);
boat.add(deck);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.65, 0.9), cabinMaterial);
cabin.position.set(0, 0.82, -0.8);
boat.add(cabin);

for (const side of [-1, 1]) {
  const port = new THREE.Mesh(new THREE.CircleGeometry(0.12, 12), glassMaterial);
  port.position.set(side * 0.481, 0.86, -0.8);
  port.rotation.y = side > 0 ? Math.PI / 2 : -Math.PI / 2;
  boat.add(port);
}

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 3.2, 8), mastMaterial);
mast.position.set(0, 2.1, 0.35);
boat.add(mast);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.3, 8), mastMaterial);
boom.rotation.x = Math.PI / 2;
boom.position.set(0, 0.95, 1.05);
boat.add(boom);

const sailGeometry = new THREE.BufferGeometry();
sailGeometry.setAttribute(
  'position',
  new THREE.Float32BufferAttribute(
    [
      0.0, 3.65, 0.35,
      0.0, 0.95, 1.65,
      0.0, 0.95, 0.35
    ],
    3
  )
);
sailGeometry.setIndex([0, 1, 2]);
sailGeometry.computeVertexNormals();

const sail = new THREE.Mesh(sailGeometry, sailMaterial);
boat.add(sail);

boat.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});

scene.add(boat);
(window as any).__boat = boat;

const BOAT_OFFSET = 0.42;

function updateBoat(t: number): void {
  const boatX = 12 + 1.8 * Math.sin(t * 0.025);
  const boatZ = 14 + 1.6 * Math.sin(t * 0.019);

  const dx = 1.8 * 0.025 * Math.cos(t * 0.025);
  const dz = 1.6 * 0.019 * Math.cos(t * 0.019);
  const yaw = Math.atan2(dx, dz);

  const forwardX = Math.sin(yaw);
  const forwardZ = Math.cos(yaw);
  const rightX = Math.cos(yaw);
  const rightZ = -Math.sin(yaw);

  const h = heightAt(boatX, boatZ, t);
  const hFront = heightAt(
    boatX + forwardX * 2.0,
    boatZ + forwardZ * 2.0,
    t
  );
  const hBack = heightAt(
    boatX - forwardX * 2.0,
    boatZ - forwardZ * 2.0,
    t
  );
  const hRight = heightAt(
    boatX + rightX * 1.0,
    boatZ + rightZ * 1.0,
    t
  );
  const hLeft = heightAt(
    boatX - rightX * 1.0,
    boatZ - rightZ * 1.0,
    t
  );

  const pitch = -Math.atan2(hFront - hBack, 4.0);
  const roll = Math.atan2(hRight - hLeft, 2.0);

  boat.position.set(boatX, h + BOAT_OFFSET, boatZ);
  boat.rotation.set(pitch, yaw, roll);
}

updateBoat(0);

let previousTime = performance.now();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const now = performance.now();
  const dt = Math.min(0.05, Math.max(0, (now - previousTime) / 1000));
  previousTime = now;

  oceanTime += dt;
  waterUniforms.uTime.value = oceanTime;

  updateBoat(oceanTime);
  updateLeaves(oceanTime);

  renderer.render(scene, camera);

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```