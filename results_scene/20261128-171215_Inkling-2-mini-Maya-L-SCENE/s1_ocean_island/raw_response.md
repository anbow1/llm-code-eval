```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

/* ================= deterministic hash ================= */
function hash(n: number): number {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

/* ================= shared wave model ================= */
const WAVES = [
  { dir: new THREE.Vector2(1.0, 0.35).normalize(), amp: 0.42, wavelength: 26.0, speed: 1.15, phase: 0.0 },
  { dir: new THREE.Vector2(-0.6, 1.0).normalize(), amp: 0.29, wavelength: 13.0, speed: 1.62, phase: 1.7 },
  { dir: new THREE.Vector2(0.8, -0.7).normalize(), amp: 0.21, wavelength: 7.5, speed: 2.25, phase: 3.9 },
];
const MAX_AMP = WAVES.reduce((s, w) => s + w.amp, 0);

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    const k = (Math.PI * 2) / w.wavelength;
    h += w.amp * Math.sin(k * (w.dir.x * x + w.dir.y * z) + w.speed * t + w.phase);
  }
  return h;
}

const waveGLSL = WAVES.map((w) => {
  const k = (Math.PI * 2) / w.wavelength;
  return `{
    float k = ${k.toFixed(6)};
    float ph = k * dot(vec2(${w.dir.x.toFixed(6)}, ${w.dir.y.toFixed(6)}), p.xz) + ${w.speed.toFixed(6)} * uTime + ${w.phase.toFixed(6)};
    total += ${w.amp.toFixed(6)} * sin(ph);
    grad += ${w.amp.toFixed(6)} * k * vec2(${w.dir.x.toFixed(6)}, ${w.dir.y.toFixed(6)}) * cos(ph);
  }`;
}).join('\n');

/* ================= renderer / scene / camera ================= */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.56;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const fogColor = new THREE.Color('#d8e6ec');
scene.fog = new THREE.Fog(fogColor, 80, 260);

const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.1, 4000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

/* ================= sky & lights ================= */
const DEG = Math.PI / 180;
const elev = 30 * DEG, azim = 70 * DEG;
const sunDir = new THREE.Vector3(
  Math.sin(azim) * Math.cos(elev),
  Math.sin(elev),
  Math.cos(azim) * Math.cos(elev)
).normalize();

const sky = new Sky();
sky.scale.setScalar(1200);
const skyU = sky.material.uniforms;
skyU['turbidity'].value = 7;
skyU['rayleigh'].value = 2.2;
skyU['mieCoefficient'].value = 0.0045;
skyU['mieDirectionalG'].value = 0.8;
skyU['sunPosition'].value.copy(sunDir);
skyU['up'].value.set(0, 1, 0);
scene.add(sky);

const sun = new THREE.DirectionalLight(0xfff1dc, 2.9);
sun.position.copy(sunDir).multiplyScalar(130);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38;
sun.shadow.camera.right = 38;
sun.shadow.camera.top = 38;
sun.shadow.camera.bottom = -38;
sun.shadow.camera.near = 55;
sun.shadow.camera.far = 230;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.3;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xcfe4f2, 0x3a5a44, 0.5);
scene.add(hemi);

/* ================= ocean ================= */
const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);

const oceanMat = new THREE.ShaderMaterial({
  side: THREE.FrontSide,
  uniforms: {
    uTime: { value: 0 },
    uSunDir: { value: sunDir.clone() },
    uSunColor: { value: new THREE.Color('#fff1cf') },
    uDeepColor: { value: new THREE.Color('#0a4260') },
    uShallowColor: { value: new THREE.Color('#2ec4b6') },
    uSkyHorizon: { value: new THREE.Color('#d4e4ea') },
    uSkyZenith: { value: new THREE.Color('#5f94c9') },
    uFogColor: { value: fogColor },
    uFogNear: { value: 80 },
    uFogFar: { value: 260 },
    uExposure: { value: 0.56 },
  },
  vertexShader: `
    uniform float uTime;
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    varying float vHeight;
    void main() {
      vec3 p = position;
      float total = 0.0;
      vec2 grad = vec2(0.0);
      ${waveGLSL}
      p.y += total;
      vHeight = total;
      vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
      vec4 wp = modelMatrix * vec4(p, 1.0);
      vWorldPos = wp.xyz;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: `
    uniform vec3 uSunDir;
    uniform vec3 uSunColor;
    uniform vec3 uDeepColor;
    uniform vec3 uShallowColor;
    uniform vec3 uSkyHorizon;
    uniform vec3 uSkyZenith;
    uniform vec3 uFogColor;
    uniform float uFogNear;
    uniform float uFogFar;
    uniform float uTime;
    uniform float uExposure;
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    varying float vHeight;

    float aces(float x) {
      return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
    }
    vec3 toSRGB(vec3 c) {
      return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
    }

    void main() {
      vec3 V = normalize(cameraPosition - vWorldPos);
      vec3 N = normalize(vNormal);
      float t = uTime;
      float d = length(vWorldPos.xz);

      // fine ripple detail on the normals
      N = normalize(N + vec3(
        sin(vWorldPos.x * 5.3 + t * 2.1) * 0.045 + sin(vWorldPos.x * 11.7 - t * 2.9) * 0.02,
        0.0,
        sin(vWorldPos.z * 4.7 - t * 1.8) * 0.045 + sin(vWorldPos.z * 9.9 + t * 2.4) * 0.02));

      // deep / shallow blend by distance from island
      float shallowFactor = 1.0 - smoothstep(11.0, 26.0, d);
      vec3 base = mix(uDeepColor, uShallowColor, shallowFactor * 0.85);

      vec3 L = normalize(uSunDir);
      float ndl = max(dot(N, L), 0.0);
      base *= 0.50 + 0.60 * ndl;

      // Fresnel reflection of the sky
      float cosV = max(dot(N, V), 0.0);
      float fres = 0.03 + 0.97 * pow(1.0 - cosV, 5.0);
      vec3 R = reflect(-V, N);
      vec3 skyCol = mix(uSkyHorizon, uSkyZenith, pow(max(R.y, 0.0), 0.55));
      vec3 col = mix(base, skyCol, clamp(fres * 0.9, 0.0, 1.0));

      // sun glint
      vec3 H = normalize(V + L);
      float spec = pow(max(dot(N, H), 0.0), 260.0) * 3.0;
      col += uSunColor * spec;

      // foam: crests + shore band
      float hn = vHeight / ${MAX_AMP.toFixed(3)};
      float n1 = sin(dot(vWorldPos.xz, vec2(2.3, 3.1)) + t * 2.6) * 0.5 + 0.5;
      float n2 = sin(dot(vWorldPos.xz, vec2(-3.7, 1.9)) - t * 1.9) * 0.5 + 0.5;
      float crestNoise = 0.35 + 0.65 * (n1 * 0.6 + n2 * 0.4);
      float crestFoam = smoothstep(0.55, 0.92, hn) * 0.55 * crestNoise;
      float shoreFoam = smoothstep(19.5, 15.6, d + sin(t * 1.7 + d * 1.6) * 0.9);
      float foam = clamp(shoreFoam * 0.95 + crestFoam, 0.0, 1.0);
      col = mix(col, vec3(0.92, 0.97, 0.95), foam * 0.85);

      float dist = length(vWorldPos - cameraPosition);
      float fogF = smoothstep(uFogNear, uFogFar, dist);
      col = mix(col, uFogColor, fogF);

      col *= uExposure;
      col = vec3(aces(col.r), aces(col.g), aces(col.b));
      col = toSRGB(col);
      gl_FragColor = vec4(col, 1.0);
    }
  `,
});
const ocean = new THREE.Mesh(oceanGeo, oceanMat);
scene.add(ocean);

