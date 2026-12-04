```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

/* =========================================================================
   Deterministic noise helpers
   ========================================================================= */

function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

function valueNoise(x: number, y: number): number {
  const ix = Math.floor(x);
  const iy = Math.floor(y);
  const fx = x - ix;
  const fy = y - iy;
  const ux = fx * fx * (3 - 2 * fx);
  const uy = fy * fy * (3 - 2 * fy);
  const a = hash2(ix, iy);
  const b = hash2(ix + 1, iy);
  const c = hash2(ix, iy + 1);
  const d = hash2(ix + 1, iy + 1);
  return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy;
}

function fbm(x: number, y: number): number {
  let v = 0;
  let amp = 0.5;
  let f = 1;
  for (let i = 0; i < 4; i++) {
    v += amp * valueNoise(x * f, y * f);
    f *= 2.03;
    amp *= 0.5;
  }
  return v;
}

function sstep(a: number, b: number, x: number): number {
  const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
}

/* =========================================================================
   Ocean waves — single source of truth for shader + JS
   ========================================================================= */

interface Wave {
  dx: number;
  dz: number;
  amp: number;
  k: number;
  omega: number;
  q: number;
}

function makeWave(dx: number, dz: number, amp: number, len: number, q: number): Wave {
  const l = Math.hypot(dx, dz);
  const k = (Math.PI * 2) / len;
  return { dx: dx / l, dz: dz / l, amp, k, omega: Math.sqrt(9.81 * k), q };
}

const WAVES: Wave[] = [
  makeWave(1.0, 0.35, 0.45, 34.0, 0.55),
  makeWave(-0.7, 1.0, 0.26, 21.0, 0.6),
  makeWave(0.25, -1.0, 0.15, 12.5, 0.65),
  makeWave(-1.0, -0.45, 0.07, 7.0, 0.7),
];

function heightAt(x: number, z: number, t: number): number {
  let y = 0;
  for (const w of WAVES) {
    y += w.amp * Math.sin(w.k * (w.dx * x + w.dz * z) - w.omega * t);
  }
  return y;
}

function waveChunkGLSL(): string {
  return WAVES.map(
    (w) => `{
      float th = ${w.k.toFixed(6)} * (${w.dx.toFixed(6)} * p.x + ${w.dz.toFixed(6)} * p.y) - ${w.omega.toFixed(6)} * uTime;
      float cs = cos(th);
      float sn = sin(th);
      disp.x += ${(w.q * w.amp * w.dx).toFixed(6)} * cs;
      disp.z += ${(w.q * w.amp * w.dz).toFixed(6)} * cs;
      disp.y += ${w.amp.toFixed(6)} * sn;
      nrm.x -= ${(w.dx * w.k * w.amp).toFixed(6)} * cs;
      nrm.z -= ${(w.dz * w.k * w.amp).toFixed(6)} * cs;
      nrm.y -= ${(w.q * w.k * w.amp).toFixed(6)} * sn;
    }`
  ).join('\n');
}

/* =========================================================================
   Island terrain height (used by mesh, colors and palm placement)
   ========================================================================= */

function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  const t = d / 16.5;
  let f = Math.max(0, 1 - t * t);
  f *= f;
  const skirt = sstep(16, 31, d) * 5.5;
  if (f <= 0.0001) return -skirt;
  const n = fbm(x * 0.06 + 13.1, z * 0.06 + 7.7);
  let h = 11 * f * (0.5 + 0.85 * n);
  h += f * (fbm(x * 0.22 + 3.3, z * 0.22 + 8.8) - 0.5) * 1.8;
  return h - skirt;
}

/* =========================================================================
   Renderer / scene / camera
   ========================================================================= */

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.65;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xc7dcec);
scene.fog = new THREE.Fog(0xc7dcec, 50, 300);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 2500);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

/* =========================================================================
   Sun, sky, environment, fill light
   ========================================================================= */

const sunDir = new THREE.Vector3(-0.42, 0.46, -0.78).normalize();

const sun = new THREE.DirectionalLight(0xffdcae, 3.2);
sun.position.copy(sunDir).multiplyScalar(150);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50;
sun.shadow.camera.right = 50;
sun.shadow.camera.top = 50;
sun.shadow.camera.bottom = -50;
sun.shadow.camera.near = 40;
sun.shadow.camera.far = 300;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.4;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbdd8ea, 0x39544a, 0.7);
scene.add(hemi);

const sky = new Sky();
sky.scale.setScalar(10000);
const skyMat = sky.material as THREE.ShaderMaterial;
skyMat.uniforms['turbidity'].value = 6;
skyMat.uniforms['rayleigh'].value = 2.2;
skyMat.uniforms['mieCoefficient'].value = 0.006;
skyMat.uniforms['mieDirectionalG'].value = 0.85;
(skyMat.uniforms['sunPosition'].value as THREE.Vector3).copy(sunDir).multiplyScalar(1000);
scene.add(sky);

function createEnvironment(): THREE.Texture {
  const envScene = new THREE.Scene();
  const geo = new THREE.SphereGeometry(60, 32, 16);
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      uSunDir: { value: sunDir.clone() },
      uHorizon: { value: new THREE.Color(0xd8e8f4) },
      uZenith: { value: new THREE.Color(0x2e66b4) },
      uSea: { value: new THREE.Color(0x33525e) },
      uSun: { value: new THREE.Color(0xffd9a8) },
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
      uniform vec3 uHorizon;
      uniform vec3 uZenith;
      uniform vec3 uSea;
      uniform vec3 uSun;
      varying vec3 vDir;
      void main() {
        vec3 c;
        if (vDir.y >= 0.0) {
          c = mix(uHorizon, uZenith, pow(clamp(vDir.y, 0.0, 1.0), 0.55));
        } else {
          c = mix(uHorizon, uSea, pow(clamp(-vDir.y, 0.0, 1.0), 0.6));
        }
        float sd = clamp(dot(vDir, uSunDir), 0.0, 1.0);
        c += uSun * (pow(sd, 300.0) * 3.0 + pow(sd, 14.0) * 0.3);
        gl_FragColor = vec4(c, 1.0);
      }
    `,
  });
  const mesh = new THREE.Mesh(geo, mat);
  envScene.add(mesh);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const rt = pmrem.fromScene(envScene, 0.05);
  pmrem.dispose();
  geo.dispose();
  mat.dispose();
  return rt.texture;
}

