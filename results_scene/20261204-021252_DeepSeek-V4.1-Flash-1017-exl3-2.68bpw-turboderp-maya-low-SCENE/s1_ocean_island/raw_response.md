```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

/* ------------------------------------------------------------------ *
 *  Waves (shared between GLSL and JavaScript)
 * ------------------------------------------------------------------ */

interface Wave {
  dx: number;
  dz: number;
  amp: number;
  k: number;
  om: number;
  ph: number;
}

const WAVES: Wave[] = [
  { dx: 0.9285, dz: 0.3714, amp: 0.30, k: 0.1208, om: 0.55, ph: 0.0 },
  { dx: -0.5145, dz: 0.8575, amp: 0.26, k: 0.2327, om: 0.78, ph: 1.7 },
  { dx: 0.6402, dz: -0.7682, amp: 0.18, k: 0.3927, om: 1.05, ph: 4.1 },
  { dx: -0.8944, dz: -0.4472, amp: 0.12, k: 0.5712, om: 1.32, ph: 2.6 },
];

const AMP_SUM = WAVES.reduce((acc, w) => acc + w.amp, 0);

function waveHeightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i];
    h += w.amp * Math.sin((w.dx * x + w.dz * z) * w.k - w.om * t + w.ph);
  }
  return h;
}

const f = (v: number): string => v.toFixed(6);

const heightTerms = WAVES.map(
  (w) =>
    `h += ${f(w.amp)} * sin(dot(vec2(${f(w.dx)}, ${f(w.dz)}), p) * ${f(w.k)} - ${f(
      w.om,
    )} * t + ${f(w.ph)});`,
).join('\n    ');

const normalTerms = WAVES.map(
  (w) => `c = cos(dot(vec2(${f(w.dx)}, ${f(w.dz)}), p) * ${f(w.k)} - ${f(w.om)} * t + ${f(
    w.ph,
  )});
    dhx += ${f(w.amp * w.k * w.dx)} * c;
    dhz += ${f(w.amp * w.k * w.dz)} * c;`,
).join('\n    ');

/* ------------------------------------------------------------------ *
 *  Renderer / scene / camera
 * ------------------------------------------------------------------ */

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.55;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xc2d6e2, 0.0065);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.5,
  6000,
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
camera.updateProjectionMatrix();

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = false;
controls.autoRotate = false;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 10;
controls.maxDistance = 220;
controls.update();

/* ------------------------------------------------------------------ *
 *  Sky + sun
 * ------------------------------------------------------------------ */

const sunDir = new THREE.Vector3().setFromSphericalCoords(
  1,
  Math.PI * 0.5 - THREE.MathUtils.degToRad(16),
  THREE.MathUtils.degToRad(-125),
);
sunDir.normalize();

const sky = new Sky();
sky.scale.setScalar(3000);
scene.add(sky);
{
  const u = sky.material.uniforms;
  u.turbidity.value = 6;
  u.rayleigh.value = 1.6;
  u.mieCoefficient.value = 0.005;
  u.mieDirectionalG.value = 0.8;
  u.sunPosition.value.copy(sunDir);
}

const sun = new THREE.DirectionalLight(0xfff1dc, 3.1);
sun.position.copy(sunDir).multiplyScalar(130);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -48;
sun.shadow.camera.right = 48;
sun.shadow.camera.top = 48;
sun.shadow.camera.bottom = -48;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 400;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.06;
sun.target.position.set(0, 0, 0);
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbfe0ff, 0x4d5a35, 1.15);
scene.add(hemi);

const ambient = new THREE.AmbientLight(0xffffff, 0.12);
scene.add(ambient);

/* ------------------------------------------------------------------ *
 *  Ocean
 * ------------------------------------------------------------------ */

const oceanGeometry = new THREE.PlaneGeometry(420, 420, 256, 256);
oceanGeometry.rotateX(-Math.PI / 2);

const oceanVertexShader = /* glsl */ `
  uniform float uTime;

  varying vec3 vWorldPos;
  varying vec3 vNormal;
  varying float vCrest;

  float waveH(vec2 p, float t) {
    float h = 0.0;
    ${heightTerms}
    return h;
  }

  vec3 waveN(vec2 p, float t) {
    float dhx = 0.0;
    float dhz = 0.0;
    float c = 0.0;
    ${normalTerms}
    return normalize(vec3(-dhx, 1.0, -dhz));
  }

  void main() {
    vec4 wp = modelMatrix * vec4(position, 1.0);
    vec2 p = wp.xz;
    float h = waveH(p, uTime);
    wp.y += h;

    vWorldPos = wp.xyz;
    vNormal = waveN(p, uTime);
    vCrest = h / ${f(AMP_SUM)};

    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;

const oceanFragmentShader = /* glsl */ `
  uniform vec3 uSunDir;
  uniform vec3 uSunColor;
  uniform vec3 uDeepColor;
  uniform vec3 uShallowColor;
  uniform vec3 uSkyColor;
  uniform vec3 uHorizonColor;
  uniform vec3 uFogColor;
  uniform float uFogDensity;

  varying vec3 vWorldPos;
  varying vec3 vNormal;
  varying float vCrest;

  void main() {
    vec3 N = normalize(vNormal);

    vec3 toCam = cameraPosition - vWorldPos;
    float dist = length(toCam);
    vec3 V = toCam / max(dist, 0.0001);

    float ndv = clamp(dot(N, V), 0.0, 1.0);
    float fres = 0.02 + 0.98 * pow(1.0 - ndv, 4.0);

    vec3 base = mix(uDeepColor, uShallowColor, smoothstep(-0.8, 1.0, vCrest));

    vec3 R = reflect(-V, N);
    vec3 skyRefl = mix(uHorizonColor, uSkyColor, smoothstep(-0.02, 0.6, R.y));

    vec3 col = mix(base, skyRefl, clamp(fres, 0.0, 1.0));

    vec3 H = normalize(uSunDir + V);
    float spec = pow(max(dot(N, H), 0.0), 200.0);
    float sheen = pow(max(dot(N, H), 0.0), 26.0);
    col += uSunColor * (spec * 3.0 + sheen * 0.18);

    float foam = smoothstep(0.58, 0.95, vCrest) * 0.7;
    col = mix(col, vec3(0.88, 0.93, 0.96), foam);

    float fogF = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
    col = mix(col, uFogColor, clamp(fogF, 0.0, 1.0));

    gl_FragColor = vec4(col, 1.0);

    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uSunDir: { value: sunDir.clone() },
    uSunColor: { value: new THREE.Color(0xffe2b4).convertSRGBToLinear() },
    uDeepColor: { value: new THREE.Color(0x073346).convertSRGBToLinear() },
    uShallowColor: { value: new THREE.Color(0x1d7f96).convertSRGBToLinear() },
    uSkyColor: { value: new THREE.Color(0x8fbde8).convertSRGBToLinear() },
    uHorizonColor: { value: new THREE.Color(0xc9dce8).convertSRGBToLinear() },
    uFogColor: { value: new THREE.Color(0xc2d6e2).convertSRGBToLinear() },
    uFogDensity: { value: 0.0065 },
  },
  vertexShader: oceanVertexShader,
  fragmentShader: oceanFragmentShader,
  side: THREE.FrontSide,
});

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
ocean.frustumCulled = false;
scene.add(ocean);

/* ------------------------------------------------------------------ *
 *  Island
 * ------------------------------------------------------------------ */

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z) / 21.0;
  if (r >= 1.0) return -2.0;
  const s = Math.pow(Math.cos(r * Math.PI * 0.5), 1.6);
  let h = s * 9.0 - 1.6 * (1.0 - s);
  h += s * 0.9 * Math.sin(x * 0.42 + 1.1) * Math.cos(z * 0.37 - 0.6);
  h += s * 0.5 * Math.sin(x * 0.9 - z * 0.8 + 2.0);
  return h;
}

const islandGeometry = new THREE.PlaneGeometry(46, 46, 128, 128);
islandGeometry.rotateX(-Math.PI / 2);

{
  const pos = islandGeometry.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);

  const sand = new THREE.Color(0xdcc793).convertSRGBToLinear();
  const wetSand = new THREE.Color(0xb9a97c).convertSRGBToLinear();
  const grass = new THREE.Color(0x4d7c33).convertSRGBToLinear();
  const rock = new THREE.Color(0x8b8478).convertSRGBToLinear();
  const tmp = new THREE.Color();

  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    const h = islandHeight(x, z);
    pos.setY(i, h);

    const beach = smoothstep(-0.6, 1.6, h);
    const green = smoothstep(0.9, 3.0, h);
    const stone = smoothstep(4.2, 8.2, h);

    tmp.copy(wetSand).lerp(sand, beach);
    tmp.lerp(grass, green);
    tmp.lerp(rock, stone);

    const shade = 0.92 + 0.08 * Math.sin(x * 1.7 + z * 1.3);
    colors[i * 3 + 0] = tmp.r * shade;
    colors[i * 3 + 1] = tmp.g * shade;
    colors[i * 3 + 2] = tmp.b * shade;
  }

  islandGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  islandGeometry.computeVertexNormals();
}

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0,
});

const island = new THREE.Mesh(islandGeometry, islandMaterial);
island.castShadow = true;
island.receiveShadow = true;
scene.add(island);

/* ------------------------------------------------------------------ *
 *  Palm trees
 * ------------------------------------------------------------------ */

interface LeafData {
  crown: THREE.Vector3;
  yaw: number;
  pitch: number;
  scale: number;
  phase: number;
}

const palmSpots: [number, number][] = [
  [7.5, 4.5],
  [-8.0, 6.0],
  [4.0, -8.5],
  [-6.0, -7.0],
  [12.5, 3.0],
  [-12.0, -4.0],
  [1.5, 10.5],
  [-2.0, -11.0],
];

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6a4a2e,
  roughness: 0.95,
  metalness: 0.0,
});

const crownPositions: THREE.Vector3[] = [];

for (let p = 0; p < palmSpots.length; p++) {
  const [px, pz] = palmSpots[p];
  const groundY = islandHeight(px, pz);
  const base = new THREE.Vector3(px, groundY - 0.1, pz);
  const ang = p * 1.31 + 0.4;
  const lean = new THREE.Vector3(Math.cos(ang), 0, Math.sin(ang));

  const pts: THREE.Vector3[] = [
    base.clone(),
    base.clone().addScaledVector(lean, 0.10).add(new THREE.Vector3(0, 1.2, 0)),
    base.clone().addScaledVector(lean, 0.42).add(new THREE.Vector3(0, 2.4, 0)),
    base.clone().addScaledVector(lean, 1.05).add(new THREE.Vector3(0, 3.3, 0)),
  ];

  const curve = new THREE.CatmullRomCurve3(pts);
  const tubeGeometry = new THREE.TubeGeometry(curve, 14, 0.14, 7, false);
  const trunk = new THREE.Mesh(tubeGeometry, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);

  crownPositions.push(pts[3].clone());
}

function makeLeafGeometry(length: number, droop: number): THREE.BufferGeometry {
  const segs = 10;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const x = u * length;
    const y = -droop * u * u;
    const w = 0.26 * Math.sin(Math.PI * Math.min(u * 1.06, 1)) + 0.015;
    positions.push(x, y, -w);
    positions.push(x, y, w);
  }

  for (let i = 0; i < segs; i++) {
    const a = i * 2;
    indices.push(a, a + 2, a + 1);
    indices.push(a + 1, a + 2, a + 3);
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

const leafGeometry = makeLeafGeometry(2.8, 1.15);
const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0x37852c,
  side: THREE.DoubleSide,
  roughness: 0.85,
  metalness: 0.0,
});

const LEAVES_PER_PALM = 9;
const leafCount = crownPositions.length * LEAVES_PER_PALM;

const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafCount);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
scene.add(leaves);

const leafData: LeafData[] = [];

for (let p = 0; p < crownPositions.length; p++) {
  for (let k = 0; k < LEAVES_PER_PALM; k++) {
    const yaw = (k / LEAVES_PER_PALM) * Math.PI * 2 + p * 0.73;
    const pitch = 0.62 - 0.28 * ((k % 3) / 2);
    leafData.push({
      crown: crownPositions[p],
      yaw,
      pitch,
      scale: 0.85 + 0.3 * Math.abs(Math.sin(p * 2.3 + k * 0.9)),
      phase: p * 1.7 + k * 0.9,
    });
  }
}

const _leafMatrix = new THREE.Matrix4();
const _leafQuat = new THREE.Quaternion();
const _leafEuler = new THREE.Euler(0, 0, 0, 'YXZ');
const _leafScale = new THREE.Vector3();

function updateLeaves(t: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const d = leafData[i];
    const sway = 0.10 * Math.sin(t * 1.4 + d.phase) + 0.05 * Math.sin(t * 2.7 + d.phase * 1.6);
    const flap = 0.08 * Math.sin(t * 2.1 + d.phase * 1.3);

    _leafEuler.set(flap, d.yaw + sway, d.pitch + sway * 0.6, 'YXZ');
    _leafQuat.setFromEuler(_leafEuler);
    _leafScale.setScalar(d.scale);
    _leafMatrix.compose(d.crown, _leafQuat, _leafScale);
    leaves.setMatrixAt(i, _leafMatrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

updateLeaves(0);

/* ------------------------------------------------------------------ *
 *  Boat
 * ------------------------------------------------------------------ */

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0xf3f1eb,
  roughness: 0.42,
  metalness: 0.06,
});
const woodMaterial = new THREE.MeshStandardMaterial({
  color: 0x9b7a4e,
  roughness: 0.8,
  metalness: 0.0,
});
const cabinMaterial = new THREE.MeshStandardMaterial({
  color: 0xe9e5db,
  roughness: 0.55,
  metalness: 0.05,
});
const roofMaterial = new THREE.MeshStandardMaterial({
  color: 0x7a4c34,
  roughness: 0.7,
  metalness: 0.0,
});
const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0xcfc6b8,
  roughness: 0.6,
  metalness: 0.15,
});
const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xf7f5ef,
  side: THREE.DoubleSide,
  roughness: 0.9,
  metalness: 0.0,
});

// --- hull ---
const hullShape = new THREE.Shape();
hullShape.moveTo(0, 2.05);
hullShape.bezierCurveTo(0.45, 1.7, 0.72, 1.0, 0.75, 0.1);
hullShape.bezierCurveTo(0.77, -0.9, 0.62, -1.75, 0.5, -1.95);
hullShape.lineTo(-0.5, -1.95);
hullShape.bezierCurveTo(-0.62, -1.75, -0.77, -0.9, -0.75, 0.1);
hullShape.bezierCurveTo(-0.72, 1.0, -0.45, 1.7, 0, 2.05);

const hullGeometry = new THREE.ExtrudeGeometry(hullShape, {
  depth: 1.0,
  bevelEnabled: true,
  bevelThickness: 0.25,
  bevelSize: 0.15,
  bevelSegments: 3,
  steps: 1,
  curveSegments: 16,
});
hullGeometry.rotateX(Math.PI / 2);
hullGeometry.computeVertexNormals();

const hull = new THREE.Mesh(hullGeometry, hullMaterial);
boat.add(hull);

// --- deck ---
const deck = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.1, 3.2), woodMaterial);
deck.position.set(0, 0.18, -0.05);
boat.add(deck);

// --- cabin ---
const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.5, 1.2), cabinMaterial);
cabin.position.set(0, 0.48, -0.55);
boat.add(cabin);

const roof = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.08, 1.35), roofMaterial);
roof.position.set(0, 0.76, -0.55);
boat.add(roof);

// --- mast & boom ---
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.07, 3.4, 8), mastMaterial);
mast.position.set(0, 0.25 + 1.7, 0.4);
boat.add(mast);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.9, 6), mastMaterial);
boom.rotation.x = Math.PI / 2;
boom.position.set(0, 0.95, -0.5);
boat.add(boom);

function makeSailGeometry(
  a: THREE.Vector3,
  b: THREE.Vector3,
  c: THREE.Vector3,
  bulge: number,
): THREE.BufferGeometry {
  const su = 8;
  const sv = 8;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let j = 0; j <= sv; j++) {
    const v = j / sv;
    for (let i = 0; i <= su; i++) {
      const u = i / su;
      const luff = a.clone().lerp(b, u);
      const p = luff.lerp(c, v);
      p.x += bulge * Math.sin(Math.PI * v) * (0.3 + 0.7 * u);
      positions.push(p.x, p.y, p.z);
    }
  }

  for (let j = 0; j < sv; j++) {
    for (let i = 0; i < su; i++) {
      const i0 = j * (su + 1) + i;
      const i1 = i0 + 1;
      const i2 = i0 + su + 1;
      const i3 = i2 + 1;
      indices.push(i0, i1, i2, i1, i3, i2);
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

const mainSailGeometry = makeSailGeometry(
  new THREE.Vector3(0, 0.95, 0.42),
  new THREE.Vector3(0, 3.6, 0.4),
  new THREE.Vector3(0, 1.0, -1.45),
  0.28,
);
const mainSail = new THREE.Mesh(mainSailGeometry, sailMaterial);
boat.add(mainSail);

const jibGeometry = makeSailGeometry(
  new THREE.Vector3(0, 0.3, 0.55),
  new THREE.Vector3(0, 2.95, 0.45),
  new THREE.Vector3(0, 0.45, 1.85),
  0.16,
);
const jib = new THREE.Mesh(jibGeometry, sailMaterial);
boat.add(jib);

boat.traverse((obj: THREE.Object3D) => {
  const mesh = obj as THREE.Mesh;
  if (mesh.isMesh) {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
  }
});

boat.position.set(12, 0.9, 14);
scene.add(boat);

function updateBoat(t: number, wt: number): void {
  const bx = 12 + 2.2 * Math.sin(t * 0.11);
  const bz = 14 + 2.2 * Math.cos(t * 0.09);
  const yaw = 0.5 + 0.12 * Math.sin(t * 0.06);

  const fx = Math.sin(yaw);
  const fz = Math.cos(yaw);
  const rx = Math.cos(yaw);
  const rz = -Math.sin(yaw);

  const d = 2.0;

  const hC = waveHeightAt(bx, bz, wt);
  const hF = waveHeightAt(bx + fx * d, bz + fz * d, wt);
  const hB = waveHeightAt(bx - fx * d, bz - fz * d, wt);
  const hR = waveHeightAt(bx + rx * d * 0.6, bz + rz * d * 0.6, wt);
  const hL = waveHeightAt(bx - rx * d * 0.6, bz - rz * d * 0.6, wt);

  boat.position.set(bx, hC + 0.9, bz);
  boat.rotation.set(
    -Math.atan2(hF - hB, 2 * d),
    yaw,
    Math.atan2(hR - hL, 1.2 * d),
  );
}

/* ------------------------------------------------------------------ *
 *  Animation loop
 * ------------------------------------------------------------------ */

const clock = new THREE.Clock();
let elapsed = 0;
let waveTime = 0;
let ready = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  elapsed += dt;
  waveTime = elapsed;

  oceanMaterial.uniforms.uTime.value = waveTime;
  updateBoat(elapsed, waveTime);
  updateLeaves(elapsed);

  controls.update();
  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});

/* ------------------------------------------------------------------ *
 *  Resize
 * ------------------------------------------------------------------ */

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ------------------------------------------------------------------ *
 *  Test hooks
 * ------------------------------------------------------------------ */

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sun = sun;
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => waveHeightAt(x, z, t),
  time: (): number => waveTime,
};
```