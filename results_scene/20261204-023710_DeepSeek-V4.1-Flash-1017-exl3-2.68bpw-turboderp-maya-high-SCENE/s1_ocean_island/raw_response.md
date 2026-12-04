```ts
import * as THREE from 'three';

// ============================================================================
// Small helpers
// ============================================================================
const clamp01 = (v: number): number => (v < 0 ? 0 : v > 1 ? 1 : v);

function smoothstep(e0: number, e1: number, x: number): number {
  const t = clamp01((x - e0) / (e1 - e0));
  return t * t * (3 - 2 * t);
}

function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
}

function vnoise2(x: number, y: number): number {
  const xi = Math.floor(x);
  const yi = Math.floor(y);
  const xf = x - xi;
  const yf = y - yi;
  const u = xf * xf * (3 - 2 * xf);
  const v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi);
  const b = hash2(xi + 1, yi);
  const c = hash2(xi, yi + 1);
  const d = hash2(xi + 1, yi + 1);
  return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}

function fbm2(x: number, y: number): number {
  let s = 0;
  let amp = 0.5;
  let px = x;
  let py = y;
  for (let i = 0; i < 4; i++) {
    s += amp * vnoise2(px, py);
    px = px * 2.03 + 7.3;
    py = py * 2.03 + 3.1;
    amp *= 0.5;
  }
  return s;
}

// ============================================================================
// Renderer / scene / camera
// ============================================================================
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const FOG_COLOR = new THREE.Color(0xc7e0f2);
scene.background = FOG_COLOR.clone();
scene.fog = new THREE.Fog(FOG_COLOR, 70, 330);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.5, 4000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

// ============================================================================
// Sun light
// ============================================================================
const SUN_DIR = new THREE.Vector3(-0.72, 0.25, -0.62).normalize();

const sun = new THREE.DirectionalLight(0xfff1d4, 3.0);
sun.position.copy(SUN_DIR).multiplyScalar(90);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 260;
sun.shadow.camera.left = -52;
sun.shadow.camera.right = 52;
sun.shadow.camera.top = 52;
sun.shadow.camera.bottom = -52;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.06;
sun.target.position.set(0, 0, 0);
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xa8d8ff, 0x6b6042, 0.75);
scene.add(hemi);
scene.add(new THREE.AmbientLight(0xffffff, 0.12));

// ============================================================================
// Shared GLSL (sky model, noise) used by sky dome and ocean
// ============================================================================
const COMMON_GLSL = /* glsl */ `
float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm2d(vec2 p) {
  float s = 0.0;
  float a = 0.5;
  for (int i = 0; i < 5; i++) {
    s += a * vnoise(p);
    p = p * 2.03 + vec2(5.2, 1.7);
    a *= 0.5;
  }
  return s;
}

vec3 skyColor(vec3 dir, vec3 sunDir) {
  float y = clamp(dir.y, -1.0, 1.0);
  float up = clamp(y, 0.0, 1.0);

  vec3 zenith  = vec3(0.055, 0.175, 0.52);
  vec3 horizon = vec3(0.62, 0.80, 0.94);

  vec3 col = mix(zenith, horizon, pow(1.0 - up, 3.5));

  float cosA = max(dot(dir, sunDir), 0.0);
  // warm haze around the sun
  col += vec3(1.0, 0.60, 0.28) * pow(cosA, 6.0) * 0.45 * (1.0 - up * 0.55);
  // broad glow
  col += vec3(1.0, 0.85, 0.62) * pow(cosA, 90.0) * 1.6;
  // sun disc
  col += vec3(1.0, 0.95, 0.86) * pow(cosA, 900.0) * 14.0;

  // below the horizon the dome fades into a dark band
  col = mix(col, vec3(0.10, 0.17, 0.24), 1.0 - smoothstep(-0.12, 0.0, y));

  return col;
}
`;

// ============================================================================
// Sky dome
// ============================================================================
const skyMat = new THREE.ShaderMaterial({
  uniforms: {
    uSunDir: { value: SUN_DIR.clone() },
    uTime: { value: 0 },
  },
  vertexShader: /* glsl */ `
    varying vec3 vDir;
    void main() {
      vDir = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    varying vec3 vDir;
    uniform vec3 uSunDir;
    uniform float uTime;

    ${COMMON_GLSL}

    void main() {
      vec3 dir = normalize(vDir);
      vec3 col = skyColor(dir, uSunDir);

      // drifting clouds
      float yy = max(dir.y, 0.0);
      vec2 cuv = dir.xz / (yy + 0.15) * 0.8 + vec2(uTime * 0.006, uTime * 0.004);
      float c = fbm2d(cuv * 1.6);
      float cov = smoothstep(0.50, 0.80, c) * smoothstep(0.0, 0.30, dir.y);
      vec3 cloudCol = mix(vec3(0.44, 0.50, 0.58), vec3(1.10, 1.05, 1.00), smoothstep(0.45, 0.85, c));
      col = mix(col, cloudCol, cov * 0.9);

      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  fog: false,
});

const sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 48, 24), skyMat);
sky.frustumCulled = false;
scene.add(sky);

// ============================================================================
// Ocean waves (shared definition between GLSL and JS)
// ============================================================================
interface WaveDef {
  dx: number;
  dz: number;
  k: number;
  amp: number;
  omega: number;
  phase: number;
}

function makeWave(dirX: number, dirZ: number, wavelength: number, amp: number, phase: number): WaveDef {
  const inv = 1 / Math.hypot(dirX, dirZ);
  const k = (Math.PI * 2) / wavelength;
  return {
    dx: dirX * inv,
    dz: dirZ * inv,
    k,
    amp,
    omega: Math.sqrt(9.81 * k),
    phase,
  };
}

const WAVES: WaveDef[] = [
  makeWave(0.95, 0.30, 34.0, 0.50, 0.0),
  makeWave(-0.35, 0.94, 19.0, 0.26, 1.7),
  makeWave(0.75, -0.66, 11.5, 0.13, 4.1),
  makeWave(-0.62, -0.78, 8.0, 0.07, 2.3),
];

function oceanHeight(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i];
    h += w.amp * Math.sin(w.k * (w.dx * x + w.dz * z) - w.omega * t + w.phase);
  }
  return h;
}

const waveA = WAVES.map((w) => new THREE.Vector4(w.dx, w.dz, w.k, w.amp));
const waveB = WAVES.map((w) => new THREE.Vector4(w.omega, w.phase, 0, 0));

// ============================================================================
// Ocean mesh + material
// ============================================================================
const oceanGeo = new THREE.PlaneGeometry(480, 480, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);

const oceanMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uSunDir: { value: SUN_DIR.clone() },
    uSunColor: { value: new THREE.Color(1.0, 0.93, 0.80) },
    uFogColor: { value: FOG_COLOR.clone() },
    uFogNear: { value: 70 },
    uFogFar: { value: 330 },
    uWaveA: { value: waveA },
    uWaveB: { value: waveB },
  },
  vertexShader: /* glsl */ `
    uniform float uTime;
    uniform vec4 uWaveA[4];
    uniform vec4 uWaveB[4];

    varying vec3 vWorldPos;

    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vec2 p = wp.xz;
      float h = 0.0;
      for (int i = 0; i < 4; i++) {
        vec4 a = uWaveA[i];
        vec4 b = uWaveB[i];
        float ph = a.z * dot(a.xy, p) - b.x * uTime + b.y;
        h += a.w * sin(ph);
      }
      wp.y += h;
      vWorldPos = wp.xyz;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: /* glsl */ `
    uniform float uTime;
    uniform vec3 uSunDir;
    uniform vec3 uSunColor;
    uniform vec3 uFogColor;
    uniform float uFogNear;
    uniform float uFogFar;
    uniform vec4 uWaveA[4];
    uniform vec4 uWaveB[4];

    varying vec3 vWorldPos;

    ${COMMON_GLSL}

    void main() {
      vec2 p = vWorldPos.xz;

      // --- analytic waves: height + gradient -------------------------------
      float h = 0.0;
      vec2 grad = vec2(0.0);
      for (int i = 0; i < 4; i++) {
        vec4 a = uWaveA[i];
        vec4 b = uWaveB[i];
        float ph = a.z * dot(a.xy, p) - b.x * uTime + b.y;
        h += a.w * sin(ph);
        grad += a.w * a.z * cos(ph) * a.xy;
      }

      vec3 N = normalize(vec3(-grad.x, 1.0, -grad.y));
      vec3 V = normalize(cameraPosition - vWorldPos);
      float ndv = clamp(dot(N, V), 0.0, 1.0);

      // --- fresnel ----------------------------------------------------------
      float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);

      vec3 R = reflect(-V, N);
      vec3 skyRef = skyColor(R, uSunDir);

      // --- water body colour ------------------------------------------------
      vec3 deep = vec3(0.004, 0.042, 0.085);
      vec3 shallow = vec3(0.020, 0.30, 0.36);
      vec3 body = mix(deep, shallow, clamp(0.32 + h * 0.62, 0.0, 1.0));

      vec3 col = mix(body, skyRef, fres);

      // --- sun highlight ----------------------------------------------------
      vec3 Hv = normalize(uSunDir + V);
      float ndh = max(dot(N, Hv), 0.0);
      col += uSunColor * (pow(ndh, 400.0) * 9.0 + pow(ndh, 60.0) * 0.35);

      // --- light scattering through crests ----------------------------------
      float sss = max(dot(N, uSunDir), 0.0) * smoothstep(0.15, 0.85, h);
      col += vec3(0.05, 0.28, 0.24) * sss * 0.55;

      // --- foam -------------------------------------------------------------
      float crest = smoothstep(0.40, 0.86, h);
      float r = length(p);
      float shore = 1.0 - smoothstep(15.0, 28.0, r);
      float rings = 0.5 + 0.5 * sin(r * 1.7 - uTime * 2.1 + h * 4.0);
      float foamMask = clamp(crest * 0.55 + shore * shore * rings * 0.75, 0.0, 1.0);
      float fn = fbm2d(p * 0.55 + vec2(uTime * 0.12, -uTime * 0.09));
      foamMask *= smoothstep(0.18, 0.62, fn);
      vec3 foamCol = vec3(0.80, 0.90, 0.94);
      col = mix(col, foamCol, clamp(foamMask, 0.0, 1.0) * 0.9);

      // --- fog --------------------------------------------------------------
      float dist = distance(vWorldPos, cameraPosition);
      col = mix(col, uFogColor, smoothstep(uFogNear, uFogFar, dist));

      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
});

const ocean = new THREE.Mesh(oceanGeo, oceanMat);
ocean.frustumCulled = false;
scene.add(ocean);

// ============================================================================
// Island terrain
// ============================================================================
const SHORE_R = 15.0;
const ISLAND_PEAK = 9.5;

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  let base: number;
  if (r <= SHORE_R) {
    const t = r / SHORE_R;
    base = ISLAND_PEAK * Math.pow(1 - t * t, 1.25);
  } else {
    base = -2.0 * Math.min(1, (r - SHORE_R) / 7.0);
  }
  const mask = Math.pow(Math.max(0, 1 - r / SHORE_R), 1.5);
  const n = (fbm2(x * 0.12 + 11.3, z * 0.12 - 4.7) - 0.5) * 2.0;
  return base + n * 2.6 * mask;
}

const islandGeo = new THREE.PlaneGeometry(44, 44, 132, 132);
islandGeo.rotateX(-Math.PI / 2);

const sandCol = new THREE.Color(0xd9c793);
const wetSandCol = new THREE.Color(0x8f7f5c);
const grassCol = new THREE.Color(0x4e7f2c);
const darkGrassCol = new THREE.Color(0x2c5a1c);
const rockCol = new THREE.Color(0x6f6a5e);

