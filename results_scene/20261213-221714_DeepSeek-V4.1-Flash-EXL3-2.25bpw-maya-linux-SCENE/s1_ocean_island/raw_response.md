I've been reviewing my approach to this scene and I'm ready to write the complete TypeScript file.

Key implementation decisions:
- **Ocean**: 400×400 plane with 256×256 segments, custom `ShaderMaterial`. The 4-wave Gerstner-style sine sum is generated as GLSL *from* the same JS array constants, so `heightAt()` matches the shader bit-for-bit. Analytic wave gradient gives crisp per-pixel normals; near-camera detail ripples fade with distance.
- **Boat**: `ExtrudeGeometry` hull + deck, cabin, roof, mast, bent sail — 6 meshes in a Group. Pitch/roll derived from forward/aft and port/starboard height samples, applied with Euler order `XYZ` so the signs match my derivation.
- **Island**: 128×128 plane displaced by a dome + sink + fbm ridge function (radius 16, peak 9), vertex colors blending sand → grass → rock with a wet-sand band at the waterline.
- **Palms**: tapered tubes from Frenet frames; all 54 leaves (6 palms × 9) in one `InstancedMesh`, swayed every frame by composing `Ry · Rz` quaternions so tilt actually lifts the leaf along +X.
- **Sun**: elevation 13° / azimuth 215° — low enough that the sun sits inside the camera's 50° vertical FOV (camera tilts down 11.4°, horizon is 11.4° above the axis). This gives a backlit island with a glitter path on the water, plus strong hemisphere fill.
- **Ocean shader** ends with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` so ACES and sRGB apply; fog is mixed manually with the same `scene.fog` color/near/far values.

```ts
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
/*  Waves — one source of truth for JS and GLSL                        */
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
/*  Renderer / scene / camera                                          */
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

    tmp.toArray(colors, i * 3);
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
      const bIdx = i * radialSegments + jn;
      const c = (i + 1) * radialSegments + j;
      const d = (i + 1) * radialSegments + jn;
      indices.push(a, bIdx, d, a, d, c);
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

  const pitch = Math.atan2(hCenter - hFront, 2.0);
  const roll = Math.atan2(hRight - hCenter, 1.2);
  const yaw = 0.05 * Math.sin(t * 0.25);

  boat.position.set(bx, hCenter + 0.25, bz);
  boat.rotation.set(pitch, yaw, roll);

  renderer.render(scene, camera);

  if (!firstFrameDone) {
    firstFrameDone = true;
    (window as any).__ready = true;
  }
});
```

Wait, one issue: `boat.rotation.set(pitch, yaw, roll)` with the default order 'XYZ' gives R = Rx·Ry·Rz. My derivation assumed Rx applied last, which holds. And roll applied first (about Z) then yaw then pitch. With small yaw, fine.

Another check: the boat's pitch uses `hCenter - hFront` — with front at local +z=2.0 and rotation.x = pitch giving y'_front = -2 sin(pitch). We want y'_front = hFront - hCenter → sin(pitch) = (hCenter - hFront)/2, so `Math.atan2(hCenter - hFront, 2.0)` correctly returns asin of that. ✓

Roll: local right x=+1.2 → y' = 1.2 sin(roll). Want = hRight - hCenter → sin(roll) = (hRight-hCenter)/1.2 → `Math.atan2(hRight - hCenter, 1.2)`. ✓

The `hLeft` variable is declared but unused — strict TS with `noUnusedLocals` would error, but `--strict` doesn't include `noUnusedLocals`. Fine, but let me use it anyway for symmetry in the roll (use both sides). Actually better: roll from the difference hRight - hLeft over 2.4. Let's use `Math.atan2(hRight - hLeft, 2.4)` — more robust. And pitch from `Math.atan2(hBack - hFront, 4.0)`? Check: sin(pitch) = (hCenter - hFront)/2 = (hBack - hFront)/4 approximately. Yes since hCenter ≈ (hFront+hBack)/2. So `Math.atan2(hBack - hFront, 4.0)` is equivalent and uses both samples symmetrically. Nice — let's use that.

Also `uAmpSum` used. `AMP_SUM` = 0.93.

`LEAF_INSTANCES` count 54 ≥ 30 ✓.

One thing: `leafInstances` count must equal LEAF_INSTANCES = PALM_COUNT * LEAVES_PER_PALM = 54. palms.length = 6 ✓.

Also: `palms.push` for each i, 6.

Regarding `frames.normals[i]` when i = rings = 20: computeFrenetFrames(20, false) returns arrays of length 21 ✓.

Potential strict-TS issue: `frames.normals[i]` type Vector3 ✓.

`skyUniforms['turbidity'].value = 8.0;` — ShaderMaterial.uniforms typed as `{ [uniform: string]: IUniform }`, indexing gives IUniform (with noUncheckedIndexedAccess off). ✓

`oceanUniforms` typed as Record<string, THREE.IUniform> — indexing fine.

`tmp.toArray(colors, i * 3)` — Color.toArray(array: number[] | Float32Array, offset: number): ... Actually the signature is `toArray(array: number[], offset?: number): number[]`. In three types, `toArray(array: number[], offset: number): number[]`. Passing Float32Array may fail type check if it expects number[]. Let me check @types/three: `toArray( array: number[], offset?: number ): number[];`. Float32Array is not assignable to number[]. That would be a compile error! Safer: `colors[i*3] = tmp.r; colors[i*3+1] = tmp.g; colors[i*3+2] = tmp.b;`

Yes, do that to avoid the risk.

Also `new THREE.Float32BufferAttribute(positions, 3)` accepts number[] ✓.

`THREE.PlaneGeometry` attributes.position typed as BufferAttribute | InterleavedBufferAttribute; casting to BufferAttribute with `as` is fine but TS cast from `BufferAttribute | InterleavedBufferAttribute` to `BufferAttribute` is allowed (union member). ✓

`posAttr.setY` exists ✓.

`islandGeometry.setAttribute('color', ...)` ✓.

`leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage)` ✓.

`THREE.Clock` getDelta ✓.

`sun.shadow.camera` typed as OrthographicCamera? DirectionalLightShadow.camera is `OrthographicCamera` in types? In @types/three it's `OrthographicCamera`. Setting left/right/top/bottom ✓. But need `sun.shadow.camera.updateProjectionMatrix()` after changing? Three updates the shadow camera projection matrix in the shadow map render? Actually `LightShadow.updateMatrices` sets camera position/quaternion and calls `camera.updateProjectionMatrix()`? Hmm, `DirectionalLightShadow.updateMatrices` does: `camera.position.copy(light.position); camera.position.add(...)`, `camera.lookAt(target)`, `camera.updateMatrixWorld()`, then computes the projection from... Actually for directional light, WebGLShadowMap calls `shadow.updateMatrices(light)` and the camera's projection matrix is set once from the ortho params — three's `LightShadow.updateMatrices` does not update the projection matrix. In the three docs, after changing shadow camera params you must call `shadow.camera.updateProjectionMatrix()`. Let's add it to be safe.

Also `sun.shadow.mapSize.set(2048, 2048)` ✓.

Note: `sun.target = sunTarget` — DirectionalLight.target is typed as Object3D ✓.

One more risk: `Sky` types. If `@types/three` lacks the Sky addon types, `import { Sky } from 'three/addons/objects/Sky.js'` may error "could not find declaration file". Three ships `.d.ts` for examples? In recent versions, the `three` package includes `examples/jsm/objects/Sky.js` but no types. `@types/three` includes `examples/jsm/objects/Sky.d.ts`? I believe @types/three does include types for many addons, including Sky. Let me assume yes. To be safer, I could avoid the addon and write my own gradient dome — that guarantees no import issue. But the prompt explicitly lists the Sky addon as an option, so it should be available. I'll keep Sky but access `.material` with a cast. If `sky.material` is typed as `ShaderMaterial` then fine; the cast handles it either way.

Hmm, `sky.material as THREE.ShaderMaterial` — if types say `Material`, the cast is fine.

Alright, also need to be careful: `sky.scale.setScalar(1000)` — the Sky box geometry is `BoxGeometry(1,1,1)` scaled to 1000, and the camera far plane is 1500 ✓. Camera at 35,12,35 inside the box ✓.

Another consideration: the Sky's material has `depthWrite: false` and side BackSide; rendering order — the ocean is opaque and drawn after? It doesn't matter, depth test handles it. The sky box is at distance ~500+, so ocean fragments at closer depth win.

Fog on the Sky? Sky's ShaderMaterial doesn't include fog. Good.

The `scene.fog` also affects the island and boat (MeshStandardMaterial) ✓.

Now, ocean: `ocean.frustumCulled = false` — actually its bounding sphere is computed from the geometry which spans 400x400 but the displacement is small, so culling is fine either way. Keep false for safety.

One more: the ocean plane is single-sided; looking from above ✓.

The island geometry is a plane too; from above, front side up ✓. The island's normals computed after displacement ✓.

The island is 64x64 but the ocean is opaque — the island's underwater portion is covered. But there's a subtlety: the ocean surface is displaced up to ±0.93; near the shore (r≈14), the island height is ~0, and the ocean waves cover it. Fine.

Also: sand at the waterline gets wet-sand color ✓.

Shadow: islandMesh.castShadow = true (large mesh, 16k verts, fine).

The ocean doesn't receive shadows ✓ (ShaderMaterial, and we don't include shadow chunks).

Let me double-check the water shading at the camera: fresnel at grazing → skyRefl dominates far away, giving the horizon blend ✓.

Potential issue: `pow(up, 0.5)` where up = R.y; for a flat-ish normal, R.y is positive. Good.

The specular `pow(ndh, 350.0) * 9.0` — bright sun glitter ✓.

Foam threshold `vHeight / uAmpSum` in [−1, 1]; crest smoothstep(0.45, 0.9) → foam on the top ~30% of crests ✓.

`shoreBand` uses r (world radius) ✓.

Now `detail` ripple could make the normal very bumpy near the camera — amplitude 0.09 * cos; the gradient magnitude contribution max 0.09 per axis. Reasonable.

One thing to verify: in the fragment shader, `cameraPosition` is available. Yes, three's fragment prefix declares `uniform vec3 cameraPosition;`. ✓

The `#include <tonemapping_fragment>` chunk uses `gl_FragColor` — we set it before ✓. And `<colorspace_fragment>` uses `gl_FragColor = linearToOutputTexel( gl_FragColor );` ✓.