/* ================= island ================= */
function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  const R = 20, peak = 7.5;
  if (d >= R) return -2.6;
  const t = d / R;
  const prof = Math.pow(Math.cos(t * Math.PI * 0.5), 1.25);
  let h = (peak + 2.6) * prof - 2.6;
  const n = Math.sin(x * 0.33 + z * 0.21) * Math.sin(z * 0.29 - x * 0.17) + Math.sin(x * 0.83 + z * 0.63);
  h += n * 0.55 * prof;
  return h;
}
const smoothstep = (a: number, b: number, x: number): number => {
  const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};

const islandGeo = new THREE.PlaneGeometry(46, 46, 110, 110);
islandGeo.rotateX(-Math.PI / 2);
{
  const pos = islandGeo.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const cWet = new THREE.Color('#b0946a');
  const cSand = new THREE.Color('#e6d39b');
  const cGrassA = new THREE.Color('#2f7f3a');
  const cGrassB = new THREE.Color('#5fbf4d');
  const cRock = new THREE.Color('#7f7a70');
  const c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    const h = islandHeight(x, z);
    pos.setY(i, h);
    const noise = Math.sin(x * 1.7 + z * 2.3) * Math.sin(x * 0.43 - z * 1.13);
    if (h < 1.15) {
      c.copy(cWet).lerp(cSand, smoothstep(-1.0, 1.0, h));
      if (h < 0.15) c.multiplyScalar(0.92);
    } else {
      c.copy(cSand).lerp(cGrassA, smoothstep(1.15, 2.3, h));
      c.lerp(cGrassB, 0.25 + 0.35 * (0.5 + 0.5 * noise));
      c.lerp(cRock, smoothstep(4.8, 6.5, h));
    }
    const v = 0.94 + 0.10 * (0.5 + 0.5 * Math.sin(x * 2.9 + z * 3.7 + Math.sin(x * 0.8) * 2.0));
    c.multiplyScalar(v);
    colors[i * 3] = c.r; colors[i * 3 + 1] = c.g; colors[i * 3 + 2] = c.b;
  }
  islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  islandGeo.computeVertexNormals();
}
const island = new THREE.Mesh(
  islandGeo,
  new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 })
);
island.receiveShadow = true;
island.castShadow = true;
scene.add(island);