{
  const pos = islandGeo.getAttribute('position') as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const tmp = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    const y = islandHeight(x, z);
    pos.setY(i, y);

    const e = 0.5;
    const hx = islandHeight(x + e, z) - islandHeight(x - e, z);
    const hz = islandHeight(x, z + e) - islandHeight(x, z - e);
    const slope = Math.hypot(hx, hz) / (2 * e);

    const grassMix = smoothstep(0.7, 2.6, y);
    const rockMix = smoothstep(5.5, 8.5, y);
    const slopeMix = smoothstep(0.45, 1.10, slope);

    tmp.copy(sandCol).lerp(grassCol, grassMix);
    const varNoise = fbm2(x * 0.35 + 3.1, z * 0.35 - 8.4);
    tmp.lerp(darkGrassCol, grassMix * varNoise * 0.55);
    tmp.lerp(rockCol, Math.max(rockMix, slopeMix * 0.85));
    tmp.lerp(wetSandCol, (1 - smoothstep(-0.6, 0.4, y)) * 0.75);

    colors[i * 3 + 0] = tmp.r;
    colors[i * 3 + 1] = tmp.g;
    colors[i * 3 + 2] = tmp.b;
  }
  pos.needsUpdate = true;
  islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  islandGeo.computeVertexNormals();
}

const islandMat = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.94,
  metalness: 0.0,
});

const islandMesh = new THREE.Mesh(islandGeo, islandMat);
islandMesh.castShadow = true;
islandMesh.receiveShadow = true;
scene.add(islandMesh);

// ============================================================================
// Palm trees + instanced leaves
// ============================================================================
interface PalmDef {
  angle: number;
  radius: number;
  height: number;
  leanX: number;
  leanZ: number;
}

const PALMS: PalmDef[] = [
  { angle: 0.35, radius: 6.5, height: 6.2, leanX: 0.9, leanZ: 0.4 },
  { angle: 1.55, radius: 9.8, height: 5.4, leanX: -0.5, leanZ: 0.9 },
  { angle: 2.60, radius: 11.6, height: 5.9, leanX: -1.0, leanZ: -0.3 },
  { angle: 3.70, radius: 7.4, height: 6.6, leanX: 0.3, leanZ: -1.1 },
  { angle: 4.65, radius: 12.2, height: 5.1, leanX: 1.1, leanZ: 0.6 },
  { angle: 5.55, radius: 4.9, height: 6.9, leanX: -0.4, leanZ: -0.8 },
];

const trunkMat = new THREE.MeshStandardMaterial({ color: 0x7a5a35, roughness: 0.95 });

interface LeafInstance {
  base: THREE.Vector3;
  yaw: number;
  tilt: number;
  phase: number;
  scale: number;
}

const leafData: LeafInstance[] = [];
const crownPoints: THREE.Vector3[] = [];

for (let i = 0; i < PALMS.length; i++) {
  const palm = PALMS[i];
  const bx = Math.cos(palm.angle) * palm.radius;
  const bz = Math.sin(palm.angle) * palm.radius;
  const by = islandHeight(bx, bz) - 0.25;

  const base = new THREE.Vector3(bx, by, bz);
  const top = new THREE.Vector3(bx + palm.leanX, by + palm.height, bz + palm.leanZ);
  const p1 = new THREE.Vector3(bx + palm.leanX * 0.12, by + palm.height * 0.35, bz + palm.leanZ * 0.12);
  const p2 = new THREE.Vector3(bx + palm.leanX * 0.48, by + palm.height * 0.72, bz + palm.leanZ * 0.48);

  const curve = new THREE.CatmullRomCurve3([base, p1, p2, top]);
  const trunkGeo = new THREE.TubeGeometry(curve, 14, 0.16, 7, false);
  const trunk = new THREE.Mesh(trunkGeo, trunkMat);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);

  crownPoints.push(top.clone());

  const fronds = 8;
  for (let f = 0; f < fronds; f++) {
    const yaw = (f / fronds) * Math.PI * 2 + palm.angle * 1.7 + (hash2(i * 3.1 + f, f * 2.7) - 0.5) * 0.5;
    leafData.push({
      base: top.clone(),
      yaw,
      tilt: 0.22 + hash2(f * 1.7 + i, i * 0.9) * 0.35,
      phase: hash2(i * 5.3, f * 7.1) * Math.PI * 2,
      scale: 0.85 + hash2(f * 2.3 + 1.0, i * 4.4) * 0.35,
    });
  }
}

