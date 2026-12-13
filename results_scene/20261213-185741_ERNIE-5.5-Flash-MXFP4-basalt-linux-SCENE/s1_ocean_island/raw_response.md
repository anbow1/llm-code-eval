```ts
import * as THREE from 'three';

const TAU = Math.PI * 2;

function clamp01(v: number): number {
  return Math.min(1, Math.max(0, v));
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = clamp01((x - edge0) / (edge1 - edge0));
  return t * t * (3 - 2 * t);
}

function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

function vnoise(x: number, y: number): number {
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

function fbm(x: number, y: number): number {
  let value = 0;
  let amp = 0.5;
  for (let i = 0; i < 4; i++) {
    value += amp * vnoise(x, y);
    x = x * 2.03 + 17.1;
    y = y * 2.01 - 9.2;
    amp *= 0.5;
  }
  return value;
}

let seed = 1234567;
function rand(): number {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
}

interface Wave {
  dx: number;
  dz: number;
  wavelength: number;
  amplitude: number;
  speed: number;
}

function makeWave(dx: number, dz: number, wavelength: number, amplitude: number, speed: number): Wave {
  const len = Math.hypot(dx, dz);
  return { dx: dx / len, dz: dz / len, wavelength, amplitude, speed };
}

const WAVES: Wave[] = [
  makeWave(1.0, 0.35, 34.0, 0.46, 1.05),
  makeWave(-0.55, 1.0, 19.0, 0.29, 1.35),
  makeWave(0.8, -0.7, 11.0, 0.15, 1.75),
  makeWave(-0.2, -1.0, 6.5, 0.07, 2.2),
];

const WAVE_K = WAVES.map((w) => TAU / w.wavelength);

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i];
    h += w.amplitude * Math.sin((w.dx * x + w.dz * z) * WAVE_K[i] + t * w.speed);
  }
  return h;
}

const waveGLSL = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  ${WAVES.map((w, i) => `h += ${w.amplitude.toFixed(6)} * sin(dot(vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}), p) * ${WAVE_K[i].toFixed(8)} + t * ${w.speed.toFixed(6)});`).join('\n  ')}
  return h;
}

vec2 waveGrad(vec2 p, float t) {
  vec2 g = vec2(0.0);
  ${WAVES.map((w, i) => `g += vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}) * ${(w.amplitude * WAVE_K[i]).toFixed(8)} * cos(dot(vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}), p) * ${WAVE_K[i].toFixed(8)} + t * ${w.speed.toFixed(6)});`).join('\n  ')}
  return g;
}
`;

function islandRadius(theta: number): number {
  return 15.4 + 1.5 * Math.sin(theta * 3.0 + 0.7) + 0.9 * Math.sin(theta * 5.0 - 1.1) + 0.45 * Math.sin(theta * 8.0 + 2.3);
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const theta = Math.atan2(z, x);
  const radius = islandRadius(theta);
  const rn = r / radius;

  if (rn < 1.0) {
    const base = 9.2 * Math.pow(1.0 - rn, 1.55);
    const detail = (fbm(x * 0.22 + 5.2, z * 0.22 - 2.7) - 0.5) * 1.9;
    const mask = smoothstep(0.04, 0.55, rn) * (1.0 - smoothstep(0.82, 1.0, rn));
    return base + detail * mask;
  }

  return -Math.pow(rn - 1.0, 1.25) * 5.8 - 0.18;
}

const SAND = new THREE.Color(0xd8bd83);
const WET_SAND = new THREE.Color(0x9b7d50);
const GRASS = new THREE.Color(0x3f7a2e);
const DARK_GRASS = new THREE.Color(0x24501f);
const ROCK = new THREE.Color(0x6b665c);
const ROCK_DARK = new THREE.Color(0x4a4741);