/* rocks */
const rockMat = new THREE.MeshStandardMaterial({ color: '#8a8378', roughness: 0.95, flatShading: true });
const rockData = [
  { a: 0.4, r: 14.8, s: 1.15 }, { a: 1.5, r: 15.6, s: 0.75 }, { a: 2.4, r: 13.9, s: 0.95 },
  { a: 3.3, r: 15.2, s: 0.6 }, { a: 4.4, r: 14.2, s: 1.0 }, { a: 5.3, r: 16.1, s: 0.7 },
];
for (const rd of rockData) {
  const x = Math.cos(rd.a) * rd.r, z = Math.sin(rd.a) * rd.r;
  const rock = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), rockMat);
  rock.position.set(x, islandHeight(x, z) + rd.s * 0.1, z);
  rock.scale.set(rd.s, rd.s * 0.62, rd.s * 1.15);
  rock.rotation.y = rd.a * 2.3;
  rock.castShadow = true;
  rock.receiveShadow = true;
  scene.add(rock);
}

/* ================= palms ================= */
const trunkMat = new THREE.MeshStandardMaterial({ color: '#6e4a2e', roughness: 0.95 });
const coconutMat = new THREE.MeshStandardMaterial({ color: '#5d3f26', roughness: 0.9 });

const PALM_COUNT = 6;
const LEAVES_PER_PALM = 8;
interface LeafData {
  tip: THREE.Vector3;
  yaw: number; tilt: number; phase: number; scale: number; palmPhase: number;
}
const leafData: LeafData[] = [];

const palmDefs = [
  { r: 4.6, a: 0.6 }, { r: 6.8, a: 1.85 }, { r: 5.2, a: 2.7 },
  { r: 8.8, a: 3.55 }, { r: 7.2, a: 4.6 }, { r: 10.2, a: 5.5 },
];