function makeLeafGeometry(): THREE.BufferGeometry {
  const g = new THREE.PlaneGeometry(2.6, 0.55, 12, 1);
  const pos = g.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const t = (x + 1.3) / 2.6;
    const taper = 1.0 - 0.85 * t;
    const droop = t * t * 1.15;
    pos.setXYZ(i, x, y * taper - droop, 0);
  }
  pos.needsUpdate = true;
  g.translate(1.3, 0, 0);
  g.computeVertexNormals();
  return g;
}

const leafGeo = makeLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({
  color: 0x2f6b1f,
  roughness: 0.82,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const leafMesh = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);
leafMesh.castShadow = true;
leafMesh.frustumCulled = false;
scene.add(leafMesh);

const _m4 = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _e = new THREE.Euler();
const _sv = new THREE.Vector3();

function updateLeaves(t: number): void {
  for (let i = 0; i < leafData.length; i++) {
    const l = leafData[i];
    const sway = Math.sin(t * 1.65 + l.phase) * 0.10 + Math.sin(t * 3.3 + l.phase * 1.7) * 0.045;
    _e.set(0, l.yaw + sway * 1.1, l.tilt + sway * 0.8, 'YXZ');
    _q.setFromEuler(_e);
    _sv.set(l.scale, l.scale, l.scale);
    _m4.compose(l.base, _q, _sv);
    leafMesh.setMatrixAt(i, _m4);
  }
  leafMesh.instanceMatrix.needsUpdate = true;
}

updateLeaves(0);

// ============================================================================
// Boat
// ============================================================================
function buildHullGeometry(): THREE.BufferGeometry {
  const cols = 26;
  const rows = 10;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= cols; i++) {
    const u = -1 + (2 * i) / cols;
    const halfW = 0.78 * Math.sqrt(Math.max(0, 1 - u * u)) + 0.02;
    const sheer = 0.36 + 0.30 * u * u;
    const draft = 0.88 * (1 - 0.30 * u * u);
    for (let j = 0; j <= rows; j++) {
      const th = (Math.PI * j) / rows;
      const x = halfW * Math.cos(th);
      const y = sheer - draft * Math.sin(th);
      const z = u * 2.0;
      positions.push(x, y, z);
    }
  }

  const stride = rows + 1;
  for (let i = 0; i < cols; i++) {
    for (let j = 0; j < rows; j++) {
      const a = i * stride + j;
      const b = a + 1;
      const c = a + stride;
      const d = c + 1;
      indices.push(a, d, b, a, c, d);
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

function buildDeckGeometry(): THREE.BufferGeometry {
  const cols = 26;
  const across = 6;
  const deckY = 0.12;
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= cols; i++) {
    const u = -1 + (2 * i) / cols;
    const halfW = 0.78 * Math.sqrt(Math.max(0, 1 - u * u)) + 0.02;
    for (let k = 0; k <= across; k++) {
      const s = -1 + (2 * k) / across;
      positions.push(halfW * s * 0.93, deckY, u * 1.94);
    }
  }

  const stride = across + 1;
  for (let i = 0; i < cols; i++) {
    for (let k = 0; k < across; k++) {
      const a = i * stride + k;
      const b = a + 1;
      const c = a + stride;
      const d = c + 1;
      indices.push(a, d, b, a, c, d);
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

function buildSailGeometry(): THREE.BufferGeometry {
  const g = new THREE.PlaneGeometry(1.7, 2.2, 12, 12);
  const pos = g.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const tx = (x + 0.85) / 1.7;
    const ty = (y + 1.1) / 2.2;
    const bulge = Math.sin(Math.PI * tx) * Math.sin(Math.PI * (0.15 + ty * 0.85)) * 0.42;
    pos.setZ(i, pos.getZ(i) + bulge);
  }
  pos.needsUpdate = true;
  g.computeVertexNormals();
  return g;
}

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';

const hullMat = new THREE.MeshStandardMaterial({ color: 0xe9e5d9, roughness: 0.55, metalness: 0.06 });
const woodMat = new THREE.MeshStandardMaterial({ color: 0x8a6136, roughness: 0.85 });
const sailMat = new THREE.MeshStandardMaterial({
  color: 0xf7f3e6,
  roughness: 0.9,
  metalness: 0.0,
  side: THREE.DoubleSide,
});
const cabinMat = new THREE.MeshStandardMaterial({ color: 0xf2eee2, roughness: 0.6 });

const hull = new THREE.Mesh(buildHullGeometry(), hullMat);
boat.add(hull);

const deck = new THREE.Mesh(buildDeckGeometry(), woodMat);
boat.add(deck);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.5, 1.35), cabinMat);
cabin.position.set(0, 0.4, -0.35);
boat.add(cabin);

const cabinRoof = new THREE.Mesh(new THREE.BoxGeometry(1.25, 0.08, 1.5), woodMat);
cabinRoof.position.set(0, 0.68, -0.35);
boat.add(cabinRoof);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.07, 3.4, 8), woodMat);
mast.position.set(0, 1.85, 0.5);
boat.add(mast);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.8, 6), woodMat);
boom.rotation.x = Math.PI / 2;
boom.position.set(0, 1.22, -0.4);
boat.add(boom);

