import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

/* ------------------------------------------------------------------ */
/*  Small helpers                                                      */
/* ------------------------------------------------------------------ */

function clampNum(x: number, a: number, b: number): number {
  return Math.min(b, Math.max(a, x));
}

function smoothstepNum(a: number, b: number, x: number): number {
  const t = clampNum((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
}

/** Fixed notation used when baking numbers into GLSL. */
function f7(v: number): string {
  return v.toFixed(7);
}

function hash2(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453;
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
  const top = a * (1 - u) + b * u;
  const bot = c * (1 - u) + d * u;
  return top * (1 - v) + bot * v;
}

function fbm(x: number, z: number): number {
  let sum = 0;
  let amp = 0.5;
  let freq = 1;
  for (let i = 0; i < 4; i++) {
    sum += amp * valueNoise(x * freq, z * freq);
    freq *= 2.03;
    amp *= 0.5;
  }
  return sum;
}

/* ------------------------------------------------------------------ */
/*  Waves — single source of truth for JS and GLSL                     */
/* ------------------------------------------------------------------ */

type WaveDef = {
  dirX: number;
  dirZ: number;
  wavelength: number;
  amplitude: number;
  speed: number;
  phase: number;
};

type Wave = WaveDef & { k: number; omega: number };

const WAVE_DEFS: WaveDef[] = [
  { dirX: 0.86, dirZ: 0.51, wavelength: 26.0, amplitude: 0.42, speed: 1.00, phase: 0.00 },
  { dirX: -0.64, dirZ: 0.77, wavelength: 17.0, amplitude: 0.26, speed: 1.15, phase: 1.70 },
  { dirX: 0.35, dirZ: -0.94, wavelength: 11.0, amplitude: 0.16, speed: 1.30, phase: 3.10 },
  { dirX: 0.98, dirZ: 0.20, wavelength: 6.5, amplitude: 0.09, speed: 1.50, phase: 5.00 },
];

const WAVES: Wave[] = WAVE_DEFS.map((w): Wave => {
  const m = Math.hypot(w.dirX, w.dirZ);
  const k = (2 * Math.PI) / w.wavelength;
  return {
    dirX: w.dirX / m,
    dirZ: w.dirZ / m,
    wavelength: w.wavelength,
    amplitude: w.amplitude,
    speed: w.speed,
    phase: w.phase,
    k,
    omega: w.speed * k,
  };
});

const AMP_SUM = WAVES.reduce((acc, w) => acc + w.amplitude, 0);

/** Vertical displacement at undisplaced position (x, z) at wave time t. */
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i];
    h += w.amplitude * Math.sin((w.dirX * x + w.dirZ * z) * w.k - w.omega * t + w.phase);
  }
  return h;
}

const phaseExpr = (w: Wave, p: string, t: string): string =>
  `(${f7(w.dirX)} * ${p}.x + ${f7(w.dirZ)} * ${p}.y) * ${f7(w.k)} - ${f7(w.omega)} * ${t} + ${f7(w.phase)}`;

const WAVE_GLSL = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
${WAVES.map((w) => `  h += ${f7(w.amplitude)} * sin(${phaseExpr(w, 'p', 't')});`).join('\n')}
  return h;
}

