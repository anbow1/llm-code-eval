```ts
import * as THREE from 'three';

/* ============================================================= *
 *  Renderer / scene / camera
 * ============================================================= */

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.75;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();

const FOG_COLOR = new THREE.Color(0.58, 0.63, 0.70); // linear, matches sky horizon
scene.fog = new THREE.Fog(FOG_COLOR, 130, 620);
scene.background = FOG_COLOR.clone();

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 2000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

/* ============================================================= *
 *  Sun direction + lights
 * ============================================================= */

const SUN_DIR = new THREE.Vector3(-0.72, 0.19, -0.67).normalize();

const sun = new THREE.DirectionalLight(new THREE.Color(1.0, 0.72, 0.45), 4.5);
sun.position.copy(SUN_DIR).multiplyScalar(250);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55;
sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55;
sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 100;
sun.shadow.camera.far = 460;
sun.shadow.bias = -0.0003;
sun.shadow.normalBias = 0.7;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0x9db8d9, 0x5c5340, 0.9);
scene.add(hemi);
scene.add(new THREE.AmbientLight(0x39435c, 0.3));

const fill = new THREE.DirectionalLight(0x8fa3c7, 0.6);
fill.position.set(70, 45, 85);
scene.add(fill);

/* ============================================================= *
 *  Deterministic noise + island height field (shared JS <-> GLSL data)
 * ============================================================= */

function hash2(ix: number, iz: number): number {
  let n = Math.imul(ix, 374761393) + Math.imul(iz, 668265263);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  n ^= n >>> 16;
  return (n >>> 0) / 4294967296;
}

function vnoise2(x: number, z: number): number {
  const ix = Math.floor(x), iz = Math.floor(z);
  const fx = x - ix, fz = z - iz;
  const ux = fx * fx * (3 - 2 * fx), uz = fz * fz * (3 - 2 * fz);
  const a = hash2(ix, iz), b = hash2(ix + 1, iz);
  const c = hash2(ix, iz + 1), d = hash2(ix + 1, iz + 1);
  return a + (b - a) * ux + (c - a) * uz + (a - b - c + d) * ux * uz;
}

function fbm2(x: number, z: number): number {
  let v = 0, amp = 0.5, fx = x, fz = z;
  for (let i = 0; i < 4; i++) {
    v += amp * vnoise2(fx, fz);
    fx = fx * 2.13 + 19.7;
    fz = fz * 2.13 + 7.3;
    amp *= 0.5;
  }
  return v;
}

function sstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}

const ISLAND_HALF = 36;

function islandHeight(x: number, z: number): number {
  const r = Math.sqrt(x * x + z * z);
  const u = Math.min(1, r / 15.5);
  const land = 9.2 * Math.pow(Math.max(0, 1 - u * u), 1.3);
  const sea = -4.5 * sstep(12, 30, r);
  const nAmp = 2.3 * sstep(-1.0, 2.0, land + 1.2);
  const n = (fbm2(x * 0.09 + 13.7, z * 0.09 + 5.1) - 0.5) * 2.0 * nAmp;
  return land + sea + n;
}

/* ============================================================= *
 *  Shared sky GLSL + uniforms
 * ============================================================= */

const uTimeU: { value: number } = { value: 0 };
const uSunDirU: { value: THREE.Vector3 } = { value: SUN_DIR };
const uSunColorU: { value: THREE.Color } = { value: new THREE.Color(1.0, 0.62, 0.35) };
const uZenithU: { value: THREE.Color } = { value: new THREE.Color(0.13, 0.25, 0.47) };
const uHorizonU: { value: THREE.Color } = { value: new THREE.Color(0.58, 0.63, 0.70) };

const GLSL_COMMON = `
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uZenith;
uniform vec3 uHorizon;
vec3 skyColor(vec3 d) {
  float h = clamp(d.y, 0.0, 1.0);
  vec3 col = mix(uHorizon, uZenith, pow(h, 0.55));
  float s = max(dot(d, uSunDir), 0.0);
  col += uSunColor * (pow(s, 6.0) * 0.16 + pow(s, 42.0) * 0.30);
  return col;
}
`;

/* ---------------- Sky dome ---------------- */

const skyVert = `
varying vec3 vWorld;
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