for (let i = 0; i < PALM_COUNT; i++) {
  const def = palmDefs[i];
  const px = Math.cos(def.a) * def.r;
  const pz = Math.sin(def.a) * def.r;
  const baseY = islandHeight(px, pz) - 0.15;
  const h = 3.0 + hash(i * 3.7 + 1.3) * 0.7;
  const leanAng = hash(i * 7.3 + 0.7) * Math.PI * 2;
  const lean = 0.45 + hash(i * 5.1 + 2.9) * 0.55;
  const base = new THREE.Vector3(px, baseY, pz);
  const tip = new THREE.Vector3(px + Math.cos(leanAng) * lean, baseY + h, pz + Math.sin(leanAng) * lean);
  const control = new THREE.Vector3(
    px + Math.cos(leanAng) * lean * 0.35, baseY + h * 0.62, pz + Math.sin(leanAng) * lean * 0.35
  );
  const curve = new THREE.QuadraticBezierCurve3(base, control, tip);
  const tube = new THREE.TubeGeometry(curve, 12, 0.15, 7, false);
  const trunk = new THREE.Mesh(tube, trunkMat);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);

  for (let j = 0; j < 2; j++) {
    const coco = new THREE.Mesh(new THREE.SphereGeometry(0.15, 8, 6), coconutMat);
    coco.position.set(
      tip.x + (hash(i * 13 + j * 7) - 0.5) * 0.4,
      tip.y - 0.18,
      tip.z + (hash(i * 17 + j * 11) - 0.5) * 0.4
    );
    coco.castShadow = true;
    scene.add(coco);
  }

  const palmPhase = hash(i * 11.3 + 4.1) * Math.PI * 2;
  for (let l = 0; l < LEAVES_PER_PALM; l++) {
    leafData.push({
      tip,
      yaw: (l / LEAVES_PER_PALM) * Math.PI * 2 + hash(i * 17 + l * 5.5) * 0.5,
      tilt: 0.78 + hash(i * 23 + l * 7.7) * 0.42,
      phase: hash(i * 29 + l * 3.1) * Math.PI * 2,
      scale: 0.85 + hash(i * 37 + l * 9.9) * 0.35,
      palmPhase,
    });
  }
}

function buildLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(1.0, 2.3, 1, 9);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const colors: number[] = [];
  const cBase = new THREE.Color('#1e6b2f');
  const cTip = new THREE.Color('#6fd14f');
  const tmp = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const t = THREE.MathUtils.clamp((y + 1.15) / 2.3, 0, 1);
    const widthFactor = Math.sin(Math.PI * (0.12 + 0.83 * t));
    pos.setX(i, x * 0.62 * Math.max(widthFactor, 0.0001));
    pos.setZ(i, 1.25 * t * t);
    tmp.copy(cBase).lerp(cTip, Math.pow(t, 0.75));
    colors.push(tmp.r, tmp.g, tmp.b);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geo.translate(0, 1.15, 0);
  geo.computeVertexNormals();
  return geo;
}

const leafMat = new THREE.MeshStandardMaterial({
  vertexColors: true, roughness: 0.75, metalness: 0.0,
  side: THREE.DoubleSide, shadowSide: THREE.FrontSide,
});
const leavesMesh = new THREE.InstancedMesh(buildLeafGeometry(), leafMat, leafData.length);
leavesMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leavesMesh.castShadow = true;
leavesMesh.receiveShadow = true;
leavesMesh.frustumCulled = false;
scene.add(leavesMesh);

/* ================= boat ================= */
const hullMat = new THREE.MeshStandardMaterial({ color: '#efe8db', roughness: 0.4, metalness: 0.08 });
const deckMat = new THREE.MeshStandardMaterial({ color: '#caa36f', roughness: 0.8 });
const rimMat = new THREE.MeshStandardMaterial({ color: '#5f3d24', roughness: 0.7 });
const mastMat = new THREE.MeshStandardMaterial({ color: '#54371f', roughness: 0.7 });
const sailMat = new THREE.MeshStandardMaterial({ color: '#f6efdc', roughness: 0.92, side: THREE.DoubleSide, shadowSide: THREE.FrontSide });
const cabinMat = new THREE.MeshStandardMaterial({ color: '#f2ede0', roughness: 0.6 });
const roofMat = new THREE.MeshStandardMaterial({ color: '#cf6a44', roughness: 0.6 });
const flagMat = new THREE.MeshStandardMaterial({ color: '#e4573d', roughness: 0.85, side: THREE.DoubleSide });