scene.environment = createEnvironment();

/* =========================================================================
   Ocean (Gerstner waves in a ShaderMaterial)
   ========================================================================= */

const waterUniforms: Record<string, THREE.IUniform> = {
  uTime: { value: 0 },
  uSunDir: { value: sunDir.clone() },
  uSunColor: { value: new THREE.Color(0xffd9a8) },
  uDeepColor: { value: new THREE.Color(0x084657) },
  uShallowColor: { value: new THREE.Color(0x1fb3a6) },
  uHorizonColor: { value: new THREE.Color(0xd8e8f4) },
  uZenithColor: { value: new THREE.Color(0x2e66b4) },
  uFogColor: { value: new THREE.Color(0xc7dcec) },
  uFogNear: { value: 50 },
  uFogFar: { value: 300 },
};

const waterVertexShader = `
  uniform float uTime;
  varying vec3 vWorldPos;
  varying vec3 vNormalW;
  varying float vCrest;

  void main() {
    vec3 pos = position;
    vec2 p = pos.xz;
    vec3 disp = vec3(0.0);
    vec3 nrm = vec3(0.0, 1.0, 0.0);
    ${waveChunkGLSL()}
    pos += disp;
    vCrest = disp.y;
    vNormalW = normalize(nrm);
    vec4 wp = modelMatrix * vec4(pos, 1.0);
    vWorldPos = wp.xyz;
    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;

const waterFragmentShader = `
  uniform vec3 uSunDir;
  uniform vec3 uSunColor;
  uniform vec3 uDeepColor;
  uniform vec3 uShallowColor;
  uniform vec3 uHorizonColor;
  uniform vec3 uZenithColor;
  uniform vec3 uFogColor;
  uniform float uFogNear;
  uniform float uFogFar;
  uniform float uTime;

  varying vec3 vWorldPos;
  varying vec3 vNormalW;
  varying float vCrest;

  float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }
  float vnoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
  }
  float fbm3(vec2 p) {
    float v = 0.0;
    float a = 0.55;
    for (int i = 0; i < 3; i++) {
      v += a * vnoise(p);
      p = p * 2.17 + 11.3;
      a *= 0.5;
    }
    return v;
  }
  vec3 skyRefl(vec3 r) {
    vec3 c = mix(uHorizonColor, uZenithColor, pow(clamp(r.y, 0.0, 1.0), 0.55));
    float sd = clamp(dot(r, uSunDir), 0.0, 1.0);
    c += uSunColor * (pow(sd, 700.0) * 1.6 + pow(sd, 18.0) * 0.16);
    return c;
  }

  void main() {
    vec3 N = normalize(vNormalW);
    vec2 rp = vWorldPos.xz;
    float rx = sin(rp.x * 3.7 + uTime * 1.9) + 0.6 * sin(rp.x * 7.1 - rp.y * 2.3 + uTime * 2.7);
    float rz = cos(rp.y * 3.3 - uTime * 1.6) + 0.6 * sin(rp.y * 6.7 + rp.x * 2.1 - uTime * 2.3);
    N = normalize(N + vec3(rx * 0.03, 0.0, rz * 0.03));

    vec3 toCam = cameraPosition - vWorldPos;
    float dist = length(toCam);
    vec3 V = toCam / dist;

    float fres = pow(1.0 - max(dot(N, V), 0.0), 5.0);
    fres = clamp(0.02 + 0.98 * fres, 0.0, 1.0);

    float dC = length(vWorldPos.xz);
    float shore = 1.0 - smoothstep(13.5, 26.0, dC);
    vec3 waterCol = mix(uDeepColor, uShallowColor, clamp(shore * 0.9 + smoothstep(-0.3, 0.8, vCrest) * 0.2, 0.0, 1.0));

    float sss = pow(max(dot(V, -uSunDir), 0.0), 3.0) * smoothstep(0.05, 0.85, vCrest);
    waterCol += uShallowColor * sss * 0.4;

    vec3 R = reflect(-V, N);
    vec3 col = mix(waterCol, skyRefl(R), fres);

    vec3 H = normalize(V + uSunDir);
    float ndh = max(dot(N, H), 0.0);
    float spec = pow(ndh, 340.0) * 2.4 + pow(ndh, 42.0) * 0.2;

    float foamN = fbm3(rp * 0.38 + vec2(uTime * 0.22, -uTime * 0.16));
    float ang = atan(vWorldPos.z, vWorldPos.x);
    float band = (1.0 - smoothstep(16.5, 20.5, dC)) * smoothstep(11.5, 15.0, dC);
    float shoreFoam = band * (0.35 + 0.85 * foamN) * (0.62 + 0.38 * sin(dC * 2.3 - uTime * 1.4 + ang * 5.0 + foamN * 5.0));
    float slopeFoam = smoothstep(0.025, 0.09, 1.0 - vNormalW.y);
    float crestFoam = smoothstep(0.45, 0.88, vCrest) * (0.3 + 0.7 * slopeFoam) * (0.35 + 0.65 * foamN);
    float foam = clamp(shoreFoam * 0.9 + crestFoam, 0.0, 1.0);

    spec *= 1.0 - foam * 0.85;
    col += uSunColor * spec;

    vec3 foamCol = vec3(0.88, 0.93, 0.96) * (0.7 + 0.3 * foamN);
    col = mix(col, foamCol, foam * 0.9);

    float fogF = smoothstep(uFogNear, uFogFar, dist);
    col = mix(col, uFogColor, fogF);

    gl_FragColor = vec4(col, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

const oceanGeo = new THREE.PlaneGeometry(600, 600, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);
const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: waterVertexShader,
  fragmentShader: waterFragmentShader,
});
const ocean = new THREE.Mesh(oceanGeo, waterMat);
scene.add(ocean);