const skyFrag = `
uniform float uTime;
varying vec3 vWorld;
${GLSL_COMMON}
float hash21(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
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
    p = p * 2.13 + 17.3;
    a *= 0.5;
  }
  return v;
}
void main() {
  vec3 d = normalize(vWorld - cameraPosition);
  vec3 col;
  if (d.y >= 0.0) {
    col = skyColor(d);
    if (d.y > 0.015) {
      vec2 cp = d.xz / (d.y + 0.18);
      float n = fbm(cp * 0.16 + vec2(uTime * 0.010, uTime * 0.004));
      float n2 = fbm(cp * 0.05 - vec2(uTime * 0.006, 0.0));
      float cov = smoothstep(0.55, 0.85, n * 0.62 + n2 * 0.55);
      float fade = smoothstep(0.015, 0.14, d.y);
      vec3 cc = mix(vec3(0.72, 0.75, 0.81), vec3(1.05, 0.99, 0.92), smoothstep(0.45, 0.9, n));
      float s = max(dot(d, uSunDir), 0.0);
      cc += uSunColor * pow(s, 10.0) * 0.4;
      col = mix(col, cc, cov * fade * 0.8);
    }
  } else {
    col = uHorizon * mix(1.0, 0.8, clamp(-d.y * 4.0, 0.0, 1.0));
  }
  float sd = dot(d, uSunDir);
  col += uSunColor * smoothstep(0.99988, 0.99996, sd) * 9.0;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const skyUniforms: { [key: string]: THREE.IUniform } = {
  uTime: uTimeU,
  uSunDir: uSunDirU,
  uSunColor: uSunColorU,
  uZenith: uZenithU,
  uHorizon: uHorizonU,
};

const skyDome = new THREE.Mesh(
  new THREE.SphereGeometry(1500, 48, 24),
  new THREE.ShaderMaterial({
    uniforms: skyUniforms,
    vertexShader: skyVert,
    fragmentShader: skyFrag,
    side: THREE.BackSide,
    depthWrite: false,
  })
);
scene.add(skyDome);

/* ============================================================= *
 *  Island height texture (sampled by the water shader)
 * ============================================================= */

const TEX_SIZE = 128;
const texData = new Float32Array(TEX_SIZE * TEX_SIZE * 4);
for (let iy = 0; iy < TEX_SIZE; iy++) {
  for (let ix = 0; ix < TEX_SIZE; ix++) {
    const x = ((ix + 0.5) / TEX_SIZE * 2 - 1) * ISLAND_HALF;
    const z = ((iy + 0.5) / TEX_SIZE * 2 - 1) * ISLAND_HALF;
    const h = islandHeight(x, z);
    const o = (iy * TEX_SIZE + ix) * 4;
    texData[o] = h; texData[o + 1] = h; texData[o + 2] = h; texData[o + 3] = 1;
  }
}
const islandTex = new THREE.DataTexture(texData, TEX_SIZE, TEX_SIZE, THREE.RGBAFormat, THREE.FloatType);
islandTex.magFilter = THREE.NearestFilter;
islandTex.minFilter = THREE.NearestFilter;
islandTex.generateMipmaps = false;
islandTex.needsUpdate = true;

/* ============================================================= *
 *  Ocean: 4 Gerstner waves, shared with JS heightAt()
 * ============================================================= */

interface WaveDef {
  dx: number; dz: number; amp: number; len: number; steep: number;
  k: number; w: number; qa: number;
}

const RAW_WAVES: [number, number, number, number, number][] = [
  [1.0, 0.35, 0.40, 42.0, 0.28],
  [0.85, -0.53, 0.26, 23.0, 0.34],
  [-0.42, 0.91, 0.16, 11.0, 0.55],
  [0.23, 0.97, 0.09, 6.5, 0.60],
];

const WAVES: WaveDef[] = RAW_WAVES.map((rw) => {
  const [dx, dz, amp, len, steep] = rw;
  const il = 1 / Math.hypot(dx, dz);
  const k = (Math.PI * 2) / len;
  return {
    dx: dx * il, dz: dz * il, amp, len, steep,
    k, w: Math.sqrt(9.81 * k), qa: steep / k,
  };
});

const SUM_AMP = WAVES.reduce((s, w) => s + w.amp, 0); // 0.91 -> ~1.8 crest-to-trough

function heightAt(x: number, z: number, t: number): number {
  let y = 0;
  for (const w of WAVES) {
    y += w.amp * Math.sin(w.k * (w.dx * x + w.dz * z) - w.w * t);
  }
  return y;
}

const waveGLSL = WAVES.map((w) => `
  {
    vec2 D = vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)});
    float k = ${w.k.toFixed(6)};
    float A = ${w.amp.toFixed(6)};
    float om = ${w.w.toFixed(6)};
    float QA = ${w.qa.toFixed(6)};
    float th = k * dot(D, p) - om * uTime;
    float cs = cos(th), sn = sin(th);
    disp.x += QA * D.x * cs;
    disp.z += QA * D.z * cs;
    disp.y += A * sn;
    float qAk = QA * k;
    T.x -= qAk * D.x * D.x * sn;
    T.y += A * k * D.x * cs;
    T.z -= qAk * D.x * D.z * sn;
    B.x -= qAk * D.x * D.z * sn;
    B.y += A * k * D.z * cs;
    B.z -= qAk * D.z * D.z * sn;
  }`).join('\n');

const oceanVert = `
uniform float uTime;
varying vec3 vWorld;
varying vec3 vNrm;
varying float vH;
void main() {
  vec2 p = position.xz;
  vec3 disp = vec3(0.0);
  vec3 T = vec3(1.0, 0.0, 0.0);
  vec3 B = vec3(0.0, 0.0, 1.0);
  ${waveGLSL}
  vec3 displaced = position + disp;
  vWorld = (modelMatrix * vec4(displaced, 1.0)).xyz;
  vNrm = normalize(cross(B, T));
  vH = disp.y / ${SUM_AMP.toFixed(4)};
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}
`;

const oceanFrag = `
uniform float uTime;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uFoam;
uniform sampler2D uIsland;
uniform float uIslandHalf;
uniform float uTexSize;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorld;
varying vec3 vNrm;
varying float vH;
${GLSL_COMMON}
float sampleIsland(vec2 xz) {
  vec2 uv = clamp((xz + uIslandHalf) / (2.0 * uIslandHalf), vec2(0.0), vec2(1.0));
  vec2 st = uv * (uTexSize - 1.0);
  vec2 f0 = floor(st);
  vec2 fr = st - f0;
  vec2 ts = vec2(1.0) / uTexSize;
  vec2 b = (f0 + 0.5) * ts;
  float h00 = texture2D(uIsland, b).r;
  float h10 = texture2D(uIsland, b + vec2(ts.x, 0.0)).r;
  float h01 = texture2D(uIsland, b + vec2(0.0, ts.y)).r;
  float h11 = texture2D(uIsland, b + ts).r;
  return mix(mix(h00, h10, fr.x), mix(h01, h11, fr.x), fr.y);
}
void main() {
  vec3 N = normalize(vNrm);
  vec3 toCam = cameraPosition - vWorld;
  float dist = length(toCam);
  vec3 V = toCam / dist;
  vec3 R = reflect(-V, N);
  R.y = max(R.y, 0.03);
  R = normalize(R);
  vec3 refl = skyColor(R);
  float ndv = max(dot(N, V), 0.0);
  float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
  float ih = sampleIsland(vWorld.xz);
  float depth = -ih;
  float shallowW = 1.0 - smoothstep(0.25, 3.8, depth);
  vec3 body = mix(uDeep, uShallow, shallowW * 0.9);
  float crest = clamp(vH, -1.0, 1.0);
  body += uShallow * max(crest, 0.0) * 0.18;
  vec3 Hv = normalize(V + uSunDir);
  float nh = max(dot(N, Hv), 0.0);
  float spec = pow(nh, 420.0) * 6.0 + pow(nh, 48.0) * 0.5;
  vec3 col = mix(body, refl, fres);
  col += uSunColor * spec * (0.3 + 0.7 * fres);
  float wob = sin(uTime * 1.6 + vWorld.x * 0.7 + vWorld.z * 0.5) * 0.22
            + sin(uTime * 0.9 - vWorld.z * 1.2 + vWorld.x * 0.4) * 0.14;
  float e = ih - 0.30 - wob;
  float shore = exp(-e * e * 16.0);
  float pat = 0.55 + 0.45 * sin(vWorld.x * 2.1 + uTime * 2.2) * sin(vWorld.z * 1.7 - uTime * 1.6);
  float crestFoam = smoothstep(0.62, 0.95, crest);
  float foam = clamp(shore * (0.45 + 0.55 * pat) * 1.25 + crestFoam * crestFoam * 0.30 * pat, 0.0, 1.0);
  col = mix(col, uFoam, foam);
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const waterUniforms: { [key: string]: THREE.IUniform } = {
  uTime: uTimeU,
  uSunDir: uSunDirU,
  uSunColor: uSunColorU,
  uZenith: uZenithU,
  uHorizon: uHorizonU,
  uDeep: { value: new THREE.Color(0.010, 0.055, 0.095) },
  uShallow: { value: new THREE.Color(0.045, 0.30, 0.31) },
  uFoam: { value: new THREE.Color(0.90, 0.93, 0.95) },
  uIsland: { value: islandTex },
  uIslandHalf: { value: ISLAND_HALF },
  uTexSize: { value: TEX_SIZE },
  uFogColor: { value: FOG_COLOR },
  uFogNear: { value: 60 },
  uFogFar: { value: 200 },
};

const oceanGeo = new THREE.PlaneGeometry(440, 440, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);
const ocean = new THREE.Mesh(oceanGeo, new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: oceanVert,
  fragmentShader: oceanFrag,
}));
scene.add(ocean);