vec2 waveGradient(vec2 p, float t) {
  vec2 g = vec2(0.0);
${WAVES.map(
  (w) =>
    `  g += ${f7(w.amplitude * w.k)} * cos(${phaseExpr(w, 'p', 't')}) * vec2(${f7(w.dirX)}, ${f7(w.dirZ)});`
).join('\n')}
  return g;
}
`;

/* ------------------------------------------------------------------ */
/*  Renderer / scene / camera                                         */
/* ------------------------------------------------------------------ */

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.85;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();

const FOG_COLOR = 0xc4ced8;
const FOG_NEAR = 60;
const FOG_FAR = 300;
scene.fog = new THREE.Fog(FOG_COLOR, FOG_NEAR, FOG_FAR);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  1500
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

/* ------------------------------------------------------------------ */
/*  Sky + sun                                                         */
/* ------------------------------------------------------------------ */

const sky = new Sky();
sky.scale.setScalar(1000);
scene.add(sky);

const skyMat = sky.material as THREE.ShaderMaterial;
const skyUniforms = skyMat.uniforms;

skyUniforms['turbidity'].value = 8.0;
skyUniforms['rayleigh'].value = 2.5;
skyUniforms['mieCoefficient'].value = 0.006;
skyUniforms['mieDirectionalG'].value = 0.85;

const SUN_ELEVATION = 13;
const SUN_AZIMUTH = 215;

const sunDirection = new THREE.Vector3();
const phi = THREE.MathUtils.degToRad(90 - SUN_ELEVATION);
const theta = THREE.MathUtils.degToRad(SUN_AZIMUTH);
sunDirection.setFromSphericalCoords(1, phi, theta);
skyUniforms['sunPosition'].value.copy(sunDirection);

const sun = new THREE.DirectionalLight(0xffe9c0, 3.1);
sun.position.copy(sunDirection).multiplyScalar(130);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 40;
sun.shadow.camera.far = 280;
sun.shadow.camera.left = -62;
sun.shadow.camera.right = 62;
sun.shadow.camera.top = 62;
sun.shadow.camera.bottom = -62;
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.06;

const sunTarget = new THREE.Object3D();
sunTarget.position.set(0, 0, 0);
scene.add(sunTarget);
sun.target = sunTarget;
scene.add(sun);

const hemi = new THREE.HemisphereLight(0xa9c6f2, 0x3b2f24, 1.15);
scene.add(hemi);

/* ------------------------------------------------------------------ */
/*  Ocean                                                             */
/* ------------------------------------------------------------------ */

const OCEAN_SIZE = 400;
const OCEAN_SEGMENTS = 256;

const oceanGeometry = new THREE.PlaneGeometry(
  OCEAN_SIZE,
  OCEAN_SIZE,
  OCEAN_SEGMENTS,
  OCEAN_SEGMENTS
);
oceanGeometry.rotateX(-Math.PI / 2);

const oceanUniforms: Record<string, THREE.IUniform> = {
  uTime: { value: 0 },
  uSunDir: { value: sunDirection.clone() },
  uSunColor: { value: new THREE.Color(0xffe4b0) },
  uDeepColor: { value: new THREE.Color(0x07253c) },
  uShallowColor: { value: new THREE.Color(0x1d8a94) },
  uZenithColor: { value: new THREE.Color(0x2e6cb4) },
  uHorizonColor: { value: new THREE.Color(0xd8d2c2) },
  uFogColor: { value: new THREE.Color(FOG_COLOR) },
  uFogNear: { value: FOG_NEAR },
  uFogFar: { value: FOG_FAR },
  uAmpSum: { value: AMP_SUM },
};

const oceanVertexShader = `
uniform float uTime;

varying vec3 vWorldPos;
varying float vHeight;

${WAVE_GLSL}

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float h = waveHeight(p, uTime);
  pos.y += h;

  vec4 worldPos = modelMatrix * vec4(pos, 1.0);
  vWorldPos = worldPos.xyz;
  vHeight = h;

  gl_Position = projectionMatrix * viewMatrix * worldPos;
}
`;

const oceanFragmentShader = `
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uZenithColor;
uniform vec3 uHorizonColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
uniform float uAmpSum;

varying vec3 vWorldPos;
varying float vHeight;

${WAVE_GLSL}