/* =========================================================================
   Island
   ========================================================================= */

const islandGeo = new THREE.PlaneGeometry(170, 170, 150, 150);
islandGeo.rotateX(-Math.PI / 2);
{
  const pos = islandGeo.getAttribute('position') as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const cSand = new THREE.Color(0xecdcae);
  const cWet = new THREE.Color(0xc4ab7d);
  const cGrassA = new THREE.Color(0x2e7d33);
  const cGrassB = new THREE.Color(0x86a83e);
  const cRock = new THREE.Color(0x8b8177);
  const grass = new THREE.Color();
  const col = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    const h = islandHeight(x, z);
    pos.setY(i, h);
    const e = 0.7;
    const gx = (islandHeight(x + e, z) - islandHeight(x - e, z)) / (2 * e);
    const gz = (islandHeight(x, z + e) - islandHeight(x, z - e)) / (2 * e);
    const slope = Math.hypot(gx, gz);
    const nv = fbm(x * 0.33 + 5.1, z * 0.33 + 9.4);
    grass.copy(cGrassA).lerp(cGrassB, nv);
    if (h < 0.02) {
      col.copy(cWet).lerp(cSand, sstep(-2.5, 0.02, h) * 0.5);
    } else {
      col.copy(cSand).lerp(grass, sstep(0.45 + nv * 0.8, 2.1 + nv * 0.8, h));
    }
    col.lerp(cRock, sstep(0.55, 1.15, slope) * sstep(0.4, 2.2, h) * 0.85);
    const v = 0.9 + 0.2 * hash2(x * 3.1 + 7.7, z * 3.1 + 1.3);
    colors[i * 3] = col.r * v;
    colors[i * 3 + 1] = col.g * v;
    colors[i * 3 + 2] = col.b * v;
  }
  pos.needsUpdate = true;
  islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  islandGeo.computeVertexNormals();
}
const islandMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.96, metalness: 0 });
islandMat.envMapIntensity = 0.35;
const island = new THREE.Mesh(islandGeo, islandMat);
island.castShadow = true;
island.receiveShadow = true;
scene.add(island);