function islandColor(x: number, z: number, y: number): THREE.Color {
  const eps = 0.25;
  const hx = (islandHeight(x + eps, z) - islandHeight(x - eps, z)) / (2 * eps);
  const hz = (islandHeight(x, z + eps) - islandHeight(x, z - eps)) / (2 * eps);
  const slope = Math.hypot(hx, hz);

  let c: THREE.Color;
  if (y < 0.25) {
    c = WET_SAND.clone().lerp(SAND, smoothstep(-0.2, 0.5, y));
  } else if (y < 1.5) {
    c = SAND.clone().lerp(GRASS, smoothstep(0.9, 1.8, y));
  } else if (y < 5.6) {
    const t = smoothstep(1.5, 5.6, y);
    c = GRASS.clone().lerp(DARK_GRASS, t * 0.65);
  } else {
    const t = smoothstep(5.6, 8.8, y);
    c = DARK_GRASS.clone().lerp(ROCK, t);
  }

  if (slope > 1.0 && y > 0.8) {
    const rockMix = clamp01((slope - 1.0) * 0.9) * 0.85;
    c.lerp(ROCK_DARK, rockMix);
  }

  const n = fbm(x * 0.7 + 13.1, z * 0.7 - 4.4);
  c.offsetHSL(0.0, 0.0, (n - 0.5) * 0.07);
  return c;
}

function createIsland(): THREE.Mesh {
  const rings = 72;
  const segments = 160;
  const maxRadius = 24;
  const positions: number[] = [];
  const colors: number[] = [];
  const indices: number[] = [];

  for (let j = 0; j <= rings; j++) {
    const r = (j / rings) * maxRadius;
    for (let i = 0; i <= segments; i++) {
      const theta = (i / segments) * TAU;
      const x = Math.cos(theta) * r;
      const z = Math.sin(theta) * r;
      const y = islandHeight(x, z);
      positions.push(x, y, z);
      const c = islandColor(x, z, y);
      colors.push(c.r, c.g, c.b);
    }
  }

  for (let j = 0; j < rings; j++) {
    for (let i = 0; i < segments; i++) {
      const a = j * (segments + 1) + i;
      const b = a + 1;
      const c = a + (segments + 1);
      const d = c + 1;
      indices.push(a, b, c, b, d, c);
    }
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();

  const material = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.93,
    metalness: 0.0,
  });

  const mesh = new THREE.Mesh(geometry, material);
  mesh.receiveShadow = true;
  mesh.castShadow = true;
  return mesh;
}