void main() {
  vec2 p = vWorldPos.xz;
  vec2 g = waveGradient(p, uTime);

  // tiny extra ripples for sparkle — shading only, fades with distance
  float dist = length(vWorldPos - cameraPosition);
  float detail = 1.0 - smoothstep(25.0, 180.0, dist);
  g.x += detail * 0.09 * cos(p.x * 2.3 + p.y * 1.7 - uTime * 2.6);
  g.y += detail * 0.09 * cos(p.y * 2.1 - p.x * 1.1 - uTime * 2.1);

  vec3 N = normalize(vec3(-g.x, 1.0, -g.y));
  vec3 V = normalize(cameraPosition - vWorldPos);
  float NdV = clamp(dot(N, V), 0.0, 1.0);
  float fresnel = 0.02 + 0.98 * pow(1.0 - NdV, 5.0);

  vec3 R = reflect(-V, N);
  float up = clamp(R.y, 0.0, 1.0);
  vec3 skyRefl = mix(uHorizonColor, uZenithColor, pow(up, 0.5));
  float sunGlow = pow(clamp(dot(R, uSunDir), 0.0, 1.0), 8.0);
  skyRefl += uSunColor * sunGlow * 0.85;

  float r = length(p);
  float shore = 1.0 - smoothstep(13.0, 30.0, r);
  vec3 waterCol = mix(uDeepColor, uShallowColor, shore * 0.9);
  waterCol += uShallowColor * 0.25 * smoothstep(0.2, 1.0, vHeight / uAmpSum);

  vec3 col = mix(waterCol, skyRefl, fresnel);

  vec3 Hv = normalize(uSunDir + V);
  float ndh = clamp(dot(N, Hv), 0.0, 1.0);
  float spec = pow(ndh, 350.0) * 9.0 + pow(ndh, 30.0) * 0.35;
  col += uSunColor * spec;

  float crest = smoothstep(0.45, 0.9, vHeight / uAmpSum);
  float shoreBand = (1.0 - smoothstep(14.0, 21.0, r)) * smoothstep(9.0, 14.0, r);
  float wobble = 0.55 + 0.45 * sin(p.x * 1.7 + p.y * 1.3 + uTime * 1.4);
  float foam = clamp(crest * wobble * 1.1 + shoreBand * wobble * 0.9, 0.0, 1.0);

  vec3 foamCol = vec3(0.92, 0.96, 1.0) * (0.55 + 0.45 * clamp(dot(N, uSunDir), 0.0, 1.0));
  foamCol += uSunColor * 0.15;
  col = mix(col, foamCol, foam);

  float fog = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fog);

  gl_FragColor = vec4(col, 1.0);

  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: oceanUniforms,
  vertexShader: oceanVertexShader,
  fragmentShader: oceanFragmentShader,
});

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
ocean.frustumCulled = false;
scene.add(ocean);

/* ------------------------------------------------------------------ */
/*  Island                                                            */
/* ------------------------------------------------------------------ */

const ISLAND_RADIUS = 16;
const ISLAND_PEAK = 9;
const ISLAND_SIZE = 64;
const ISLAND_SEGMENTS = 128;

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const t = r / ISLAND_RADIUS;

  const dome = ISLAND_PEAK * Math.pow(Math.max(0, 1 - t * t), 1.35);
  const sink = -1.9 * Math.pow(t, 3);
  const falloff = Math.max(0, 1 - t * t);
  const ridge = (fbm(x * 0.11 + 3.7, z * 0.11 - 1.3) - 0.5) * 2.4 * falloff;
  const detail = (fbm(x * 0.55 - 7.1, z * 0.55 + 2.4) - 0.5) * 0.7 * Math.max(0, 1 - t);

  return dome + sink + ridge + detail;
}

const islandGroup = new THREE.Group();
scene.add(islandGroup);

const islandGeometry = new THREE.PlaneGeometry(
  ISLAND_SIZE,
  ISLAND_SIZE,
  ISLAND_SEGMENTS,
  ISLAND_SEGMENTS
);
islandGeometry.rotateX(-Math.PI / 2);

{
  const posAttr = islandGeometry.attributes.position as THREE.BufferAttribute;
  const count = posAttr.count;
  const colors = new Float32Array(count * 3);

  const sand = new THREE.Color(0xd8c48e);
  const wetSand = new THREE.Color(0x9c8a63);
  const grass = new THREE.Color(0x3c7a2a);
  const rock = new THREE.Color(0x6b6157);
  const tmp = new THREE.Color();

  for (let i = 0; i < count; i++) {
    const x = posAttr.getX(i);
    const z = posAttr.getZ(i);
    const h = islandHeight(x, z);
    posAttr.setY(i, h);

    const g1 = smoothstepNum(0.6, 2.2, h);
    const g2 = smoothstepNum(5.4, 8.4, h);

    tmp.copy(sand).lerp(grass, g1);
    tmp.lerp(rock, g2 * 0.9);

    const mottle = fbm(x * 0.7 + 11.0, z * 0.7 - 4.0);
    tmp.multiplyScalar(0.88 + 0.24 * mottle);

    const wet = 1 - smoothstepNum(-0.2, 1.4, h);
    tmp.lerp(wetSand, wet * 0.45);

    if (h < 0) {
      tmp.multiplyScalar(0.62);
    }

    colors[i * 3 + 0] = tmp.r;
    colors[i * 3 + 1] = tmp.g;
    colors[i * 3 + 2] = tmp.b;
  }

  posAttr.needsUpdate = true;
  islandGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  islandGeometry.computeVertexNormals();
}

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0,
});