One risk: in WebGL2 with three's newer versions, the chunks reference `gl_FragColor` which is still fine because three defines it in the prefix for GLSL1-style; three uses `out vec4` declarations... Actually three's shaders use `gl_FragColor` and the prefix handles WebGL2 compatibility by defining `gl_FragColor` as an out variable? Three r152+ still uses gl_FragColor in chunks; WebGLProgram's prefixFragment in GLSL3 mode? Three only uses GLSL3 for specific features. Standard materials use gl_FragColor and the renderer converts to `pc_fragColor` via `#define gl_FragColor pc_fragColor`? Yes, three's WebGL2 handling defines `out highp vec4 pc_fragColor; #define gl_FragColor pc_fragColor`. So it works. ✓

Now, one thing: the boat's `hullGeometry.rotateY(Math.PI)` after `rotateX(-π/2)`. Let me re-verify the extrude orientation. ExtrudeGeometry creates the shape in XY and extrudes along +Z from 0 to depth. After rotateX(-π/2): (x,y,z) → (x, z, -y). So:
- shape's x (width) → x ✓
- shape's y (length) → z = -shapeY (flipped) 
- extrusion z (height) → y ✓ (0..depth+bevel)

Then rotateY(π): (x,y,z) → (-x, y, -z). So z becomes +shapeY ✓, x flips (symmetric shape) ✓, y unchanged ✓.