function createLeafGeometry(): THREE.BufferGeometry {
  const segments = 8;
  const positions: number[] = [];
  const colors: number[] = [];
  const indices: number[] = [];
  const baseColor = new THREE.Color(0x1f4f1c);
  const tipColor = new THREE.Color(0x6fae3f);

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const x = t * 2.25;
    const y = -0.38 * t * t + 0.1 * Math.sin(t * Math.PI);
    const width = 0.46 * Math.sin(Math.PI * Math.pow(t, 0.72)) * (1.0 - 0.18 * t) + 0.015;
    positions.push(x, y, -width * 0.5, x, y, width * 0.5);
    const c = baseColor.clone().lerp(tipColor, t);
    colors.push(c.r, c.g, c.b, c.r, c.g, c.b);
  }

  for (let i = 0; i < segments; i++) {
    const a = i * 2;
    const b = a + 1;
    const c = a + 2;
    const d = a + 3;
    indices.push(a, c, b, b, c, d);
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

const SUN_DIR = new THREE.Vector3(-0.78, 0.21, -0.42).normalize();
const ZENITH_COLOR = new THREE.Color(0x2b5f9e);
const HORIZON_COLOR = new THREE.Color(0xf2c28d);
const SUN_COLOR = new THREE.Color(0xffd09a);
const FOG_COLOR = new THREE.Color(0xd8c3a6);
const FOG_NEAR = 80;
const FOG_FAR = 360;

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
scene.fog = new THREE.Fog(FOG_COLOR, FOG_NEAR, FOG_FAR);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 2000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

function createSky(): THREE.Mesh {
  const geometry = new THREE.SphereGeometry(900, 32, 16);
  const material = new THREE.ShaderMaterial({
    uniforms: {
      uSunDir: { value: SUN_DIR },
      uZenith: { value: ZENITH_COLOR },
      uHorizon: { value: HORIZON_COLOR },
      uSunColor: { value: SUN_COLOR },
    },
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 uSunDir;
      uniform vec3 uZenith;
      uniform vec3 uHorizon;
      uniform vec3 uSunColor;
      varying vec3 vDir;

      float hash21(vec2 p) {
        p = fract(p * vec2(123.34, 456.21));
        p += dot(p, p + 45.32);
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

      float fbm(vec2 p) {
        float v = 0.0;
        float a = 0.5;
        for (int i = 0; i < 4; i++) {
          v += a * vnoise(p);
          p = p * 2.03 + vec2(17.1, -9.2);
          a *= 0.5;
        }
        return v;
      }

      void main() {
        vec3 dir = normalize(vDir);
        float h = clamp(dir.y, 0.0, 1.0);
        vec3 col = mix(uHorizon, uZenith, pow(h, 0.55));

        float sunDot = max(dot(dir, uSunDir), 0.0);
        col += uSunColor * pow(sunDot, 1800.0) * 6.0;
        col += uSunColor * pow(sunDot, 90.0) * 0.45;
        col += uSunColor * pow(sunDot, 8.0) * 0.10;

        vec2 cuv = dir.xz / max(dir.y + 0.18, 0.08);
        float cloud = fbm(cuv * 1.6 + vec2(3.1, 1.7));
        cloud = smoothstep(0.52, 0.78, cloud) * smoothstep(0.0, 0.12, dir.y) * (1.0 - smoothstep(0.45, 0.8, dir.y));
        col = mix(col, vec3(1.0, 0.86, 0.72), cloud * 0.35);

        col = mix(col, uHorizon, 1.0 - smoothstep(-0.05, 0.08, dir.y));

        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
    side: THREE.BackSide,
    depthWrite: false,
    depthTest: false,
    fog: false,
  });

  const mesh = new THREE.Mesh(geometry, material);
  mesh.frustumCulled = false;
  mesh.renderOrder = -1000;
  return mesh;
}

function createOcean(): { mesh: THREE.Mesh; material: THREE.ShaderMaterial } {
  const geometry = new THREE.PlaneGeometry(600, 600, 256, 256);
  geometry.rotateX(-Math.PI / 2);

  const material = new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0 },
      uSunDir: { value: SUN_DIR },
      uSunColor: { value: SUN_COLOR },
      uDeepColor: { value: new THREE.Color(0x063a52) },
      uShallowColor: { value: new THREE.Color(0x1aa6a0) },
      uZenithColor: { value: ZENITH_COLOR },
      uHorizonColor: { value: HORIZON_COLOR },
      uFogColor: { value: FOG_COLOR },
      uFogNear: { value: FOG_NEAR },
      uFogFar: { value: FOG_FAR },
      uBoatPos: { value: new THREE.Vector3(12, 0, 14) },
    },
    vertexShader: `
      uniform float uTime;
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      varying float vHeight;

      ${waveGLSL}

      void main() {
        vec3 p = position;
        float h = waveHeight(p.xz, uTime);
        p.y += h;

        vec2 g = waveGrad(p.xz, uTime);
        vec4 world = modelMatrix * vec4(p, 1.0);

        vWorldPos = world.xyz;
        vNormal = normalize(vec3(-g.x, 1.0, -g.y));
        vHeight = h;

        gl_Position = projectionMatrix * viewMatrix * world;
      }
    `,
    fragmentShader: `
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
      uniform vec3 uBoatPos;

      varying vec3 vWorldPos;
      varying vec3 vNormal;
      varying float vHeight;

      float hash21(vec2 p) {
        p = fract(p * vec2(123.34, 456.21));
        p += dot(p, p + 45.32);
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

      void main() {
        vec3 n = normalize(vNormal);
        vec3 viewDir = normalize(cameraPosition - vWorldPos);
        float ndv = max(dot(n, viewDir), 0.0);
        float fresnel = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);

        vec3 refl = reflect(-viewDir, n);
        float skyMix = smoothstep(-0.08, 0.65, refl.y);
        vec3 skyCol = mix(uHorizonColor, uZenithColor, skyMix);

        vec3 halfDir = normalize(uSunDir + viewDir);
        float spec = pow(max(dot(n, halfDir), 0.0), 420.0);
        float broad = pow(max(dot(n, halfDir), 0.0), 36.0);

        float heightMix = smoothstep(-0.65, 0.85, vHeight);
        vec3 waterCol = mix(uDeepColor, uShallowColor, heightMix * 0.55);
        waterCol += uSunColor * max(dot(n, uSunDir), 0.0) * 0.035;

        vec3 col = mix(waterCol, skyCol, fresnel);
        col += uSunColor * (spec * 2.8 + broad * 0.10);

        float r = length(vWorldPos.xz);
        float crestFoam = smoothstep(0.52, 0.92, vHeight) * 0.55;
        float shoreFoam = (1.0 - smoothstep(15.2, 18.8, r)) * 0.32;
        float bd = distance(vWorldPos.xz, uBoatPos.xz);
        float wake = (1.0 - smoothstep(0.7, 3.0, bd)) * 0.22;
        float pattern = 0.55 + 0.45 * vnoise(vWorldPos.xz * 1.8 + vec2(uTime * 0.15, -uTime * 0.11));
        float foam = clamp((crestFoam + shoreFoam + wake) * pattern, 0.0, 0.85);
        col = mix(col, vec3(0.86, 0.93, 0.93), foam);

        float fogFactor = smoothstep(uFogNear, uFogFar, distance(cameraPosition, vWorldPos));
        col = mix(col, uFogColor, fogFactor);

        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
    side: THREE.FrontSide,
    fog: false,
  });

  const mesh = new THREE.Mesh(geometry, material);
  mesh.frustumCulled = false;
  return { mesh, material };
}

const sky = createSky();
scene.add(sky);

const ocean = createOcean();
scene.add(ocean.mesh);

const islandMesh = createIsland();
scene.add(islandMesh);

const rockMaterial = new THREE.MeshStandardMaterial({
  color: 0x6c685f,
  roughness: 0.96,
  metalness: 0.0,
});

const rockDefs = [
  { x: -11.5, z: 6.0, s: 0.9 },
  { x: 12.8, z: 2.0, s: 0.7 },
  { x: 1.0, z: -13.0, s: 1.0 },
  { x: -4.0, z: 12.0, s: 0.6 },
];

for (const def of rockDefs) {
  const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(def.s, 0), rockMaterial);
  const y = islandHeight(def.x, def.z);
  rock.position.set(def.x, y + def.s * 0.25, def.z);
  rock.scale.set(1.0, 0.7, 0.9);
  rock.rotation.set(rand() * TAU, rand() * TAU, rand() * TAU);
  rock.castShadow = true;
  rock.receiveShadow = true;
  islandMesh.add(rock);
}

interface LeafInstance {
  position: THREE.Vector3;
  yaw: number;
  droop: number;
  scale: number;
  phase: number;
}

const leafInstances: LeafInstance[] = [];
const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2a,
  roughness: 0.92,
  metalness: 0.0,
});

const palmDefs = [
  { x: -7.2, z: 3.6, lx: 0.9, lz: 0.2, h: 3.2 },
  { x: 4.8, z: -7.0, lx: -0.7, lz: 0.8, h: 3.5 },
  { x: 8.2, z: 4.6, lx: 0.5, lz: -0.9, h: 3.0 },
  { x: -2.8, z: -9.2, lx: 0.8, lz: 0.4, h: 3.6 },
  { x: 10.0, z: -2.4, lx: -0.6, lz: 0.5, h: 3.1 },
  { x: -9.6, z: -2.0, lx: 0.7, lz: -0.3, h: 3.4 },
];

for (const def of palmDefs) {
  const baseY = islandHeight(def.x, def.z);
  const p0 = new THREE.Vector3(def.x, baseY - 0.18, def.z);
  const p1 = new THREE.Vector3(def.x + def.lx * 0.18, baseY + def.h * 0.32, def.z + def.lz * 0.18);
  const p2 = new THREE.Vector3(def.x + def.lx * 0.55, baseY + def.h * 0.68, def.z + def.lz * 0.55);
  const p3 = new THREE.Vector3(def.x + def.lx, baseY + def.h, def.z + def.lz);
  const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);

  const trunkGeometry = new THREE.TubeGeometry(curve, 14, 0.11, 6, false);
  const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  islandMesh.add(trunk);

  for (let j = 0; j < 8; j++) {
    const yaw = (j / 8) * TAU + rand() * 0.45;
    const droop = 0.16 + rand() * 0.42;
    const scale = 0.82 + rand() * 0.34;
    const phase = rand() * TAU;
    leafInstances.push({
      position: new THREE.Vector3(p3.x, p3.y + 0.06, p3.z),
      yaw,
      droop,
      scale,
      phase,
    });
  }
}

const leafGeometry = createLeafGeometry();
const leafMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.78,
  metalness: 0.0,
  side: THREE.DoubleSide,
});

const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafInstances.length);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
islandMesh.add(leaves);

const leafMatrix = new THREE.Matrix4();
const leafQuat = new THREE.Quaternion();
const leafEuler = new THREE.Euler(0, 0, 0, 'YXZ');
const leafScale = new THREE.Vector3();

function updateLeaves(t: number): void {
  for (let i = 0; i < leafInstances.length; i++) {
    const leaf = leafInstances[i];
    const sway = Math.sin(t * 1.35 + leaf.phase) * 0.075 + Math.sin(t * 2.2 + leaf.phase * 1.7) * 0.025;
    const yaw = leaf.yaw + sway * 0.7;
    const droop = leaf.droop + Math.sin(t * 1.7 + leaf.phase * 1.3) * 0.055 + sway * 0.15;

    leafEuler.set(0, yaw, -droop, 'YXZ');
    leafQuat.setFromEuler(leafEuler);
    leafScale.set(leaf.scale, 1.0, leaf.scale);
    leafMatrix.compose(leaf.position, leafQuat, leafScale);
    leaves.setMatrixAt(i, leafMatrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

updateLeaves(0);

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0x4b2a17,
  roughness: 0.48,
  metalness: 0.04,
});
const hullGeometry = new THREE.CapsuleGeometry(0.58, 2.6, 8, 16);
hullGeometry.rotateX(Math.PI / 2);
const hull = new THREE.Mesh(hullGeometry, hullMaterial);
hull.scale.set(1.0, 0.72, 1.0);
hull.position.y = 0.02;
boat.add(hull);

const deck = new THREE.Mesh(
  new THREE.BoxGeometry(1.04, 0.11, 3.0),
  new THREE.MeshStandardMaterial({ color: 0xb98a52, roughness: 0.72 }),
);
deck.position.y = 0.36;
boat.add(deck);

const cabin = new THREE.Mesh(
  new THREE.BoxGeometry(0.74, 0.5, 0.95),
  new THREE.MeshStandardMaterial({ color: 0xf1ead8, roughness: 0.65 }),
);
cabin.position.set(0, 0.64, -0.35);
boat.add(cabin);

const roof = new THREE.Mesh(
  new THREE.BoxGeometry(0.84, 0.08, 1.05),
  new THREE.MeshStandardMaterial({ color: 0x7a3f24, roughness: 0.6 }),
);
roof.position.set(0, 0.93, -0.35);
boat.add(roof);

const windowMaterial = new THREE.MeshStandardMaterial({
  color: 0x17313d,
  roughness: 0.25,
  metalness: 0.1,
});
for (const sx of [-0.38, 0.38]) {
  const win = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.18, 0.38), windowMaterial);
  win.position.set(sx, 0.68, -0.35);
  boat.add(win);
}

const mastMaterial = new THREE.MeshStandardMaterial({ color: 0x6b4a2a, roughness: 0.8 });
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 2.75, 8), mastMaterial);
mast.position.set(0, 1.65, 0.25);
boat.add(mast);

const sailGeometry = new THREE.BufferGeometry();
sailGeometry.setAttribute(
  'position',
  new THREE.Float32BufferAttribute([0.02, 0.18, 0, 0.02, 2.45, 0, 1.55, 0.38, 0], 3),
);
sailGeometry.computeVertexNormals();
const sail = new THREE.Mesh(
  sailGeometry,
  new THREE.MeshStandardMaterial({
    color: 0xf5eedc,
    roughness: 0.86,
    side: THREE.DoubleSide,
  }),
);
sail.position.set(0.03, 0.28, 0.25);
sail.rotation.y = -0.18;
boat.add(sail);

const boomGeometry = new THREE.CylinderGeometry(0.035, 0.035, 1.55, 6);
boomGeometry.rotateZ(Math.PI / 2);
const boom = new THREE.Mesh(boomGeometry, mastMaterial);
boom.position.set(0.78, 0.55, 0.25);
boat.add(boom);

boat.traverse((obj) => {
  if ((obj as THREE.Mesh).isMesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});

boat.position.set(12, 0, 14);
scene.add(boat);

function updateBoat(t: number): void {
  const bx = 12 + Math.sin(t * 0.05) * 0.7;
  const bz = 14 + Math.sin(t * 0.04) * 0.6;
  const heading = 0.45 + Math.sin(t * 0.03) * 0.12;

  const fx = Math.sin(heading);
  const fz = Math.cos(heading);
  const rx = Math.cos(heading);
  const rz = -Math.sin(heading);

  const hCenter = heightAt(bx, bz, t);
  const hFront = heightAt(bx + fx * 1.55, bz + fz * 1.55, t);
  const hBack = heightAt(bx - fx * 1.55, bz - fz * 1.55, t);
  const hRight = heightAt(bx + rx * 0.72, bz + rz * 0.72, t);
  const hLeft = heightAt(bx - rx * 0.72, bz - rz * 0.72, t);

  const pitch = THREE.MathUtils.clamp(-Math.atan2(hFront - hBack, 3.1), -0.35, 0.35);
  const roll = THREE.MathUtils.clamp(Math.atan2(hRight - hLeft, 1.44), -0.35, 0.35);

  boat.position.set(bx, hCenter + 0.32, bz);
  boat.rotation.set(pitch, heading, roll, 'YXZ');

  ocean.material.uniforms.uBoatPos.value.set(bx, 0, bz);
}

const sun = new THREE.DirectionalLight(0xffd2a1, 3.4);
sun.position.copy(SUN_DIR).multiplyScalar(95);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -34;
sun.shadow.camera.right = 34;
sun.shadow.camera.top = 34;
sun.shadow.camera.bottom = -34;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 220;
sun.shadow.bias = -0.00035;
sun.shadow.normalBias = 0.035;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);

const hemisphere = new THREE.HemisphereLight(0xbcd8ff, 0x4a3b26, 0.9);
scene.add(hemisphere);

const fillLight = new THREE.DirectionalLight(0x9fc4ff, 0.55);
fillLight.position.set(35, 22, 35);
scene.add(fillLight);

let oceanTime = 0;
let firstFrame = true;
const clock = new THREE.Clock();

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  oceanTime += dt;

  ocean.material.uniforms.uTime.value = oceanTime;
  updateBoat(oceanTime);
  updateLeaves(oceanTime);

  sky.position.copy(camera.position);

  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});

window.addEventListener('resize', () => {
  const width = window.innerWidth;
  const height = window.innerHeight;
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));
  renderer.setSize(width, height);
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt,
  time: () => oceanTime,
};
(window as any).__boat = boat;
(window as any).__island = islandMesh;
(window as any).__leaves = leaves;
(window as any).__sun = sun;
```