const boat = new THREE.Group();
boat.rotation.order = 'YXZ';

function addBoatMesh(geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  boat.add(m);
  return m;
}

// hull: bottom half of a lathed ellipsoid
const hullPts: THREE.Vector2[] = [];
{
  const segN = 26;
  for (let i = 0; i <= segN; i++) {
    const t = i / segN;
    const r = Math.max(Math.pow(Math.sin(Math.PI * t), 0.62), 0.02);
    hullPts.push(new THREE.Vector2(r, (t - 0.5) * 3.9));
  }
}
const hullGeo = new THREE.LatheGeometry(hullPts, 26, -Math.PI / 2, Math.PI);
hullGeo.rotateX(Math.PI / 2);
hullGeo.scale(0.55, 0.6, 1.0);
const hull = addBoatMesh(hullGeo, hullMat, 0, 0.55, 0);
hull.receiveShadow = true;

// deck
const deckGeo = new THREE.CircleGeometry(1, 26);
deckGeo.rotateX(-Math.PI / 2);
deckGeo.scale(0.47, 1, 1.55);
addBoatMesh(deckGeo, deckMat, 0, 0.50, 0);

// gunwale rim
const rimGeo = new THREE.TorusGeometry(1, 0.06, 10, 40);
rimGeo.rotateX(Math.PI / 2);
rimGeo.scale(0.52, 1, 1.62);
addBoatMesh(rimGeo, rimMat, 0, 0.55, 0);

// cabin + roof
addBoatMesh(new THREE.BoxGeometry(0.72, 0.42, 0.85), cabinMat, 0, 0.71, -0.8);
const roofGeo = new THREE.CylinderGeometry(0.21, 0.21, 0.8, 12);
roofGeo.rotateX(Math.PI / 2);
addBoatMesh(roofGeo, roofMat, 0, 0.92, -0.8);

// mast + boom
addBoatMesh(new THREE.CylinderGeometry(0.055, 0.075, 2.44, 10), mastMat, 0, 1.72, 0.35);
const boomGeo = new THREE.CylinderGeometry(0.045, 0.045, 1.45, 8);
boomGeo.rotateX(Math.PI / 2);
addBoatMesh(boomGeo, mastMat, 0, 1.20, -0.375);

// mainsail (aft of mast)
const mainShape = new THREE.Shape();
mainShape.moveTo(0, 0);
mainShape.lineTo(0, 1.42);
mainShape.lineTo(1.25, 0.06);
mainShape.closePath();
const mainsailGeo = new THREE.ShapeGeometry(mainShape);
mainsailGeo.rotateY(Math.PI / 2);
addBoatMesh(mainsailGeo, sailMat, 0, 1.24, 0.35);

// jib (forward of mast)
const jibShape = new THREE.Shape();
jibShape.moveTo(0, 0.05);
jibShape.lineTo(0, 1.62);
jibShape.lineTo(-1.5, 0.08);
jibShape.closePath();
const jibGeo = new THREE.ShapeGeometry(jibShape);
jibGeo.rotateY(Math.PI / 2);
addBoatMesh(jibGeo, sailMat, 0, 0.60, 0.35);

// flag
const flagShape = new THREE.Shape();
flagShape.moveTo(0, 0);
flagShape.lineTo(0.5, 0.11);
flagShape.lineTo(0, 0.24);
flagShape.closePath();
const flagGeo = new THREE.ShapeGeometry(flagShape);
flagGeo.rotateY(Math.PI / 2);
const flagMesh = addBoatMesh(flagGeo, flagMat, 0, 2.70, 0.35);

boat.position.set(13.5, 0, 14.5);
scene.add(boat);