const islandMesh = new THREE.Mesh(islandGeometry, islandMaterial);
islandMesh.receiveShadow = true;
islandMesh.castShadow = true;
islandGroup.add(islandMesh);

/* ------------------------------------------------------------------ */
/*  Palm trunks                                                       */
/* ------------------------------------------------------------------ */

function makeTaperedTube(
  points: THREE.Vector3[],
  baseRadius: number,
  tipRadius: number,
  radialSegments: number
): THREE.BufferGeometry {
  const curve = new THREE.CatmullRomCurve3(points);
  const rings = 20;
  const frames = curve.computeFrenetFrames(rings, false);

  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= rings; i++) {
    const u = i / rings;
    const p = curve.getPointAt(u);
    const radius = baseRadius + (tipRadius - baseRadius) * u;
    const n = frames.normals[i];
    const b = frames.binormals[i];

    for (let j = 0; j < radialSegments; j++) {
      const ang = (j / radialSegments) * Math.PI * 2;
      const sin = Math.sin(ang);
      const cos = -Math.cos(ang);
      positions.push(
        p.x + radius * (cos * n.x + sin * b.x),
        p.y + radius * (cos * n.y + sin * b.y),
        p.z + radius * (cos * n.z + sin * b.z)
      );
    }
  }

  for (let i = 0; i < rings; i++) {
    for (let j = 0; j < radialSegments; j++) {
      const jn = (j + 1) % radialSegments;
      const a = i * radialSegments + j;
      const bIdx = (i + 1) * radialSegments + j;
      const c = (i + 1) * radialSegments + jn;
      const d = i * radialSegments + jn;
      indices.push(a, bIdx, d);
      indices.push(bIdx, c, d);
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

type Palm = {
  crown: THREE.Vector3;
  baseAzimuth: number;
  phase: number;
};

const PALM_COUNT = 6;
const LEAVES_PER_PALM = 9;

const palmRadii: number[] = [4.6, 7.1, 9.4, 6.0, 11.2, 5.4];
const palmAngles: number[] = [0.35, 1.45, 2.55, 3.65, 4.75, 5.65];

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x9a7b4d,
  roughness: 0.9,
  metalness: 0.0,
});

const palms: Palm[] = [];

