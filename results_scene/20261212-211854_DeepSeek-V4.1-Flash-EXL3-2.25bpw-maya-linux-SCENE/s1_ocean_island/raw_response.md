```ts
import * as THREE from 'three';

type Wave = {
  dx: number;
  dz: number;
  amplitude: number;
  wavelength: number;
  speed: number;
};

const rawWaves: Wave[] = [
  { dx: 1.0, dz: 0.35, amplitude: 0.34, wavelength: 24.0, speed: 1.0 },
  { dx: -0.45, dz: 1.0, amplitude: 0.24, wavelength: 15.0, speed: 1.35 },
  { dx: 0.8, dz: -0.65, amplitude: 0.16, wavelength: 9.5, speed: 1.9 },
  { dx: -0.7, dz: -0.35, amplitude: 0.08, wavelength: 5.5, speed: 2.6 }
];

const WAVES: Wave[] = rawWaves.map((w) => {
  const inv = 1 / Math.hypot(w.dx, w.dz);
  return {
    dx: w.dx * inv,
    dz: w.dz * inv,
    amplitude: w.amplitude,
    wavelength: w.wavelength,
    speed: w.speed
  };
});

const waveCount = WAVES.length;
let waveTime = 0;

function clamp01(v: number): number {
  return Math.max(0, Math.min(1, v));
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = clamp01((x - edge0) / (edge1 - edge0));
  return t * t * (3 - 2 * t);
}

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i]!;
    const k = (Math.PI * 2) / w.wavelength;
    const phase = (w.dx * x + w.dz * z) * k + t * w.speed + i * 0.7;
    h += w.amplitude * Math.sin(phase);
  }
  return h;
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const angle = Math.atan2(z, x);
  const shoreRadius =
    20.0 +
    2.2 * Math.sin(angle * 3.0 + 0.7) +
    1.4 * Math.sin(angle * 5.0 - 1.2);

  const dome = Math.max(0, 1 - r / shoreRadius);
  let h = 9.0 * Math.pow(dome, 1.7);

  h += 1.25 * Math.sin(x * 0.35 + 1.0) * Math.cos(z * 0.32 - 0.5) *
    clamp01(dome * 1.6);
  h += 0.55 * Math.sin(x * 0.75 - z * 0.55) * dome;

  if (r > shoreRadius) {
    h -= (r - shoreRadius) * 0.55;
  }

  return h;
}

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance'
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#7db0d4';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8bb7dd);

const fogColor = new THREE.Color(0xc7d9e5);
scene.fog = new THREE.Fog(fogColor.clone(), 75, 280);

const camera = new THREE.PerspectiveCamera(
  52,
  window.innerWidth / window.innerHeight,
  0.1,
  1000
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const sunDir = new THREE.Vector3(-0.55, 0.55, -0.45).normalize();

const skyUniforms = {
  uSunDir: { value: sunDir.clone() },
  uZenithColor: { value: new THREE.Color(0x4f93d0) },
  uHorizonColor: { value: new THREE.Color(0xc6e0ef) },
  uSunColor: { value: new THREE.Color(0xfff1cf) }
};

const skyMaterial = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  side: THREE.BackSide,
  depthWrite: false,
  fog: false,
  toneMapped: true,
  vertexShader: `
    varying vec3 vWorldPosition;

    void main() {
      vec4 world = modelMatrix * vec4(position, 1.0);
      vWorldPosition = world.xyz;
      gl_Position = projectionMatrix * viewMatrix * world;
    }
  `,
  fragmentShader: `
    #include <common>
    #include <tonemapping_pars_fragment>
    #include <colorspace_pars_fragment>

    uniform vec3 uSunDir;
    uniform vec3 uZenithColor;
    uniform vec3 uHorizonColor;
    uniform vec3 uSunColor;

    varying vec3 vWorldPosition;

    void main() {
      vec3 dir = normalize(vWorldPosition - cameraPosition);
      float h = clamp(dir.y, -1.0, 1.0);

      vec3 sky = mix(uHorizonColor, uZenithColor, smoothstep(-0.05, 0.75, h));

      float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
      float glow = pow(sunDot, 12.0) * 0.10 + pow(sunDot, 220.0) * 0.55;

      vec3 col = sky + uSunColor * glow;

      float disk = smoothstep(0.9993, 0.99985, sunDot);
      col = mix(col, uSunColor * 2.2, disk);

      gl_FragColor = vec4(col, 1.0);

      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `
});

const sky = new THREE.Mesh(
  new THREE.SphereGeometry(500, 48, 24),
  skyMaterial
);
sky.renderOrder = -10;
sky.frustumCulled = false;
scene.add(sky);

const sun = new THREE.DirectionalLight(0xfff2d6, 3.0);
sun.position.copy(sunDir).multiplyScalar(120);
sun.target.position.set(0, 0, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -60;
sun.shadow.camera.right = 60;
sun.shadow.camera.top = 60;
sun.shadow.camera.bottom = -60;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 260;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.025;
sun.shadow.camera.updateProjectionMatrix();

scene.add(sun.target);
scene.add(sun);

const hemisphere = new THREE.HemisphereLight(0xbcd7ff, 0x66553d, 0.8);
scene.add(hemisphere);

const ambient = new THREE.AmbientLight(0x9fb9d5, 0.15);
scene.add(ambient);

const oceanUniforms = {
  uTime: { value: 0 },
  uWaveDir: {
    value: WAVES.map((w) => new THREE.Vector2(w.dx, w.dz))
  },
  uWaveParams: {
    value: WAVES.map((w) => new THREE.Vector3(w.amplitude, w.wavelength, w.speed))
  },
  uSunDir: { value: sunDir.clone() },
  uSunColor: { value: new THREE.Color(0xfff3d4) },
  uDeepColor: { value: new THREE.Color(0x06344f) },
  uShallowColor: { value: new THREE.Color(0x2ba99b) },
  uHorizonColor: { value: new THREE.Color(0xc0ddeb) },
  uZenithColor: { value: new THREE.Color(0x5e9dcc) },
  uFoamColor: { value: new THREE.Color(0xe8f4f0) },
  uFogColor: { value: fogColor.clone() },
  uFogNear: { value: 75 },
  uFogFar: { value: 280 }
};

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: oceanUniforms,
  toneMapped: true,
  vertexShader: `
    #define NUM_WAVES ${waveCount}

    uniform float uTime;
    uniform vec2 uWaveDir[NUM_WAVES];
    uniform vec3 uWaveParams[NUM_WAVES];

    varying vec3 vWorldPosition;
    varying vec3 vNormal;
    varying float vHeight;
    varying vec2 vXZ;

    void main() {
      vec2 p = position.xz;

      float h = 0.0;
      vec2 grad = vec2(0.0);

      for (int i = 0; i < NUM_WAVES; i++) {
        float k = 6.28318530718 / uWaveParams[i].y;
        float phase = dot(uWaveDir[i], p) * k + uTime * uWaveParams[i].z + float(i) * 0.7;
        float s = sin(phase);
        float c = cos(phase);
        float a = uWaveParams[i].x;

        h += a * s;
        grad += a * k * uWaveDir[i] * c;
      }

      vec3 displaced = vec3(position.x, position.y + h, position.z);
      vec3 n = normalize(vec3(-grad.x, 1.0, -grad.y));

      vec4 world = modelMatrix * vec4(displaced, 1.0);

      vWorldPosition = world.xyz;
      vNormal = normalize(mat3(modelMatrix) * n);
      vHeight = h;
      vXZ = p;

      gl_Position = projectionMatrix * viewMatrix * world;
    }
  `,
  fragmentShader: `
    #include <common>
    #include <tonemapping_pars_fragment>
    #include <colorspace_pars_fragment>

    uniform float uTime;
    uniform vec3 uSunDir;
    uniform vec3 uSunColor;
    uniform vec3 uDeepColor;
    uniform vec3 uShallowColor;
    uniform vec3 uHorizonColor;
    uniform vec3 uZenithColor;
    uniform vec3 uFoamColor;
    uniform vec3 uFogColor;
    uniform float uFogNear;
    uniform float uFogFar;

    varying vec3 vWorldPosition;
    varying vec3 vNormal;
    varying float vHeight;
    varying vec2 vXZ;

    void main() {
      vec3 N = normalize(vNormal);

      float ripX =
        sin(vXZ.x * 4.1 + uTime * 3.2) * 0.035 +
        sin((vXZ.x + vXZ.y) * 7.3 - uTime * 2.7) * 0.020;
      float ripZ =
        cos(vXZ.y * 4.7 + uTime * 2.9) * 0.035 +
        cos((vXZ.x - vXZ.y) * 6.1 + uTime * 3.1) * 0.020;

      N = normalize(vec3(N.x + ripX, N.y, N.z + ripZ));

      vec3 V = normalize(cameraPosition - vWorldPosition);
      vec3 L = normalize(uSunDir);

      float ndv = clamp(dot(N, V), 0.0, 1.0);
      float fresnel = 0.04 + 0.96 * pow(1.0 - ndv, 5.0);

      vec3 R = reflect(-V, N);
      float skyT = clamp(R.y * 0.8 + 0.1, 0.0, 1.0);
      vec3 skyReflect = mix(
        uHorizonColor,
        uZenithColor,
        smoothstep(0.0, 0.7, skyT)
      );

      float r = length(vXZ);
      float shallow = 1.0 - smoothstep(16.0, 34.0, r);

      vec3 base = mix(uDeepColor, uShallowColor, shallow * 0.65);
      base = mix(
        base,
        uShallowColor,
        smoothstep(0.1, 0.8, vHeight) * 0.15
      );

      vec3 col = mix(base, skyReflect, fresnel);

      vec3 H = normalize(L + V);
      float spec = pow(max(dot(N, H), 0.0), 140.0);
      float sunReflection = pow(max(dot(R, L), 0.0), 260.0);
      col += uSunColor * (spec * 1.35 + sunReflection * 1.2);

      float crest = smoothstep(0.45, 0.80, vHeight);
      float shoreFoam =
        smoothstep(17.0, 20.0, r) *
        (1.0 - smoothstep(23.0, 30.0, r));

      float foamNoise =
        0.55 +
        0.45 *
          sin(vXZ.x * 2.3 + vXZ.y * 1.7 + uTime * 2.1) *
          sin(vXZ.x * 1.4 - vXZ.y * 2.7 - uTime * 1.6);

      float foam = clamp(
        (crest * 0.85 + shoreFoam * 0.55) * foamNoise,
        0.0,
        1.0
      );

      col = mix(col, uFoamColor, foam * 0.75);

      float fogFactor = smoothstep(
        uFogNear,
        uFogFar,
        distance(cameraPosition, vWorldPosition)
      );
      col = mix(col, uFogColor, fogFactor);

      gl_FragColor = vec4(col, 1.0);

      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `
});

const oceanGeometry = new THREE.PlaneGeometry(400, 400, 200, 200);
oceanGeometry.rotateX(-Math.PI / 2);
const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
scene.add(ocean);

const islandGeometry = new THREE.PlaneGeometry(52, 52, 80, 80);
islandGeometry.rotateX(-Math.PI / 2);

const islandPosition = islandGeometry.attributes.position as THREE.BufferAttribute;
const islandColors = new Float32Array(islandPosition.count * 3);

const wetSand = new THREE.Color(0x9c8a5d);
const sand = new THREE.Color(0xe0c98f);
const grass = new THREE.Color(0x4f7a34);
const rock = new THREE.Color(0x6b6358);
const tmpColor = new THREE.Color();

for (let i = 0; i < islandPosition.count; i++) {
  const x = islandPosition.getX(i);
  const z = islandPosition.getZ(i);
  const h = islandHeight(x, z);

  islandPosition.setY(i, h);

  const sandMix = smoothstep(-0.5, 0.6, h);
  const grassMix = smoothstep(0.6, 3.8, h);
  const rockMix = smoothstep(6.2, 9.0, h);

  tmpColor.copy(wetSand).lerp(sand, sandMix);
  tmpColor.lerp(grass, grassMix);
  tmpColor.lerp(rock, rockMix);

  const shade =
    0.88 +
    0.12 *
      Math.sin(x * 1.7 + z * 1.3) *
      Math.cos(x * 0.9 - z * 1.1);
  tmpColor.multiplyScalar(shade);

  islandColors[i * 3 + 0] = tmpColor.r;
  islandColors[i * 3 + 1] = tmpColor.g;
  islandColors[i * 3 + 2] = tmpColor.b;
}

islandPosition.needsUpdate = true;
islandGeometry.setAttribute(
  'color',
  new THREE.BufferAttribute(islandColors, 3)
);
islandGeometry.computeVertexNormals();

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0
});

const island = new THREE.Mesh(islandGeometry, islandMaterial);
island.castShadow = true;
island.receiveShadow = true;
scene.add(island);

const rockMaterial = new THREE.MeshStandardMaterial({
  color: 0x70685c,
  roughness: 0.9,
  metalness: 0.0
});

const rockDefs = [
  { x: -3, z: -11, s: 0.85 },
  { x: 6, z: 10, s: 0.95 },
  { x: -10, z: 5, s: 0.75 },
  { x: 9, z: -7, s: 0.82 },
  { x: 2, z: 6, s: 0.60 }
];

for (const def of rockDefs) {
  const mesh = new THREE.Mesh(
    new THREE.DodecahedronGeometry(def.s, 0),
    rockMaterial
  );
  mesh.position.set(
    def.x,
    islandHeight(def.x, def.z) + def.s * 0.35,
    def.z
  );
  mesh.scale.set(1.0, 0.65, 0.8);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);
}

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x75512f,
  roughness: 0.9,
  metalness: 0.0
});

type PalmDef = {
  x: number;
  z: number;
  leanX: number;
  leanZ: number;
  height: number;
  phase: number;
};

const palmDefs: PalmDef[] = [
  { x: 8, z: 4, leanX: 0.8, leanZ: 0.4, height: 4.6, phase: 0.2 },
  { x: -6, z: 8, leanX: -0.6, leanZ: 0.5, height: 4.9, phase: 1.1 },
  { x: 4, z: -8, leanX: 0.5, leanZ: -0.7, height: 4.3, phase: 2.3 },
  { x: -9, z: -3, leanX: -0.8, leanZ: -0.4, height: 5.0, phase: 3.6 },
  { x: 12, z: -2, leanX: 1.0, leanZ: 0.2, height: 4.8, phase: 4.9 },
  { x: 0, z: 11, leanX: 0.3, leanZ: 0.9, height: 4.2, phase: 5.7 },
  { x: 13, z: 6, leanX: 0.7, leanZ: 0.4, height: 4.5, phase: 6.4 }
];

type LeafInstanceData = {
  position: THREE.Vector3;
  yaw: number;
  tilt: number;
  phase: number;
  speed: number;
  swayAmp: number;
  scale: THREE.Vector3;
};

const leafData: LeafInstanceData[] = [];

for (let p = 0; p < palmDefs.length; p++) {
  const def = palmDefs[p]!;
  const baseY = islandHeight(def.x, def.z);
  const trunkHeight = def.height;

  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(
      def.leanX * 0.08,
      trunkHeight * 0.35,
      def.leanZ * 0.08
    ),
    new THREE.Vector3(
      def.leanX * 0.36,
      trunkHeight * 0.70,
      def.leanZ * 0.36
    ),
    new THREE.Vector3(def.leanX, trunkHeight, def.leanZ)
  ]);

  const trunkGeometry = new THREE.TubeGeometry(curve, 12, 0.18, 6, false);
  const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
  trunk.position.set(def.x, baseY, def.z);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);

  const crown = new THREE.Vector3(
    def.x + def.leanX,
    baseY + trunkHeight,
    def.z + def.leanZ
  );

  for (let i = 0; i < 8; i++) {
    const yaw = (i / 8) * Math.PI * 2 + def.phase;
    const tilt = 0.28 + (((i * 37 + p * 13) % 20) / 100) * 0.45;

    leafData.push({
      position: crown.clone(),
      yaw,
      tilt,
      phase: def.phase + i * 0.83,
      speed: 1.2 + (i % 3) * 0.15,
      swayAmp: 0.16 + (p % 3) * 0.03,
      scale: new THREE.Vector3(
        0.9 + (i % 4) * 0.07,
        1.0,
        0.9 + (i % 3) * 0.08
      )
    });
  }
}

const leafGeometry = new THREE.BufferGeometry();
const leafPositions = new Float32Array([
  0, 0, 0,
  -0.22, 0, 0.7,
  -0.40, 0, 1.35,
  -0.15, 0, 2.0,
  0, 0, 2.6,
  0.15, 0, 2.0,
  0.40, 0, 1.35,
  0.22, 0, 0.7
]);

leafGeometry.setAttribute(
  'position',
  new THREE.BufferAttribute(leafPositions, 3)
);
leafGeometry.setIndex([
  0, 1, 2,
  0, 2, 3,
  0, 3, 4,
  0, 4, 5,
  0, 5, 6,
  0, 6, 7,
  0, 7, 1
]);
leafGeometry.computeVertexNormals();

const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0x3f8c38,
  roughness: 0.7,
  metalness: 0.0,
  side: THREE.DoubleSide
});

const leaves = new THREE.InstancedMesh(
  leafGeometry,
  leafMaterial,
  leafData.length
);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(leaves);

const tempMatrix = new THREE.Matrix4();
const tempQuaternion = new THREE.Quaternion();
const tempTiltQuaternion = new THREE.Quaternion();
const tempYawQuaternion = new THREE.Quaternion();
const xAxis = new THREE.Vector3(1, 0, 0);
const yAxis = new THREE.Vector3(0, 1, 0);

function updateLeafInstances(t: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const leaf = leafData[i]!;

    const sway =
      Math.sin(t * leaf.speed + leaf.phase) * leaf.swayAmp;
    const yawSway =
      Math.sin(t * leaf.speed * 0.65 + leaf.phase * 1.7) * 0.05;

    tempTiltQuaternion.setFromAxisAngle(xAxis, leaf.tilt + sway);
    tempYawQuaternion.setFromAxisAngle(yAxis, leaf.yaw + yawSway);

    tempQuaternion.copy(tempYawQuaternion).multiply(tempTiltQuaternion);
    tempMatrix.compose(leaf.position, tempQuaternion, leaf.scale);
    leaves.setMatrixAt(i, tempMatrix);
  }

  leaves.instanceMatrix.needsUpdate = true;
}

updateLeafInstances(0);

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0xf2ead8,
  roughness: 0.35,
  metalness: 0.08
});

const deckMaterial = new THREE.MeshStandardMaterial({
  color: 0x7b5130,
  roughness: 0.75,
  metalness: 0.0
});

const cabinMaterial = new THREE.MeshStandardMaterial({
  color: 0xf5f2e8,
  roughness: 0.5,
  metalness: 0.0
});

const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0x4b3623,
  roughness: 0.8,
  metalness: 0.0
});

const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xf6f0d4,
  roughness: 0.6,
  metalness: 0.0,
  side: THREE.DoubleSide
});

const hull = new THREE.Mesh(
  new THREE.SphereGeometry(1, 32, 16),
  hullMaterial
);
hull.scale.set(0.95, 0.48, 2.1);
hull.position.y = 0.12;
boat.add(hull);

const deck = new THREE.Mesh(
  new THREE.BoxGeometry(1.45, 0.12, 2.9),
  deckMaterial
);
deck.position.set(0, 0.5, -0.05);
boat.add(deck);

const cabin = new THREE.Mesh(
  new THREE.BoxGeometry(1.05, 0.55, 1.1),
  cabinMaterial
);
cabin.position.set(0, 0.82, -0.55);
boat.add(cabin);

const roof = new THREE.Mesh(
  new THREE.BoxGeometry(1.2, 0.08, 1.25),
  deckMaterial
);
roof.position.set(0, 1.12, -0.55);
boat.add(roof);

const mast = new THREE.Mesh(
  new THREE.CylinderGeometry(0.06, 0.07, 3.1, 8),
  mastMaterial
);
mast.position.set(0, 1.75, 0.5);
boat.add(mast);

const sailGeometry = new THREE.BufferGeometry();
sailGeometry.setAttribute(
  'position',
  new THREE.Float32BufferAttribute([
    0, 0.65, 0.5,
    0, 3.15, 0.5,
    0, 0.75, -1.45
  ], 3)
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

const oceanApi = {
  heightAt,
  time: (): number => waveTime
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = oceanApi;
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__sun = sun;
(window as any).__ready = false;

let ready = false;
const clock = new THREE.Clock();

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onResize);

renderer.setAnimationLoop(() => {
  const delta = clock.getDelta();
  waveTime += delta;

  oceanMaterial.uniforms.uTime.value = waveTime;

  const boatX = 12 + Math.sin(waveTime * 0.05) * 3.0;
  const boatZ = 14 + Math.sin(waveTime * 0.037) * 3.0;

  const yaw =
    Math.atan2(-boatX, -boatZ) +
    Math.sin(waveTime * 0.08) * 0.08;

  const forwardX = Math.sin(yaw);
  const forwardZ = Math.cos(yaw);
  const sideX = Math.cos(yaw);
  const sideZ = -Math.sin(yaw);

  const hFront = heightAt(
    boatX + forwardX * 1.8,
    boatZ + forwardZ * 1.8,
    waveTime
  );
  const hBack = heightAt(
    boatX - forwardX * 1.8,
    boatZ - forwardZ * 1.8,
    waveTime
  );
  const hRight = heightAt(
    boatX + sideX * 1.0,
    boatZ + sideZ * 1.0,
    waveTime
  );
  const hLeft = heightAt(
    boatX - sideX * 1.0,
    boatZ - sideZ * 1.0,
    waveTime
  );

  const pitch = Math.atan2(hBack - hFront, 3.6);
  const roll = Math.atan2(hRight - hLeft, 2.0);

  boat.position.set(
    boatX,
    heightAt(boatX, boatZ, waveTime) + 0.30,
    boatZ
  );
  boat.rotation.set(pitch, yaw, roll, 'YXZ');

  updateLeafInstances(waveTime);

  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```