So the hull spans y ∈ [-0.1, 0.65] then translate -0.18 → [-0.28, 0.47]. Bow at z = 1.95 ✓. Length 3.85 ✓ (~4 units).

Deck at y=0.48 sits right at the hull top ✓. Cabin from 0.505 to 1.055 ✓. Roof at 1.09 ✓. Mast from 0.46 to 3.66 ✓. Sail 1.0–3.2 ✓.

Boat total height ~3.7. It's fine.

Boat position y = hCenter + 0.25. Hull bottom at -0.28 → world y = h+0.25-0.28 = h-0.03. So the hull bottom sits right at the water surface — slightly submerged. Fine, it looks like it's floating. Maybe use +0.15 so the hull sinks a bit more. Let's use +0.18: hull bottom at h-0.10, waterline cuts 0.1 into the hull. Good.

Hmm, but boat pitch/roll rotate the group around its origin at the waterline, so the hull bottom dips into water on one side — realistic rocking ✓.

Let me set offset 0.18.

Boat drift radius check: sqrt(13.2² + 15.2²) = sqrt(174.24+231.04)=sqrt(405.28)=20.13 <25 ✓. Min: sqrt(10.8²+12.8²)=sqrt(116.64+163.84)=sqrt(280.48)=16.75 — offshore of island waterline (~14) ✓.