const sail = new THREE.Mesh(buildSailGeometry(), sailMat);
sail.rotation.y = Math.PI / 2;
sail.position.set(0, 2.32, -0.35);
boat.add(sail);

boat.traverse((obj: THREE.Object3D) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});

scene.add(boat);

const BOAT_HEADING = -0.74;
const BOAT_FWD = new THREE.Vector3(Math.sin(BOAT_HEADING), 0, Math.cos(BOAT_HEADING));
const BOAT_RIGHT = new THREE.Vector3(Math.cos(BOAT_HEADING), 0, -Math.sin(BOAT_HEADING));

function updateBoat(t: number): void {
  const x = 12 + (1 - Math.cos(0.08 * t));
  const z = 14;

  const hF = oceanHeight(x + BOAT_FWD.x * 1.6, z + BOAT_FWD.z * 1.6, t);
  const hB = oceanHeight(x - BOAT_FWD.x * 1.6, z - BOAT_FWD.z * 1.6, t);
  const hR = oceanHeight(x + BOAT_RIGHT.x * 0.8, z + BOAT_RIGHT.z * 0.8, t);
  const hL = oceanHeight(x - BOAT_RIGHT.x * 0.8, z - BOAT_RIGHT.z * 0.8, t);
  const hC = oceanHeight(x, z, t);

  boat.position.set(x, hC + 0.15, z);
  boat.rotation.set(
    -Math.atan2(hF - hB, 3.2),
    BOAT_HEADING,
    Math.atan2(hR - hL, 1.6),
    'YXZ'
  );
}

// ============================================================================
// Exports for testing
// ============================================================================
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sun = sun;
(window as any).__boat = boat;
(window as any).__island = islandMesh;
(window as any).__leaves = leafMesh;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => oceanHeight(x, z, t),
  time: (): number => waveTime,
};

// ============================================================================
// Animation loop
// ============================================================================
let waveTime = 0;
let lastMs = -1;
let readySet = false;

renderer.setAnimationLoop((nowMs: number) => {
  const dt = lastMs < 0 ? 1 / 60 : Math.min(0.05, (nowMs - lastMs) / 1000);
  lastMs = nowMs;
  waveTime += dt;

  oceanMat.uniforms.uTime.value = waveTime;
  skyMat.uniforms.uTime.value = waveTime;
  sky.position.copy(camera.position);

  updateBoat(waveTime);
  updateLeaves(waveTime);

  renderer.render(scene, camera);

  if (!readySet) {
    readySet = true;
    (window as any).__ready = true;
  }
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```