/* =========================================================================
   Palm trees + one InstancedMesh for ALL leaves (wind-swayed)
   ========================================================================= */

interface LeafData {
  pos: THREE.Vector3;
  quat: THREE.Quaternion;
  amp: number;
  freq: number;
  phase: number;
  scale: number;
}

function taperedTube(curve: THREE.CatmullRomCurve3, radius: number, tubular: number, radial: number): THREE.TubeGeometry {
  const geo = new THREE.TubeGeometry(curve, tubular, radius, radial, false);
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  const center = new THREE.Vector3();
  const v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    const ring = Math.floor(i / (radial + 1));
    const t = ring / tubular;
    curve.getPointAt(t, center);
    v.fromBufferAttribute(pos, i).sub(center);
    const s = 1.15 - 0.55 * t;
    v.multiplyScalar(s);
    pos.setXYZ(i, center.x + v.x, center.y + v.y, center.z + v.z);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

function makeLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.62, 2.7, 3, 14);
  geo.translate(0, 1.35, 0);
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const t = THREE.MathUtils.clamp(y / 2.7, 0, 1);
    const width = Math.pow(1 - t, 0.7) * (0.3 + 0.7 * Math.min(1, t * 5 + 0.15));
    const nx = x * width;
    const nz = 1.05 * t * t - 0.5 * t * t * t * t - 0.32 * Math.abs(nx);
    pos.setXYZ(i, nx, y, nz);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

const palmGroup = new THREE.Group();
scene.add(palmGroup);

const trunkMat = new THREE.MeshStandardMaterial({ color: 0x8a6a45, roughness: 1.0 });
trunkMat.envMapIntensity = 0.4;
const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, metalness: 0, side: THREE.DoubleSide });
leafMat.envMapIntensity = 0.45;

const LEAVES_PER_PALM = 7;
const palmSpots: Array<[number, number]> = [
  [6.5, 4.5],
  [-7.5, 5.5],
  [3.5, -8.0],
  [-6.0, -6.0],
  [9.5, -3.0],
  [-1.5, 9.0],
  [0.5, -9.5],
];
const crowns: THREE.Vector3[] = [];