/* ============================================================= *
 *  Island mesh with vertex colors
 * ============================================================= */

const islandGeo = new THREE.PlaneGeometry(72, 72, 150, 150);
islandGeo.rotateX(-Math.PI / 2);
{
  const pos = islandGeo.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    pos.setY(i, islandHeight(pos.getX(i), pos.getZ(i)));
  }
  pos.needsUpdate = true;
  islandGeo.computeVertexNormals();

  const nrm = islandGeo.getAttribute('normal') as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const cSand = new THREE.Color(0.60, 0.53, 0.36);
  const cWet = new THREE.Color(0.34, 0.31, 0.25);
  const cGrass = new THREE.Color(0.10, 0.27, 0.08);
  const cDry = new THREE.Color(0.29, 0.32, 0.10);
  const cRock = new THREE.Color(0.27, 0.25, 0.23);
  const tmp = new THREE.Color();
  const tmp2 = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const ny = nrm.getY(i);
    tmp.copy(cSand);
    tmp.lerp(cWet, (1 - sstep(-0.6, 0.5, y)) * 0.85);
    const gw = sstep(0.9, 2.4, y) * (1 - sstep(6.8, 8.8, y));
    tmp2.copy(cGrass).lerp(cDry, fbm2(x * 0.35 + 40.0, z * 0.35 + 9.0));
    tmp.lerp(tmp2, gw);
    const steep = 1 - sstep(0.55, 0.8, ny);
    const rockW = Math.max(steep, sstep(7.4, 9.4, y)) * 0.85;
    tmp.lerp(cRock, rockW);
    const m = 0.82 + 0.36 * fbm2(x * 0.8 + 31.7, z * 0.8 + 17.3);
    colors[i * 3] = tmp.r * m;
    colors[i * 3 + 1] = tmp.g * m;
    colors[i * 3 + 2] = tmp.b * m;
  }
  islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
}