for (let i = 0; i < PALM_COUNT; i++) {
  const a = palmAngles[i % palmAngles.length];
  const rr = palmRadii[i % palmRadii.length];

  const baseX = Math.cos(a) * rr;
  const baseZ = Math.sin(a) * rr;
  const groundY = islandHeight(baseX, baseZ);

  const base = new THREE.Vector3(baseX, groundY - 0.1, baseZ);
  const leanX = Math.cos(a) * 1.0;
  const leanZ = Math.sin(a) * 1.0;
  const trunkHeight = 4.4 + 0.7 * ((i * 0.37) % 1);

  const top = new THREE.Vector3(
    baseX + leanX * 0.75,
    groundY + trunkHeight,
    baseZ + leanZ * 0.75
  );

  const pts: THREE.Vector3[] = [];
  const steps = 5;
  for (let s = 0; s <= steps; s++) {
    const u = s / steps;
    const p = base.clone().lerp(top, u);
    p.x += leanX * 0.55 * u * u;
    p.z += leanZ * 0.55 * u * u;
    pts.push(p);
  }

  const trunkGeo = makeTaperedTube(pts, 0.24, 0.12, 8);
  const trunk = new THREE.Mesh(trunkGeo, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  islandGroup.add(trunk);

  palms.push({
    crown: top.clone(),
    baseAzimuth: a + 0.6,
    phase: i * 1.31 + 0.4,
  });
}

/* ------------------------------------------------------------------ */
/*  Palm leaves — one InstancedMesh for everything                    */
/* ------------------------------------------------------------------ */

function makeLeafGeometry(): THREE.BufferGeometry {
  const length = 2.7;
  const segs = 10;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const x = u * length;
    const droop = -0.42 * u * u * length;
    const halfWidth = 0.30 * Math.sin(Math.PI * Math.pow(u, 0.75)) + 0.015;
    positions.push(x, droop - 0.04, halfWidth);
    positions.push(x, droop - 0.04, -halfWidth);
  }

  for (let i = 0; i < segs; i++) {
    const a = i * 2;
    const b = i * 2 + 1;
    const c = (i + 1) * 2;
    const d = (i + 1) * 2 + 1;
    indices.push(a, b, c, b, d, c);
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

const leafGeometry = makeLeafGeometry();
const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0x2f7a3a,
  roughness: 0.72,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const LEAF_INSTANCES = PALM_COUNT * LEAVES_PER_PALM;

const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, LEAF_INSTANCES);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.frustumCulled = false;
scene.add(leaves);

type LeafInstance = {
  crown: THREE.Vector3;
  baseAzimuth: number;
  baseTilt: number;
  scale: number;
  phase: number;
};

const leafInstances: LeafInstance[] = [];

for (let p = 0; p < palms.length; p++) {
  const palm = palms[p];
  for (let k = 0; k < LEAVES_PER_PALM; k++) {
    const frac = k / LEAVES_PER_PALM;
    leafInstances.push({
      crown: palm.crown.clone(),
      baseAzimuth: palm.baseAzimuth + frac * Math.PI * 2,
      baseTilt: -0.12 - 0.38 * frac - 0.10 * ((k * 0.53) % 1),
      scale: 0.9 + 0.25 * ((k * 0.71) % 1),
      phase: palm.phase + frac * 2.4,
    });
  }
}

const axisY = new THREE.Vector3(0, 1, 0);
const axisZ = new THREE.Vector3(0, 0, 1);
const qYaw = new THREE.Quaternion();
const qTilt = new THREE.Quaternion();
const qTotal = new THREE.Quaternion();
const leafMatrix = new THREE.Matrix4();
const leafScale = new THREE.Vector3();

function updateLeaves(t: number): void {
  for (let i = 0; i < leafInstances.length; i++) {
    const inst = leafInstances[i];
    const sway =
      Math.sin(t * 1.7 + inst.phase) * 0.13 +
      Math.sin(t * 2.9 + inst.phase * 1.7) * 0.06;

    const azimuth = inst.baseAzimuth + sway * 0.6;
    const tilt = inst.baseTilt + sway;

    qYaw.setFromAxisAngle(axisY, azimuth);
    qTilt.setFromAxisAngle(axisZ, tilt);
    qTotal.copy(qYaw).multiply(qTilt);

    leafScale.set(inst.scale, inst.scale, inst.scale);
    leafMatrix.compose(inst.crown, qTotal, leafScale);
    leaves.setMatrixAt(i, leafMatrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

updateLeaves(0);

/* ------------------------------------------------------------------ */
/*  Boat                                                              */
/* ------------------------------------------------------------------ */

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0xe9e3d5,
  roughness: 0.5,
  metalness: 0.05,
});

const woodMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a5a34,
  roughness: 0.85,
  metalness: 0.0,
});

const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xf6f1e4,
  roughness: 0.9,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const boat = new THREE.Group();

const hullShape = new THREE.Shape();
hullShape.moveTo(-0.5, -1.9);
hullShape.lineTo(0.5, -1.9);
hullShape.quadraticCurveTo(0.72, -1.9, 0.7, -0.9);
hullShape.quadraticCurveTo(0.66, 0.6, 0.05, 1.95);
hullShape.quadraticCurveTo(-0.66, 0.6, -0.7, -0.9);
hullShape.quadraticCurveTo(-0.72, -1.9, -0.5, -1.9);