Boat at (12, 14): radius 18.4 ✓.

Camera at (35,12,35) — distance to boat ~ sqrt(23²+12²+21²)= sqrt(529+144+441)=sqrt(1114)=33.4 ✓ visible.

Island peak 9-10, at origin, viewed from camera ✓.

Now palms at radius 11.2 → height ~? t=0.7: dome = 9*(1-0.49)^1.35 = 9*(0.51)^1.35 = 9*0.403=3.63, sink = -1.9*0.343=-0.65 → ~2.98 + ridge. So a palm at height ~3 near the shore. Good variety.

Trunk top at groundY + 4.4 → crown heights 7-12 ✓.

Leaf instances at crowns with length 2.7 drooping — crowns are clusters of leaves ✓.

Now the leaf tilt: baseTilt -0.12 to -0.60. The geometry droops -0.42*length = -1.13 at the tip. Combined with tilt -0.6 rad, the tip goes down substantially. With azimuth rotation about Y, the droop direction is per-leaf. Looks fine.

Hmm: leaf tilt rotation about Z rotates the +X direction down. After the Y azimuth rotation, the leaf points outward in its azimuth direction ✓.

Final details: `updateLeaves(0)` initial before first frame sets matrices ✓.

`waveState.time` starts at 0 and increases via dt ✓. `__ocean.time()` returns that ✓. Shader uniform updated each frame ✓.

HeightAt signature `(x, z, t)` ✓.

Now, `__ready` set after first `renderer.render` call ✓.

Let me also double check `renderer.setAnimationLoop` ✓.

One risk: `Math.pow(u, 0.75)` in leaf geometry ✓.

Another possible strict error: `const tmp = new THREE.Color();` then `tmp.copy(sand).lerp(grass, g1)` ✓ returns Color.

`tmp.toArray(colors, i*3)` — replacing with direct assignment ✓.

Also `hash2` etc fine.

`palms[p]` with p loop — fine.

Let me also verify `makeTaperedTube` positions winding gives outward normals; computeVertexNormals uses triangle winding. Indices (a, bIdx, d, a, d, c) — whether normals point outward or inward is uncertain; with MeshStandardMaterial and default FrontSide, inward normals mean the trunk looks inside-out (still renders geometry but shading may be wrong). TubeGeometry uses a similar pattern. Let me check three's TubeGeometry index generation:

```
for ( let j = 1; j <= tubularSegments; j ++ ) {
  for ( let i = 1; i <= radialSegments; i ++ ) {
    const a = ( radialSegments + 1 ) * ( j - 1 ) + ( i - 1 );
    const b = ( radialSegments + 1 ) * j + ( i - 1 );
    const c = ( radialSegments + 1 ) * j + i;
    const d = ( radialSegments + 1 ) * ( j - 1 ) + i;
    indices.push( a, b, d );
    indices.push( b, c, d );
  }
}
```
where vertex i is placed at `vertex.x = -radius * Math.cos( i / radialSegments * PI * 2 )` (note the minus cos) and `vertex.y = radius * Math.sin(...)` in the normal/binormal frame. My layout matches: cos = -cos(ang), sin = sin(ang). And my indices are (a, bIdx, d) and (a, d, c) where a = ring i vertex j, bIdx = ring i vertex j+1, c = ring i+1 vertex j, d = ring i+1 vertex j+1. Comparing: three's (a, b, d) = (ring j-1, v i-1), (ring j, v i-1), (ring j-1, v i) → pattern (currentRing v_j, nextRing v_j, currentRing v_{j+1}). Mine: (a=current v_j, bIdx=current v_{j+1}, d=next v_{j+1}). Different ordering → possibly flipped.

Use three's ordering to be safe:
```
indices.push(a, cNext, b, ...)
```
Let me just define:
- a = i*R + j  (ring i, vertex j)
- b = (i+1)*R + j (ring i+1, vertex j)
- c = (i+1)*R + jn (ring i+1, vertex j+1)
- d = i*R + jn (ring i, vertex j+1)
push (a,b,d) and (b,c,d). This matches three's pattern exactly (with j→ring). ✓ Use that.

Also potential degenerate normals at the tip — fine.

Now `frames.binormals[i]` typed Vector3[] ✓.

Let me finalize the code with these fixes.

Also, `const phi` / `const theta` names — no conflicts.

One more: `skyUniforms['sunPosition'].value.copy(sunDirection)` — value typed any, `.copy` fine ✓ (IUniform value: any).

Let me also think about whether `THREE.IUniform` is exported — yes, `THREE.IUniform` exists in types ✓.

`oceanUniforms['uTime'].value = t;` indexing Record<string, IUniform> ✓.

Final check on shader string interpolation of `WAVE_GLSL` containing backticks? No backticks inside ✓.

Also the GLSL uses `smoothstep` built-in ✓.

Potential precision issue: `p.y` refers to world z ✓.

I think we're good. Let me write out final file carefully.

One more thought on shadows: shadow camera ortho ±62 centered on the light position looking at origin. Since the light is at 130 units along sunDirection, the ortho box is oriented perpendicular to the light direction. Objects within ±62 of the origin along the light-plane axes get covered ✓ island (r 16) and boat (r 20) ✓.

Near/far: 40 to 280 — the light is at distance 130 from origin, scene extends ±~40 in depth along the light axis → near 90, far 170 ✓ within [40,280] ✓.

Also to make shadows work, `renderer.shadowMap.enabled = true` ✓.

Do we need `sun.shadow.autoUpdate`? default true ✓.

Final: write out.

Wait — one more requirement check: "Its meshes cast shadows." Boat meshes castShadow ✓.

"it receives shadows" for island — islandMesh.receiveShadow ✓ (and trunks).

"expose the island (Mesh or Group) as __island" ✓ islandGroup.

"Draw ALL leaves of all palms as ONE InstancedMesh with at least 30 instances" ✓ 54.

Ocean at least 400x400 centered ✓. Segments 256 ✓.

Camera exactly (35,12,35) looking at (0,2,0) ✓.

Sun matching sky's sun direction ✓.

Everything checks out. Write final answer.```ts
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
```