const island = new THREE.Mesh(
  islandGeo,
  new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.96, metalness: 0 })
);
island.receiveShadow = true;
island.castShadow = true;
scene.add(island);

/* ---------------- Rocks ---------------- */

{
  const rockGeo = new THREE.DodecahedronGeometry(1, 0);
  const rockMat = new THREE.MeshStandardMaterial({ color: 0x6f675c, roughness: 1 });
  for (let i = 0; i < 9; i++) {
    const a = i * 2.4 + 0.9;
    const rad = 13.5 + hash2(i * 3 + 1, i * 7 + 2) * 4.0;
    const x = Math.cos(a) * rad, z = Math.sin(a) * rad;
    const y = islandHeight(x, z);
    const rock = new THREE.Mesh(rockGeo, rockMat);
    const s = 0.35 + hash2(i * 5 + 4, i * 11 + 6) * 0.9;
    rock.scale.set(s, s * (0.6 + hash2(i, i * 2) * 0.5), s);
    rock.position.set(x, Math.max(y, -0.4) - 0.05, z);
    rock.rotation.set(hash2(i, 1) * 3, hash2(i, 2) * 3, hash2(i, 3) * 3);
    rock.castShadow = true;
    rock.receiveShadow = true;
    scene.add(rock);
  }
}