const hullGeometry = new THREE.ExtrudeGeometry(hullShape, {
  depth: 0.55,
  bevelEnabled: true,
  bevelThickness: 0.1,
  bevelSize: 0.08,
  bevelSegments: 3,
  steps: 1,
});
hullGeometry.rotateX(-Math.PI / 2);
hullGeometry.rotateY(Math.PI);
hullGeometry.translate(0, -0.18, 0);
hullGeometry.computeVertexNormals();

const hull = new THREE.Mesh(hullGeometry, hullMaterial);
hull.castShadow = true;
hull.receiveShadow = true;
boat.add(hull);

const deck = new THREE.Mesh(new THREE.BoxGeometry(0.88, 0.07, 2.7), woodMaterial);
deck.position.set(0, 0.48, -0.15);
deck.castShadow = true;
deck.receiveShadow = true;
boat.add(deck);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.82, 0.55, 1.1), hullMaterial);
cabin.position.set(0, 0.78, -0.55);
cabin.castShadow = true;
cabin.receiveShadow = true;
boat.add(cabin);

const cabinRoof = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.08, 1.2), woodMaterial);
cabinRoof.position.set(0, 1.09, -0.55);
cabinRoof.castShadow = true;
cabinRoof.receiveShadow = true;
boat.add(cabinRoof);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 3.2, 8), woodMaterial);
mast.position.set(0, 2.06, 0.25);
mast.castShadow = true;
mast.receiveShadow = true;
boat.add(mast);

const sailGeometry = new THREE.PlaneGeometry(1.5, 2.2, 6, 10);
sailGeometry.rotateY(Math.PI / 2);
{
  const sailPos = sailGeometry.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < sailPos.count; i++) {
    const z = sailPos.getZ(i);
    const bulge = 0.30 * (1 - Math.pow(z / 0.75, 2));
    sailPos.setX(i, bulge);
  }
  sailPos.needsUpdate = true;
  sailGeometry.computeVertexNormals();
}

const sail = new THREE.Mesh(sailGeometry, sailMaterial);
sail.position.set(0, 2.1, 0.35);
sail.castShadow = true;
sail.receiveShadow = true;
boat.add(sail);

boat.position.set(12, 0, 14);
scene.add(boat);

/* ------------------------------------------------------------------ */
/*  Expose for tests                                                  */
/* ------------------------------------------------------------------ */

const waveState = { time: 0 };

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sun = sun;
(window as any).__island = islandGroup;
(window as any).__leaves = leaves;
(window as any).__boat = boat;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => heightAt(x, z, t),
  time: (): number => waveState.time,
};

/* ------------------------------------------------------------------ */
/*  Resize                                                            */
/* ------------------------------------------------------------------ */

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ------------------------------------------------------------------ */
/*  Animation loop                                                    */
/* ------------------------------------------------------------------ */

const clock = new THREE.Clock();
let firstFrameDone = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveState.time += dt;
  const t = waveState.time;

  oceanUniforms['uTime'].value = t;
  updateLeaves(t);

  // --- boat drift -------------------------------------------------
  const bx = 12 + 1.2 * Math.sin(t * 0.055);
  const bz = 14 + 1.2 * Math.cos(t * 0.043);

  // --- boat follows the waves -------------------------------------
  const hCenter = heightAt(bx, bz, t);
  const hFront = heightAt(bx, bz + 2.0, t);
  const hBack = heightAt(bx, bz - 2.0, t);
  const hRight = heightAt(bx + 1.2, bz, t);
  const hLeft = heightAt(bx - 1.2, bz, t);

  const pitch = Math.atan2(hBack - hFront, 4.0);
  const roll = Math.atan2(hRight - hLeft, 2.4);
  const yaw = 0.05 * Math.sin(t * 0.25);

  boat.position.set(bx, hCenter + 0.18, bz);
  boat.rotation.set(pitch, yaw, roll);

  renderer.render(scene, camera);

  if (!firstFrameDone) {
    firstFrameDone = true;
    (window as any).__ready = true;
  }
});