function buildPalm(px: number, pz: number, seed: number): void {
  const r1 = hash2(seed * 12.9 + 1.7, seed * 7.3 + 4.2);
  const r2 = hash2(seed * 5.1 + 9.3, seed * 2.7 + 6.6);
  const gy = islandHeight(px, pz);
  const base = new THREE.Vector3(px, gy - 0.3, pz);
  const dl = Math.hypot(px, pz);
  const ox = dl > 0.5 ? px / dl : 1;
  const oz = dl > 0.5 ? pz / dl : 0;
  const h = 3.2 + r1 * 1.7;
  const lean = 0.7 + r2 * 1.4;
  const up = new THREE.Vector3(0, 1, 0);
  const lv = new THREE.Vector3(ox, 0, oz).multiplyScalar(lean);
  const p0 = base.clone();
  const p1 = base.clone().addScaledVector(up, h * 0.38).addScaledVector(lv, 0.16);
  const p2 = base.clone().addScaledVector(up, h * 0.74).addScaledVector(lv, 0.55);
  const p3 = base.clone().addScaledVector(up, h).addScaledVector(lv, 1.0);
  const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);
  const trunk = new THREE.Mesh(taperedTube(curve, 0.17, 12, 7), trunkMat);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  palmGroup.add(trunk);
  crowns.push(p3.clone());
}

palmSpots.forEach(([px, pz], i) => buildPalm(px, pz, i + 1));

const leafData: LeafData[] = [];
const leafGeo = makeLeafGeometry();
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, palmSpots.length * LEAVES_PER_PALM);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.receiveShadow = true;
{
  const leafColor = new THREE.Color();
  let li = 0;
  crowns.forEach((crown, pi) => {
    const r1 = hash2(pi * 12.9 + 1.7, pi * 7.3 + 4.2);
    for (let j = 0; j < LEAVES_PER_PALM; j++) {
      const r4 = hash2(pi * 3.7 + j * 11.31, j * 5.97 + 2.24);
      const az = (j / LEAVES_PER_PALM) * Math.PI * 2 + r1 * Math.PI * 2 + (r4 - 0.5) * 0.6;
      const tilt = 1.0 + r4 * 0.55;
      const quat = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, az, 0, 'YXZ'));
      leafData.push({
        pos: crown.clone().add(new THREE.Vector3(0, -0.05, 0)),
        quat,
        amp: 0.05 + r4 * 0.055,
        freq: 0.8 + r4 * 0.9,
        phase: r4 * Math.PI * 2 + pi * 1.3,
        scale: 0.8 + hash2(j * 7.7 + pi * 3.1, pi * 3.3 + j * 1.7) * 0.45,
      });
      leafColor.setHSL(0.3 + (r4 - 0.5) * 0.05, 0.5 + r4 * 0.15, 0.3 + r4 * 0.12);
      leaves.setColorAt(li, leafColor);
      li++;
    }
  });
  if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
}
scene.add(leaves);

const cocoGeo = new THREE.SphereGeometry(0.13, 10, 8);
const cocoMat = new THREE.MeshStandardMaterial({ color: 0x5f4526, roughness: 0.95 });
const cocos = new THREE.InstancedMesh(cocoGeo, cocoMat, crowns.length * 3);
{
  const d = new THREE.Object3D();
  let ci = 0;
  crowns.forEach((crown, pi) => {
    for (let k = 0; k < 3; k++) {
      const a = k * 2.09 + pi;
      d.position.set(crown.x + Math.cos(a) * 0.2, crown.y - 0.16, crown.z + Math.sin(a) * 0.2);
      d.updateMatrix();
      cocos.setMatrixAt(ci++, d.matrix);
    }
  });
}
cocos.castShadow = true;
palmGroup.add(cocos);

const _swayE = new THREE.Euler();
const _swayQ = new THREE.Quaternion();
const _tmpQ = new THREE.Quaternion();
const _dummy = new THREE.Object3D();