/* ============================================================= *
 *  Palm trees + one InstancedMesh of ALL leaves (swayed per frame)
 * ============================================================= */

const trunkMat = new THREE.MeshStandardMaterial({ color: 0x8a6b4d, roughness: 0.9 });
const crownMat = new THREE.MeshStandardMaterial({ color: 0x6b4f33, roughness: 0.95 });

const leafGeo = new THREE.PlaneGeometry(0.55, 2.5, 2, 10);
leafGeo.translate(0, 1.25, 0);
{
  const lp = leafGeo.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < lp.count; i++) {
    const x = lp.getX(i), y = lp.getY(i);
    const t = y / 2.5;
    const fold = 0.10 * (1 - Math.min(1, Math.abs(x) / 0.275));
    lp.setX(i, x * (1 - 0.7 * t));
    lp.setZ(i, fold + 0.85 * t * t);
  }
  lp.needsUpdate = true;
  leafGeo.computeVertexNormals();
}

const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, side: THREE.DoubleSide });

interface LeafRec {
  px: number; py: number; pz: number;
  yaw: number; tilt: number; scale: number; phase: number; speed: number;
}
const leafRecs: LeafRec[] = [];

const PALM_R = [13.5, 10.5, 15.0, 9.0, 12.5, 16.0, 7.5];
const PALM_A = [0.4, 1.55, 2.6, 3.7, 4.75, 5.65, 2.15];

for (let i = 0; i < PALM_R.length; i++) {
  let r = PALM_R[i];
  let x = Math.cos(PALM_A[i]) * r;
  let z = Math.sin(PALM_A[i]) * r;
  let y = islandHeight(x, z);
  while (y < 1.4 && r > 3.0) {
    r -= 0.5;
    x = Math.cos(PALM_A[i]) * r;
    z = Math.sin(PALM_A[i]) * r;
    y = islandHeight(x, z);
  }
  const rndA = hash2(i * 17 + 3, i * 29 + 7);
  const rndB = hash2(i * 41 + 11, i * 13 + 5);
  const rndC = hash2(i * 7 + 23, i * 3 + 19);
  const H = 3.6 + rndA * 1.8;
  const leanA = rndB * Math.PI * 2;
  const lean = 0.7 + rndC * 0.9;
  const pts: THREE.Vector3[] = [];
  for (let j = 0; j <= 4; j++) {
    const tt = j / 4;
    const off = lean * tt * tt;
    pts.push(new THREE.Vector3(x + Math.cos(leanA) * off, y - 0.25 + H * tt, z + Math.sin(leanA) * off));
  }
  const curve = new THREE.CatmullRomCurve3(pts);

  const tubeGeo = new THREE.TubeGeometry(curve, 12, 0.17, 7, false);
  const tp = tubeGeo.getAttribute('position') as THREE.BufferAttribute;
  for (let ri = 0; ri <= 12; ri++) {
    const t = ri / 12;
    const c = curve.getPoint(t);
    const scl = (1 - 0.45 * t) * (1 + 0.09 * Math.sin(ri * 2.2));
    for (let j = 0; j <= 7; j++) {
      const idx = ri * 8 + j;
      const vx = tp.getX(idx) - c.x, vy = tp.getY(idx) - c.y, vz = tp.getZ(idx) - c.z;
      tp.setXYZ(idx, c.x + vx * scl, c.y + vy * scl, c.z + vz * scl);
    }
  }
  tp.needsUpdate = true;
  tubeGeo.computeVertexNormals();
  const trunk = new THREE.Mesh(tubeGeo, trunkMat);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);

  const top = pts[4];
  const crown = new THREE.Mesh(new THREE.SphereGeometry(0.26, 10, 8), crownMat);
  crown.position.copy(top).add(new THREE.Vector3(0, 0.02, 0));
  crown.castShadow = true;
  scene.add(crown);

  for (let k = 0; k < 8; k++) {
    const e = 0.18 + hash2(i * 11 + k * 3, k * 17 + 5) * 0.95;
    leafRecs.push({
      px: top.x, py: top.y - 0.1, pz: top.z,
      yaw: rndA * Math.PI * 2 + k * (Math.PI * 2 / 8) + (hash2(i * 31 + k, k * 7 + i) - 0.5) * 0.35,
      tilt: Math.PI / 2 - e,
      scale: 0.8 + hash2(i * 5 + k, k * 23 + 7) * 0.5,
      phase: hash2(i + k * 13, k * 3 + 29) * Math.PI * 2,
      speed: 0.9 + hash2(i * 19 + 2, k * 11 + 4) * 0.7,
    });
  }
}