/* soft blob shadow under the boat */
const blobCanvas = document.createElement('canvas');
blobCanvas.width = blobCanvas.height = 128;
{
  const g = blobCanvas.getContext('2d')!;
  const rg = g.createRadialGradient(64, 64, 4, 64, 64, 62);
  rg.addColorStop(0, 'rgba(0,0,0,0.50)');
  rg.addColorStop(0.6, 'rgba(0,0,0,0.28)');
  rg.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = rg;
  g.fillRect(0, 0, 128, 128);
}
const blobTex = new THREE.CanvasTexture(blobCanvas);
blobTex.colorSpace = THREE.SRGBColorSpace;
const blobGroup = new THREE.Group();
const blobGeo = new THREE.PlaneGeometry(2.9, 4.9);
blobGeo.rotateX(-Math.PI / 2);
const blob = new THREE.Mesh(blobGeo, new THREE.MeshBasicMaterial({
  map: blobTex, transparent: true, depthWrite: false, opacity: 0.85,
}));
blob.renderOrder = 1;
blobGroup.add(blob);
scene.add(blobGroup);

/* ================= controls / resize ================= */
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.05;
controls.enablePan = false;
controls.minDistance = 18;
controls.maxDistance = 140;
controls.maxPolarAngle = 1.42;
controls.update();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ================= exports ================= */
let waveTime = 0;
(window as any).__ocean = { heightAt, time: () => waveTime };
(window as any).__boat = boat;
(window as any).__leaves = leavesMesh;
(window as any).__island = island;
(window as any).__sun = sun;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

/* ================= animation loop ================= */
const clock = new THREE.Clock();
const dummy = new THREE.Object3D();
let ready = false;

function tick() {
  const delta = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;
  waveTime += delta;
  oceanMat.uniforms.uTime.value = waveTime;

  // ---- boat: float on waves, tilt to slope ----
  const bx = 13.5 + Math.sin(t * 0.05) * 1.0;
  const bz = 14.5 + Math.cos(t * 0.037) * 0.9;
  const yaw = 0.83 + Math.sin(t * 0.062) * 0.22;
  const fwdX = Math.sin(yaw), fwdZ = Math.cos(yaw);
  const rgtX = Math.cos(yaw), rgtZ = -Math.sin(yaw);

  const hC = heightAt(bx, bz, waveTime);
  const hF = heightAt(bx + fwdX * 1.5, bz + fwdZ * 1.5, waveTime);
  const hB = heightAt(bx - fwdX * 1.5, bz - fwdZ * 1.5, waveTime);
  const hR = heightAt(bx + rgtX * 0.8, bz + rgtZ * 0.8, waveTime);
  const hL = heightAt(bx - rgtX * 0.8, bz - rgtZ * 0.8, waveTime);

  boat.position.set(bx, hC + 0.02, bz);
  boat.rotation.y = yaw;
  boat.rotation.x = Math.atan2(hB - hF, 3.0);
  boat.rotation.z = Math.atan2(hR - hL, 1.6);
  flagMesh.rotation.y = 0.4 + Math.sin(t * 6.5) * 0.3;

  blobGroup.position.set(bx, hC + 0.05, bz);
  blobGroup.rotation.y = yaw;

  // ---- palm leaves: instanced, swaying in the wind ----
  let k = 0;
  for (const L of leafData) {
    const gust = Math.sin(t * 0.55 + L.palmPhase) * 0.22;
    const sway = Math.sin(t * 1.7 + L.phase) * 0.10 + Math.sin(t * 0.9 + L.phase * 1.7) * 0.06;
    dummy.position.set(L.tip.x, L.tip.y + 0.05, L.tip.z);
    dummy.rotation.set(
      L.tilt + gust * 0.55 + sway,
      L.yaw,
      Math.sin(t * 1.3 + L.phase) * 0.12,
      'YXZ'
    );
    dummy.scale.setScalar(L.scale);
    dummy.updateMatrix();
    leavesMesh.setMatrixAt(k++, dummy.matrix);
  }
  leavesMesh.instanceMatrix.needsUpdate = true;

  controls.update();
  renderer.render(scene, camera);
  if (!ready) {
    (window as any).__ready = true;
    ready = true;
  }
}
renderer.setAnimationLoop(tick);
```