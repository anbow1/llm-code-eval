```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ============================================================
   Wave model — shared between GLSL and JS so they match exactly
   ============================================================ */
interface WaveDef { dx: number; dz: number; amp: number; len: number; speed: number; phase: number; }

const RAW_WAVES: WaveDef[] = [
  { dx: 0.93, dz: 0.36, amp: 0.42, len: 17.0, speed: 1.02, phase: 0.0 },
  { dx: -0.66, dz: 0.75, amp: 0.27, len: 9.5,  speed: 1.38, phase: 1.9 },
  { dx: 0.42, dz: -0.91, amp: 0.16, len: 5.7,  speed: 1.90, phase: 4.2 },
  { dx: -0.97, dz: -0.24, amp: 0.09, len: 3.4, speed: 2.45, phase: 2.8 },
];
const WAVE_DEFS = RAW_WAVES.map((w) => {
  const l = Math.hypot(w.dx, w.dz);
  return { dx: w.dx / l, dz: w.dz / l, amp: w.amp, k: (Math.PI * 2) / w.len, speed: w.speed, phase: w.phase };
});

function oceanHeightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVE_DEFS.length; i++) {
    const w = WAVE_DEFS[i];
    h += w.amp * Math.sin((w.dx * x + w.dz * z) * w.k + t * w.speed + w.phase);
  }
  return h;
}

const smooth = (a: number, b: number, x: number): number => {
  const t = Math.min(Math.max((x - a) / (b - a), 0), 1);
  return t * t * (3 - 2 * t);
};
const hash2 = (x: number, z: number): number => {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453;
  return s - Math.floor(s);
};

/* ============================================================
   Renderer / Scene / Camera
   ============================================================ */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.72;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xd8e2e4, 95, 360);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1200);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 15;
controls.maxDistance = 120;
controls.maxPolarAngle = Math.PI * 0.46;
controls.autoRotate = false;

/* ============================================================
   Sun / Sky / Lights
   ============================================================ */
const sunDir = new THREE.Vector3(-0.55, 0.34, -0.72).normalize();

const sky = new Sky();
sky.scale.setScalar(2000);
const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;
skyUniforms['turbidity'].value = 6.5;
skyUniforms['rayleigh'].value = 1.9;
skyUniforms['mieCoefficient'].value = 0.0035;
skyUniforms['mieDirectionalG'].value = 0.8;
skyUniforms['sunPosition'].value.copy(sunDir);
scene.add(sky);

const sun = new THREE.DirectionalLight(0xffe3b8, 2.4);
sun.position.copy(sunDir).multiplyScalar(160);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -48;
sun.shadow.camera.right = 48;
sun.shadow.camera.top = 48;
sun.shadow.camera.bottom = -48;
sun.shadow.camera.near = 20;
sun.shadow.camera.far = 380;
sun.shadow.bias = -0.0002;
sun.shadow.normalBias = 0.6;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xcfe5ee, 0x1d3a34, 0.75);
scene.add(hemi);

/* ============================================================
   Ocean — 400x400 plane, 256x256 segments, custom shader
   ============================================================ */
const oceanUniforms = {
  uTime: { value: 0 },
  uWaves: { value: WAVE_DEFS.map((w) => new THREE.Vector4(w.dx, w.dz, w.amp, w.k)) },
  uWaveP: { value: WAVE_DEFS.map((w) => new THREE.Vector2(w.speed, w.phase)) },
  uDeep: { value: new THREE.Color(0x06283a).convertSRGBToLinear() },
  uShallow: { value: new THREE.Color(0x17687a).convertSRGBToLinear() },
  uSkyLo: { value: new THREE.Color(0xd3dee0).convertSRGBToLinear() },
  uSkyHi: { value: new THREE.Color(0x3f6d96).convertSRGBToLinear() },
  uSunColor: { value: new THREE.Color(0xffd9a4).convertSRGBToLinear() },
  uSunDir: { value: sunDir.clone() },
  uFogColor: { value: new THREE.Color(0xd8e2e4).convertSRGBToLinear() },
  uFogNear: { value: 95.0 },
  uFogFar: { value: 360.0 },
};

const oceanVertexShader = /* glsl */ `
uniform float uTime;
uniform vec4 uWaves[4];
uniform vec2 uWaveP[4];
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vElev;

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float h = 0.0;
  vec2 grad = vec2(0.0);
  for (int i = 0; i < 4; i++) {
    vec2 dir = uWaves[i].xy;
    float amp = uWaves[i].z;
    float k = uWaves[i].w;
    float sp = uWaveP[i].x;
    float ph = uWaveP[i].y;
    float arg = k * dot(p, dir) + uTime * sp + ph;
    h += amp * sin(arg);
    grad += dir * (amp * k * cos(arg));
  }
  pos.y += h;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vElev = h;
  vec4 wp = modelMatrix * vec4(pos, 1.0);
  vWorldPos = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