const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafRecs.length);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.frustumCulled = false;
{
  const lc = new THREE.Color();
  for (let i = 0; i < leafRecs.length; i++) {
    const rr = hash2(i * 3 + 11, i * 17 + 5);
    lc.setHSL(0.26 + rr * 0.07, 0.5, 0.30 + hash2(i * 7 + 2, i * 5 + 9) * 0.12);
    leaves.setColorAt(i, lc);
  }
  if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
}
scene.add(leaves);

const UP = new THREE.Vector3(0, 1, 0);
const XAXIS = new THREE.Vector3(1, 0, 0);
const _q = new THREE.Quaternion();
const _qy = new THREE.Quaternion();
const _qx = new THREE.Quaternion();
const _m = new THREE.Matrix4();
const _v = new THREE.Vector3();
const _s = new THREE.Vector3();

function updateLeaves(): void {
  const t = uTimeU.value as number;
  for (let i = 0; i < leafRecs.length; i++) {
    const rec = leafRecs[i];
    const swayP = Math.sin(t * rec.speed + rec.phase) * 0.06
      + Math.sin(t * rec.speed * 2.63 + rec.phase * 1.7) * 0.025;
    const swayY = Math.sin(t * rec.speed * 0.8 + rec.phase * 2.3) * 0.05;
    _qy.setFromAxisAngle(UP, rec.yaw + swayY);
    _qx.setFromAxisAngle(XAXIS, rec.tilt + swayP);
    _q.multiplyQuaternions(_qy, _qx);
    _v.set(rec.px, rec.py, rec.pz);
    _s.setScalar(rec.scale);
    _m.compose(_v, _q, _s);
    leaves.setMatrixAt(i, _m);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
updateLeaves();

/* ============================================================= *
 *  Boat (primitives, ~4 units long)
 * ============================================================= */

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';

const hullMat = new THREE.MeshStandardMaterial({ color: 0xa63b25, roughness: 0.5, metalness: 0.05 });
const deckMat = new THREE.MeshStandardMaterial({ color: 0xc49a6c, roughness: 0.85 });
const whiteMat = new THREE.MeshStandardMaterial({ color: 0xefe8da, roughness: 0.7 });
const mastMat = new THREE.MeshStandardMaterial({ color: 0x8f6f4c, roughness: 0.8 });
const sailMat = new THREE.MeshStandardMaterial({
  color: 0xf6f1e4, roughness: 0.9, side: THREE.DoubleSide,
  emissive: new THREE.Color(0.16, 0.145, 0.12),
});

const hullGeo = new THREE.CylinderGeometry(0.45, 0.72, 3.2, 18, 1, false);
hullGeo.rotateX(Math.PI / 2);
const hull = new THREE.Mesh(hullGeo, hullMat);
hull.scale.set(1, 0.62, 1);
hull.position.set(0, 0.30, 0);
boat.add(hull);

const bowGeo = new THREE.ConeGeometry(0.45, 0.9, 18);
bowGeo.rotateX(Math.PI / 2);
const bow = new THREE.Mesh(bowGeo, hullMat);
bow.scale.set(1, 0.62, 1);
bow.position.set(0, 0.30, 2.05);
boat.add(bow);

const deckGeo = new THREE.CylinderGeometry(0.5, 0.5, 2.6, 14);
deckGeo.rotateX(Math.PI / 2);
const deck = new THREE.Mesh(deckGeo, deckMat);
deck.scale.set(1, 0.25, 1);
deck.position.set(0, 0.62, -0.1);
boat.add(deck);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.42, 1.0), whiteMat);
cabin.position.set(0, 0.95, -0.6);
boat.add(cabin);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, 3.3, 8), mastMat);
mast.position.set(0, 2.35, 0.45);
boat.add(mast);