function updateLeaves(t: number): void {
  const gust = 0.7 + 0.3 * Math.sin(t * 0.43) + 0.15 * Math.sin(t * 1.31 + 1.7);
  for (let i = 0; i < leafData.length; i++) {
    const L = leafData[i];
    _swayE.set(
      L.amp * gust * Math.sin(t * L.freq + L.phase),
      0,
      L.amp * 0.8 * gust * Math.sin(t * L.freq * 0.77 + L.phase * 1.9 + 1.0)
    );
    _swayQ.setFromEuler(_swayE);
    _tmpQ.multiplyQuaternions(_swayQ, L.quat);
    _dummy.position.copy(L.pos);
    _dummy.quaternion.copy(_tmpQ);
    _dummy.scale.setScalar(L.scale);
    _dummy.updateMatrix();
    leaves.setMatrixAt(i, _dummy.matrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

updateLeaves(0);

/* =========================================================================
   Boat
   ========================================================================= */

function makeSailGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(1.5, 2.05, 12, 12);
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const u = THREE.MathUtils.clamp((x + 0.75) / 1.5, 0, 1);
    const v = THREE.MathUtils.clamp((y + 1.025) / 2.05, 0, 1);
    const chord = 1.5 * (1 - 0.6 * v);
    const nx = u * chord;
    const nz = 0.42 * Math.sin(Math.PI * u) * (1 - 0.35 * v);
    pos.setXYZ(i, nx, y, nz);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

const boat = new THREE.Group();
const hullMat = new THREE.MeshStandardMaterial({ color: 0xf3ecdc, roughness: 0.5, metalness: 0.05 });
hullMat.envMapIntensity = 0.6;
const woodMat = new THREE.MeshStandardMaterial({ color: 0x9a6a3f, roughness: 0.8 });
woodMat.envMapIntensity = 0.5;
const sailMat = new THREE.MeshStandardMaterial({ color: 0xf6f0e0, roughness: 0.9, side: THREE.DoubleSide });
sailMat.envMapIntensity = 0.5;

const hullGeo = new THREE.CapsuleGeometry(0.55, 2.6, 6, 14);
hullGeo.scale(0.72, 1, 0.62);
const hull = new THREE.Mesh(hullGeo, hullMat);
hull.rotation.z = Math.PI / 2;
hull.position.y = 0.16;

const deck = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.09, 0.7), woodMat);
deck.position.y = 0.56;

const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.42, 0.6), hullMat);
cabin.position.set(-0.5, 0.82, 0);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, 3.0, 8), woodMat);
mast.position.set(0.55, 2.1, 0.02);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 1.45, 6), woodMat);
boom.rotation.z = Math.PI / 2;
boom.position.set(0.55 + 0.72, 0.64, 0.02);

const sail = new THREE.Mesh(makeSailGeometry(), sailMat);
sail.position.set(0.57, 1.69, 0.02);

boat.add(hull, deck, cabin, mast, boom, sail);
for (const child of boat.children) {
  child.castShadow = true;
  child.receiveShadow = true;
}
boat.position.set(12.5, 0.2, 14.5);
scene.add(boat);

const _xF = new THREE.Vector3();
const _xR = new THREE.Vector3();
const _yV = new THREE.Vector3();
const _zV = new THREE.Vector3();
const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();

function updateBoat(t: number, dt: number): void {
  const px = 12.5 + Math.sin(t * 0.047) * 1.2;
  const pz = 14.5 + Math.cos(t * 0.039) * 1.2;
  const heading = 0.71 + Math.sin(t * 0.028) * 0.3;
  const fx = Math.cos(heading);
  const fz = -Math.sin(heading);
  const sx = Math.sin(heading);
  const sz = Math.cos(heading);
  const hC = heightAt(px, pz, t);
  const hF = heightAt(px + fx * 1.7, pz + fz * 1.7, t);
  const hB = heightAt(px - fx * 1.7, pz - fz * 1.7, t);
  const hR = heightAt(px + sx * 0.8, pz + sz * 0.8, t);
  const hL = heightAt(px - sx * 0.8, pz - sz * 0.8, t);
  boat.position.set(px, hC + 0.14, pz);
  _xF.set(fx * 3.4, hF - hB, fz * 3.4).normalize();
  _xR.set(sx * 1.6, hR - hL, sz * 1.6);
  _yV.crossVectors(_xR, _xF).normalize();
  _zV.crossVectors(_xF, _yV).normalize();
  _m.makeBasis(_xF, _yV, _zV);
  _q.setFromRotationMatrix(_m);
  boat.quaternion.slerp(_q, 1 - Math.exp(-8 * dt));
}

/* =========================================================================
   Exposed test hooks
   ========================================================================= */

let waveTime = 0;

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => heightAt(x, z, t),
  time: (): number => waveTime,
};
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__sun = sun;

/* =========================================================================
   Resize + render loop
   ========================================================================= */

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
let ready = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  waterUniforms['uTime'].value = waveTime;
  updateBoat(waveTime, dt);
  updateLeaves(waveTime);
  renderer.render(scene, camera);
  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```