const oceanFragmentShader = /* glsl */ `
uniform float uTime;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uSkyLo;
uniform vec3 uSkyHi;
uniform vec3 uSunColor;
uniform vec3 uSunDir;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vElev;

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float dist = length(cameraPosition - vWorldPos);
  float dIsland = length(vWorldPos.xz);

  float shoreProx = 1.0 - smoothstep(13.0, 26.0, dIsland);
  float hm = smoothstep(-0.75, 0.9, vElev);
  hm = clamp(hm + shoreProx * 0.6, 0.0, 1.0);
  vec3 base = mix(uDeep, uShallow, hm);

  float ndl = max(dot(N, uSunDir), 0.0);
  base *= 0.72 + 0.5 * ndl;

  float fres = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
  vec3 R = reflect(-V, N);
  float ry = clamp(R.y, 0.0, 1.0);
  vec3 skyCol = mix(uSkyLo, uSkyHi, pow(ry, 0.7));
  vec3 col = mix(base, skyCol, clamp(0.18 + fres * 0.75, 0.0, 1.0));

  vec3 H = normalize(V + uSunDir);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 380.0) * 3.0 + pow(ndh, 48.0) * 0.4;
  col += uSunColor * spec;

  float crest = smoothstep(0.38, 0.92, vElev);
  float n = sin(vWorldPos.x * 2.15 + uTime * 1.35) * sin(vWorldPos.z * 2.6 - uTime * 1.6)
          + 0.7 * sin((vWorldPos.x + vWorldPos.z) * 1.35 + uTime * 0.9);
  float crestFoam = crest * smoothstep(0.35, 1.25, n);
  float ring = 1.0 - smoothstep(0.5, 2.8, abs(dIsland - 14.6 + sin(atan(vWorldPos.z, vWorldPos.x) * 4.0 + uTime * 0.45) * 0.6));
  float stripes = 0.55 + 0.45 * sin(dIsland * 2.4 - uTime * 2.0 + n * 0.6);
  float foam = clamp(crestFoam * 0.85 + ring * stripes, 0.0, 1.0);
  col = mix(col, vec3(0.92, 0.95, 0.96), foam * 0.85);

  float f = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, f);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);
const oceanMat = new THREE.ShaderMaterial({
  uniforms: oceanUniforms,
  vertexShader: oceanVertexShader,
  fragmentShader: oceanFragmentShader,
});
const ocean = new THREE.Mesh(oceanGeo, oceanMat);
scene.add(ocean);

/* ============================================================
   Island — procedural, vertex-colored
   ============================================================ */
function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  let h = Math.pow(Math.max(0, 1 - d / 19), 1.7) * 9.2;
  h += Math.pow(Math.max(0, 1 - Math.hypot(x - 5.5, z + 3.5) / 11), 2.1) * 3.2;
  h += Math.pow(Math.max(0, 1 - Math.hypot(x + 6.5, z - 4.5) / 10), 2.1) * 2.6;
  h += Math.sin(x * 0.32 + 1.3) * Math.cos(z * 0.27 + 0.8) * 0.7 * Math.max(0, 1 - d / 20);
  h += Math.sin(x * 0.9 + 4.0) * Math.sin(z * 0.8 + 2.0) * 0.25 * Math.max(0, 1 - d / 18);
  return h - 1.35;
}

const islandGeo = new THREE.PlaneGeometry(64, 64, 120, 120);
islandGeo.rotateX(-Math.PI / 2);
const islandPos = islandGeo.attributes.position as THREE.BufferAttribute;
const islandColors = new Float32Array(islandPos.count * 3);
const sandC = new THREE.Color(0xd8c48d).convertSRGBToLinear();
const grassA = new THREE.Color(0x5d8a3f).convertSRGBToLinear();
const grassB = new THREE.Color(0x40682f).convertSRGBToLinear();
const rockC = new THREE.Color(0x6e6a63).convertSRGBToLinear();
const underwaterC = new THREE.Color(0x8f8a68).convertSRGBToLinear();
const grassTmp = new THREE.Color();
const colTmp = new THREE.Color();
{
  const e = 0.35;
  for (let i = 0; i < islandPos.count; i++) {
    const x = islandPos.getX(i);
    const z = islandPos.getZ(i);
    const h = islandHeight(x, z);
    islandPos.setY(i, h);
    const dhx = (islandHeight(x + e, z) - islandHeight(x - e, z)) / (2 * e);
    const dhz = (islandHeight(x, z + e) - islandHeight(x, z - e)) / (2 * e);
    const grad = Math.hypot(dhx, dhz);
    const j = hash2(x * 3.1, z * 3.1);
    const j2 = hash2(x * 0.9 + 13.7, z * 0.9 + 7.3);
    grassTmp.copy(grassA).lerp(grassB, j2);
    colTmp.copy(sandC).lerp(grassTmp, smooth(0.7, 1.5, h + (j - 0.5) * 0.6));
    const rockAmt = Math.max(
      smooth(4.2, 5.9, h + (j - 0.5) * 1.2),
      smooth(0.9, 1.45, grad)
    );
    colTmp.lerp(rockC, rockAmt);
    if (h < 0.4) colTmp.lerp(underwaterC, 1 - smooth(-1.2, 0.4, h));
    islandColors[i * 3] = colTmp.r;
    islandColors[i * 3 + 1] = colTmp.g;
    islandColors[i * 3 + 2] = colTmp.b;
  }
}
islandGeo.setAttribute('color', new THREE.BufferAttribute(islandColors, 3));
islandGeo.computeVertexNormals();
const islandMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });
const island = new THREE.Mesh(islandGeo, islandMat);
island.receiveShadow = true;
scene.add(island);

/* rocks */
let rockSeed = 1234;
const rockRand = (): number => {
  rockSeed = (rockSeed * 16807) % 2147483647;
  return rockSeed / 2147483647;
};
const rockMat = new THREE.MeshStandardMaterial({ color: 0x76736c, roughness: 0.92, flatShading: true });
for (let i = 0; i < 6; i++) {
  const r = 0.5 + rockRand() * 0.8;
  const ang = rockRand() * Math.PI * 2;
  const dist = 5 + rockRand() * 10;
  const rx = Math.cos(ang) * dist;
  const rz = Math.sin(ang) * dist;
  const rock = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 0), rockMat);
  rock.position.set(rx, islandHeight(rx, rz) + r * 0.25, rz);
  rock.scale.set(1 + rockRand() * 0.6, 0.7 + rockRand() * 0.6, 1 + rockRand() * 0.6);
  rock.rotation.set(rockRand() * Math.PI, rockRand() * Math.PI, rockRand() * Math.PI);
  rock.castShadow = true;
  rock.receiveShadow = true;
  scene.add(rock);
}

/* ============================================================
   Palms — trunks + ONE InstancedMesh for all leaves
   ============================================================ */
interface LeafInfo { crown: THREE.Vector3; azimuth: number; tilt: number; phase: number; scale: number; }
const leafInfos: LeafInfo[] = [];
const trunkMat = new THREE.MeshStandardMaterial({ color: 0x7d5c38, roughness: 1.0 });
const coconutMat = new THREE.MeshStandardMaterial({ color: 0x4a3520, roughness: 0.7 });

let palmSeed = 9876;
const palmRand = (): number => {
  palmSeed = (palmSeed * 16807) % 2147483647;
  return palmSeed / 2147483647;
};

const palmSpots: Array<[number, number]> = [
  [5.5, 1.5], [-4.5, 4.5], [7.2, -3.2], [-6.2, -3.5],
  [1.2, 6.2], [-1.8, -6.2], [3.4, -5.0],
];

for (const [px, pz] of palmSpots) {
  const groundH = islandHeight(px, pz);
  if (groundH < 0.6) continue;
  const baseY = groundH - 0.15;
  const trunkH = 2.5 + palmRand() * 1.1;
  const lean = 0.45 + palmRand() * 0.45;
  const leanDir = palmRand() * Math.PI * 2;
  const leanX = Math.cos(leanDir);
  const leanZ = Math.sin(leanDir);

  const trunkGeo = new THREE.CylinderGeometry(0.15, 0.27, trunkH, 7, 8);
  trunkGeo.translate(0, trunkH / 2, 0);
  const tp = trunkGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < tp.count; i++) {
    const y = tp.getY(i);
    const t = y / trunkH;
    const off = lean * t * t;
    tp.setX(i, tp.getX(i) + leanX * off);
    tp.setZ(i, tp.getZ(i) + leanZ * off);
  }
  trunkGeo.computeVertexNormals();
  const trunk = new THREE.Mesh(trunkGeo, trunkMat);
  trunk.position.set(px, baseY, pz);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);

  const crown = new THREE.Vector3(px + leanX * lean, baseY + trunkH, pz + leanZ * lean);

  // coconuts
  for (let c = 0; c < 3; c++) {
    const ca = (c / 3) * Math.PI * 2 + palmRand();
    const nut = new THREE.Mesh(new THREE.SphereGeometry(0.11, 8, 6), coconutMat);
    nut.position.set(crown.x + Math.cos(ca) * 0.22, crown.y - 0.14, crown.z + Math.sin(ca) * 0.22);
    nut.castShadow = true;
    scene.add(nut);
  }

  const leavesPerPalm = 9;
  const azOffset = palmRand() * Math.PI * 2;
  for (let li = 0; li < leavesPerPalm; li++) {
    leafInfos.push({
      crown: crown.clone(),
      azimuth: azOffset + (li / leavesPerPalm) * Math.PI * 2 + (palmRand() - 0.5) * 0.35,
      tilt: 0.95 + palmRand() * 0.45,
      phase: palmRand() * Math.PI * 2,
      scale: 0.85 + palmRand() * 0.5,
    });
  }
}

/* leaf geometry: frond tapering, drooping, with a center ridge */
const leafGeo = new THREE.PlaneGeometry(0.55, 2.7, 1, 6);
{
  const lp = leafGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < lp.count; i++) {
    const y = lp.getY(i);             // -1.35 .. 1.35
    const t = (y + 1.35) / 2.7;       // 0 base .. 1 tip
    const halfW = Math.max(0.03, Math.pow(Math.sin(Math.PI * Math.min(Math.max(t, 0.02), 0.98)), 0.62) * 0.30);
    const x = lp.getX(i);
    lp.setX(i, x * (halfW / 0.275));
    lp.setZ(i, t * t * 1.05 + (1 - Math.abs(x) / 0.275) * 0.12);
  }
  leafGeo.translate(0, 1.35, 0);
  leafGeo.computeVertexNormals();
}
const leafMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.75,
  metalness: 0.0,
  side: THREE.DoubleSide,
});
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafInfos.length);
leaves.castShadow = true;
leaves.frustumCulled = false;
{
  const leafColor = new THREE.Color();
  for (let i = 0; i < leafInfos.length; i++) {
    const s = hash2(i * 3.7, i * 9.1);
    leafColor.setHex(0x2f6b26).lerp(new THREE.Color(0x55a047), s);
    leaves.setColorAt(i, leafColor);
  }
  if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
}
scene.add(leaves);

const dummy = new THREE.Object3D();
const tmpEuler = new THREE.Euler(0, 0, 0, 'YXZ');
function updateLeaves(t: number): void {
  for (let i = 0; i < leafInfos.length; i++) {
    const li = leafInfos[i];
    const swayTilt = li.tilt + Math.sin(t * 1.7 + li.phase) * 0.075;
    const swayAz = li.azimuth + Math.sin(t * 0.8 + li.phase * 1.7) * 0.06;
    const roll = Math.sin(t * 1.3 + li.phase * 2.1) * 0.09;
    tmpEuler.set(swayTilt, swayAz, roll, 'YXZ');
    dummy.position.copy(li.crown);
    dummy.quaternion.setFromEuler(tmpEuler);
    dummy.scale.setScalar(li.scale);
    dummy.updateMatrix();
    leaves.setMatrixAt(i, dummy.matrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
updateLeaves(0);

/* ============================================================
   Boat — primitives, ~4 units long, floats at (12, 0, 14)
   ============================================================ */
const boat = new THREE.Group();
boat.rotation.order = 'YXZ';

const hullShape = new THREE.Shape();
hullShape.moveTo(0, 2.15);
hullShape.quadraticCurveTo(1.05, 1.35, 1.02, -0.35);
hullShape.quadraticCurveTo(1.0, -1.55, 0.62, -1.95);
hullShape.lineTo(-0.62, -1.95);
hullShape.quadraticCurveTo(-1.0, -1.55, -1.02, -0.35);
hullShape.quadraticCurveTo(-1.05, 1.35, 0, 2.15);

const hullGeo = new THREE.ExtrudeGeometry(hullShape, {
  depth: 0.8,
  bevelEnabled: true,
  bevelThickness: 0.22,
  bevelSize: 0.2,
  bevelSegments: 3,
  steps: 1,
  curveSegments: 12,
});
hullGeo.rotateX(Math.PI / 2); // bow -> +Z, hull extends downward
const hullMat = new THREE.MeshStandardMaterial({ color: 0xede9dd, roughness: 0.55, metalness: 0.05 });
const hull = new THREE.Mesh(hullGeo, hullMat);
boat.add(hull);

const deckGeo = new THREE.ShapeGeometry(hullShape, 12);
deckGeo.rotateX(-Math.PI / 2);
deckGeo.rotateY(Math.PI);
const deck = new THREE.Mesh(
  deckGeo,
  new THREE.MeshStandardMaterial({ color: 0xa97b4f, roughness: 0.85 })
);
deck.scale.set(0.9, 1, 0.9);
deck.position.y = 0.235;
boat.add(deck);

const cabin = new THREE.Mesh(
  new THREE.BoxGeometry(1.35, 0.55, 1.25),
  new THREE.MeshStandardMaterial({ color: 0xf1ede1, roughness: 0.6 })
);
cabin.position.set(0, 0.52, -0.45);
boat.add(cabin);

const cabinWindows = new THREE.Mesh(
  new THREE.BoxGeometry(1.38, 0.16, 1.28),
  new THREE.MeshStandardMaterial({ color: 0x2b3a42, roughness: 0.25, metalness: 0.4 })
);
cabinWindows.position.set(0, 0.55, -0.45);
boat.add(cabinWindows);

const roof = new THREE.Mesh(
  new THREE.BoxGeometry(1.5, 0.12, 1.4),
  new THREE.MeshStandardMaterial({ color: 0x27455c, roughness: 0.55 })
);
roof.position.set(0, 0.86, -0.45);
boat.add(roof);

const mastMat = new THREE.MeshStandardMaterial({ color: 0x7c5a34, roughness: 0.8 });
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.09, 3.1, 10), mastMat);
mast.position.set(0, 1.79, 0.35);
boat.add(mast);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 1.8, 8), mastMat);
boom.rotation.x = Math.PI / 2;
boom.position.set(0, 1.02, -0.5);
boat.add(boom);

const sailMat = new THREE.MeshStandardMaterial({
  color: 0xf3ecdd,
  roughness: 0.85,
  side: THREE.DoubleSide,
});
const mainSailShape = new THREE.Shape();
mainSailShape.moveTo(0, 0.05);
mainSailShape.lineTo(0, 1.95);
mainSailShape.lineTo(1.62, 0.18);
mainSailShape.closePath();
const mainSail = new THREE.Mesh(new THREE.ShapeGeometry(mainSailShape), sailMat);
mainSail.rotation.y = Math.PI / 2;
mainSail.position.set(0.04, 1.0, 0.35);
boat.add(mainSail);

const jibShape = new THREE.Shape();
jibShape.moveTo(0, 0.1);
jibShape.lineTo(0, 1.75);
jibShape.lineTo(1.5, 0.32);
jibShape.closePath();
const jib = new THREE.Mesh(new THREE.ShapeGeometry(jibShape), sailMat);
jib.rotation.y = -Math.PI / 2;
jib.position.set(0.04, 1.0, 0.36);
boat.add(jib);

const flagShape = new THREE.Shape();
flagShape.moveTo(0, 0);
flagShape.lineTo(0.42, 0.09);
flagShape.lineTo(0, 0.18);
flagShape.closePath();
const flag = new THREE.Mesh(
  flagShape,
  new THREE.MeshStandardMaterial({ color: 0xc23b2b, side: THREE.DoubleSide, roughness: 0.7 })
);
flag.position.set(0.02, 3.3, 0.35);
boat.add(flag);

boat.traverse((obj) => {
  if ((obj as THREE.Mesh).isMesh) {
    obj.castShadow = true;
  }
});
scene.add(boat);

/* ============================================================
   Exposure for testing
   ============================================================ */
let waveTime = 0;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__sun = sun;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number) => oceanHeightAt(x, z, t),
  time: () => waveTime,
};

/* ============================================================
   Animation loop
   ============================================================ */
const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const t = clock.getElapsedTime();
  waveTime = t;
  oceanUniforms.uTime.value = t;

  // Boat: drift, buoyancy, pitch/roll from wave slope
  const bx = 12 + Math.sin(t * 0.06) * 1.8;
  const bz = 14 + Math.cos(t * 0.047 + 1.2) * 1.5;
  const yaw = 2.35 + Math.sin(t * 0.05) * 0.12;

  const hCenter = oceanHeightAt(bx, bz, t);
  const fx = Math.sin(yaw);
  const fz = Math.cos(yaw);
  const rx = Math.cos(yaw);
  const rz = -Math.sin(yaw);
  const hBow = oceanHeightAt(bx + fx * 1.9, bz + fz * 1.9, t);
  const hStern = oceanHeightAt(bx - fx * 1.9, bz - fz * 1.9, t);
  const hStar = oceanHeightAt(bx + rx * 1.0, bz + rz * 1.0, t);
  const hPort = oceanHeightAt(bx - rx * 1.0, bz - rz * 1.0, t);

  boat.position.set(bx, hCenter + 0.18, bz);
  boat.rotation.y = yaw;
  boat.rotation.x = -Math.atan2(hBow - hStern, 3.8) + Math.sin(t * 2.3) * 0.02;
  boat.rotation.z = Math.atan2(hStar - hPort, 2.0) + Math.sin(t * 1.9 + 1.0) * 0.035;

  flag.rotation.y = Math.sin(t * 5.0) * 0.4;

  // Swaying palm fronds
  updateLeaves(t);

  controls.update();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});

/* ============================================================
   Resize
   ============================================================ */
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```