const boomGeo = new THREE.CylinderGeometry(0.028, 0.028, 1.7, 6);
boomGeo.rotateX(Math.PI / 2);
const boom = new THREE.Mesh(boomGeo, mastMat);
boom.position.set(0, 1.02, -0.42);
boat.add(boom);

function buildSail(fn: (u: number, v: number, out: THREE.Vector3) => void): THREE.BufferGeometry {
  const g = new THREE.PlaneGeometry(1, 1, 8, 10);
  const uvA = g.getAttribute('uv') as THREE.BufferAttribute;
  const pA = g.getAttribute('position') as THREE.BufferAttribute;
  const out = new THREE.Vector3();
  for (let i = 0; i < pA.count; i++) {
    fn(uvA.getX(i), uvA.getY(i), out);
    pA.setXYZ(i, out.x, out.y, out.z);
  }
  pA.needsUpdate = true;
  g.computeVertexNormals();
  return g;
}

const mainSailGeo = buildSail((u, v, out) => {
  const chord = 1.75 * (1.0 - 0.86 * v);
  out.set(
    0.30 * Math.sin(Math.PI * Math.min(1, u * 1.12)) * (0.35 + 0.65 * (1 - v)),
    1.02 + v * 2.85,
    0.42 - u * chord
  );
});
boat.add(new THREE.Mesh(mainSailGeo, sailMat));

const jibGeo = buildSail((u, v, out) => {
  out.set(
    0.16 * Math.sin(Math.PI * Math.min(1, u * 1.12)) * (0.4 + 0.6 * (1 - v)),
    0.85 + v * 2.75,
    2.15 - u * 1.55 * (1 - 0.72 * v)
  );
});
boat.add(new THREE.Mesh(jibGeo, sailMat));

boat.traverse((o) => {
  if (o instanceof THREE.Mesh) {
    o.castShadow = true;
    o.receiveShadow = true;
  }
});
boat.position.set(12, 0.08, 14);
scene.add(boat);

let pitch = 0, roll = 0, yawCur = 2.35;

function updateBoat(dt: number): void {
  const t = uTimeU.value as number;
  const bx = 12 + Math.sin(t * 0.07) * 1.1;
  const bz = 14 + Math.cos(t * 0.055) * 1.1;
  const yawT = 2.35 + Math.sin(t * 0.11) * 0.08;
  const fx = Math.sin(yawCur), fz = Math.cos(yawCur);
  const rx = Math.cos(yawCur), rz = -Math.sin(yawCur);
  const hC = heightAt(bx, bz, t);
  const hF = heightAt(bx + fx * 1.7, bz + fz * 1.7, t);
  const hB = heightAt(bx - fx * 1.7, bz - fz * 1.7, t);
  const hL = heightAt(bx + rx * 0.85, bz + rz * 0.85, t);
  const hR = heightAt(bx - rx * 0.85, bz - rz * 0.85, t);
  const pitchT = Math.atan2(hF - hB, 3.4);
  const rollT = Math.atan2(hL - hR, 1.7);
  const s = 1 - Math.exp(-dt * 3.5);
  pitch += (pitchT - pitch) * s;
  roll += (rollT - roll) * s;
  yawCur += (yawT - yawCur) * s;
  boat.position.set(bx, hC + 0.08, bz);
  boat.rotation.set(pitch, yawCur, roll);
}
updateBoat(0.016);

/* ============================================================= *
 *  Test hooks
 * ============================================================= */

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sun = sun;
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => heightAt(x, z, t),
  time: (): number => uTimeU.value as number,
};

/* ============================================================= *
 *  Resize + main loop
 * ============================================================= */

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
let ready = false;

function tick(): void {
  const dt = Math.min(clock.getDelta(), 0.05);
  uTimeU.value = (uTimeU.value as number) + dt;
  updateBoat(dt);
  updateLeaves();
  renderer.render(scene, camera);
  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
}

renderer.setAnimationLoop(tick);
```