```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ============================= Physics constants =============================
const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const BURN_TIME = 200;
const T_LIFTOFF = 1.3 * M0 * G0;
const PAD_TOP = 2.5;

// ============================= Renderer / Scene =============================
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xd7e4ee, 1.5e-4);

const camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, 0.5, 2.2e7);
const CAM_PAD_POS = new THREE.Vector3(30, 3.0, 62);
camera.position.copy(CAM_PAD_POS);

// ============================= Lights =============================
const sunDir = new THREE.Vector3(0.55, 0.72, 0.42).normalize();
const sun = new THREE.DirectionalLight(0xfff1dd, 3.0);
sun.position.copy(sunDir).multiplyScalar(1600);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -170;
sun.shadow.camera.right = 170;
sun.shadow.camera.top = 170;
sun.shadow.camera.bottom = -170;
sun.shadow.camera.near = 200;
sun.shadow.camera.far = 4500;
sun.shadow.bias = -0.00025;
sun.shadow.normalBias = 0.4;
scene.add(sun);
scene.add(sun.target);

scene.add(new THREE.HemisphereLight(0xbfd6ee, 0x51523f, 0.55));
scene.add(new THREE.AmbientLight(0xffffff, 0.12));

// ============================= Canvas helpers =============================
function makeCanvas(w: number, h: number): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const x = c.getContext('2d')!;
  return [c, x];
}

function makeSoftTexture(size: number, stops: [number, string][]): THREE.CanvasTexture {
  const [c, x] = makeCanvas(size, size);
  const g = x.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  for (const [o, col] of stops) g.addColorStop(o, col);
  x.fillStyle = g;
  x.fillRect(0, 0, size, size);
  return new THREE.CanvasTexture(c);
}

const softTex = makeSoftTexture(128, [[0, 'rgba(255,255,255,1)'], [0.4, 'rgba(255,255,255,0.55)'], [0.72, 'rgba(255,255,255,0.14)'], [1, 'rgba(255,255,255,0)']]);
const flameTex = makeSoftTexture(128, [[0, 'rgba(255,255,250,1)'], [0.22, 'rgba(255,236,180,0.9)'], [0.55, 'rgba(255,150,60,0.42)'], [1, 'rgba(255,120,40,0)']]);
const starTex = makeSoftTexture(32, [[0, 'rgba(255,255,255,1)'], [0.5, 'rgba(255,255,255,0.6)'], [1, 'rgba(255,255,255,0)']]);

function makeFlag(x: CanvasRenderingContext2D, fx: number, fy: number, fw: number, fh: number) {
  for (let i = 0; i < 7; i++) {
    x.fillStyle = i % 2 === 0 ? '#c43a3a' : '#f5f2ec';
    x.fillRect(fx, fy + (i / 7) * fh, fw, fh / 7 + 1);
  }
  x.fillStyle = '#1d3557';
  x.fillRect(fx, fy, fw * 0.45, fh * 0.55);
  x.fillStyle = '#f5f2ec';
  for (let r = 0; r < 3; r++) for (let col = 0; col < 4; col++) {
    x.beginPath();
    x.arc(fx + fw * 0.08 + col * fw * 0.11, fy + fh * 0.10 + r * fh * 0.17, Math.max(fw * 0.02, 2.5), 0, Math.PI * 2);
    x.fill();
  }
}

function makeBodyTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(2048, 2048);
  x.fillStyle = '#f2f3f5';
  x.fillRect(0, 0, 2048, 2048);
  x.strokeStyle = 'rgba(110,116,128,0.16)';
  x.lineWidth = 3;
  for (let i = 0; i < 12; i++) {
    const px = (i / 12) * 2048;
    x.beginPath(); x.moveTo(px, 0); x.lineTo(px, 2048); x.stroke();
  }
  x.strokeStyle = 'rgba(110,116,128,0.12)';
  x.lineWidth = 2;
  for (let i = 1; i < 10; i++) {
    const py = (i / 10) * 2048;
    x.beginPath(); x.moveTo(0, py); x.lineTo(2048, py); x.stroke();
  }
  makeFlag(x, 1024 - 75, 400, 150, 108);
  x.save();
  x.translate(1024, 1400);
  x.rotate(-Math.PI / 2);
  x.fillStyle = '#191b20';
  x.font = '800 150px Arial, Helvetica, sans-serif';
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.fillText('FALCON 9', 0, 0);
  x.restore();
  x.save();
  x.translate(1024, 1620);
  x.rotate(-Math.PI / 2);
  x.fillStyle = '#4a4f58';
  x.font = '600 40px Arial, sans-serif';
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.fillText('CAPE CANAVERAL', 0, 0);
  x.restore();
  const grad = x.createLinearGradient(0, 1880, 0, 2048);
  grad.addColorStop(0, 'rgba(20,22,26,0)');
  grad.addColorStop(1, 'rgba(20,22,26,0.85)');
  x.fillStyle = grad;
  x.fillRect(0, 1880, 2048, 168);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return t;
}

function makeConcreteTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(256, 256);
  x.fillStyle = '#a8a49b'; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1600; i++) {
    x.fillStyle = Math.random() < 0.5 ? 'rgba(60,60,60,0.07)' : 'rgba(255,255,255,0.07)';
    x.fillRect(Math.random() * 256, Math.random() * 256, 2, 2);
  }
  x.strokeStyle = 'rgba(50,50,52,0.35)';
  x.lineWidth = 2;
  x.strokeRect(0, 0, 256, 256);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

function makeLandTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(2048, 2048);
  x.fillStyle = '#5d6f38';
  x.fillRect(0, 0, 2048, 2048);
  const patchColors = ['#687b40', '#4d6130', '#77804b', '#6f6a45', '#55683c'];
  for (let i = 0; i < 420; i++) {
    x.fillStyle = patchColors[(Math.random() * patchColors.length) | 0];
    x.globalAlpha = 0.25 + Math.random() * 0.3;
    const rx = 30 + Math.random() * 200, ry = 20 + Math.random() * 130;
    x.beginPath();
    x.ellipse(Math.random() * 2048, Math.random() * 2048, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    x.fill();
  }
  x.globalAlpha = 1;
  for (let i = 0; i < 6000; i++) {
    x.fillStyle = Math.random() < 0.5 ? 'rgba(40,52,26,0.25)' : 'rgba(140,150,110,0.22)';
    x.fillRect(Math.random() * 2048, Math.random() * 2048, 2.5, 2.5);
  }
  // gravel apron around pad (world x in [-110,110], z in [-110,110])
  const ax = 1024 - 11, ay = 214 - 17;
  x.fillStyle = '#7a776f';
  x.fillRect(ax, ay, 22, 34);
  // roads along x (world z = 250 and z = -620)
  for (const [wz, halfW, color] of [[250, 15, '#3f4247'], [-620, 11, '#3f4247']] as [number, number, string][]) {
    const py = ((wz + 1400) / 13400) * 2048;
    x.fillStyle = color;
    x.fillRect(0, py - halfW / 13400 * 2048, 2048, (halfW * 2 / 13400) * 2048);
    x.fillStyle = 'rgba(210,210,210,0.8)';
    x.fillRect(0, py - 1, 2048, 1.2);
  }
  // vertical road along x = 330
  const rpx = ((330 + 12000) / 24000) * 2048;
  x.fillStyle = '#3f4247';
  x.fillRect(rpx - 2, 0, 4, 2048);
  x.fillStyle = 'rgba(210,210,210,0.7)';
  x.fillRect(rpx - 0.6, 0, 1.1, 2048);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return t;
}

function makeEarthTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(1024, 256);
  x.fillStyle = '#2b5a76';
  x.fillRect(0, 0, 1024, 256);
  const cols = ['#3f6034', '#4a6a3c', '#7a6a45', '#2f5230'];
  for (let i = 0; i < 170; i++) {
    x.fillStyle = cols[(Math.random() * cols.length) | 0];
    x.globalAlpha = 0.6;
    x.beginPath();
    x.ellipse(Math.random() * 1024, Math.random() * 256, 8 + Math.random() * 44, 5 + Math.random() * 22, 0, 0, Math.PI * 2);
    x.fill();
  }
  x.globalAlpha = 1;
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ============================= World meshes =============================
// Earth sphere (curvature of the world)
const earth = new THREE.Mesh(
  new THREE.SphereGeometry(R_EARTH, 48, 32),
  new THREE.MeshStandardMaterial({ map: makeEarthTexture(), roughness: 0.9, metalness: 0.02 })
);
earth.position.set(0, -R_EARTH, 0);
scene.add(earth);

// Land plane (Florida scrub), covers z from -1400 (coast) to +12000
const land = new THREE.Mesh(
  new THREE.PlaneGeometry(24000, 13400),
  new THREE.MeshStandardMaterial({ map: makeLandTexture(), roughness: 0.96, metalness: 0 })
);
land.rotation.x = -Math.PI / 2;
land.position.set(0, 0, 5300);
land.receiveShadow = true;
scene.add(land);

// Sand strip along coast
const sand = new THREE.Mesh(
  new THREE.PlaneGeometry(24000, 260),
  new THREE.MeshStandardMaterial({ color: 0xcbbd93, roughness: 0.95 })
);
sand.rotation.x = -Math.PI / 2;
sand.position.set(0, 0.05, -1270);
sand.receiveShadow = true;
scene.add(sand);

// Atlantic Ocean
const ocean = new THREE.Mesh(
  new THREE.PlaneGeometry(24000, 14600),
  new THREE.MeshPhongMaterial({ color: 0x1a4a66, specular: 0x8fb8d0, shininess: 160 })
);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -0.3, -8700);
scene.add(ocean);

// ---------------- Pad ----------------
const padMat = new THREE.MeshStandardMaterial({ map: makeConcreteTexture(), roughness: 0.9, metalness: 0.02 });
const padGeo = new THREE.BoxGeometry(18, PAD_TOP, 48);
const padL = new THREE.Mesh(padGeo, padMat);
padL.position.set(-15, PAD_TOP / 2, 0);
padL.castShadow = true; padL.receiveShadow = true;
const padR = new THREE.Mesh(padGeo, padMat);
padR.position.set(15, PAD_TOP / 2, 0);
padR.castShadow = true; padR.receiveShadow = true;
scene.add(padL); scene.add(padR);

// dark flame-trench interior
const trenchBox = new THREE.Mesh(
  new THREE.BoxGeometry(11.6, 2.7, 46),
  new THREE.MeshStandardMaterial({ color: 0x1d1e22, roughness: 0.95 })
);
trenchBox.position.set(0, 1.25, 0);
scene.add(trenchBox);

// hold-down ring around rocket base
const holdRing = new THREE.Mesh(
  new THREE.CylinderGeometry(2.65, 2.85, 0.3, 32),
  new THREE.MeshStandardMaterial({ color: 0x2e3034, roughness: 0.6, metalness: 0.4 })
);
holdRing.position.set(0, PAD_TOP + 0.15, 0);
holdRing.castShadow = true; holdRing.receiveShadow = true;
scene.add(holdRing);

// ---------------- Launch tower (lattice umbilical) ----------------
function buildTower(): THREE.Group {
  const g = new THREE.Group();
  const H = 88;
  const steel = new THREE.MeshStandardMaterial({ color: 0xc9c6be, roughness: 0.55, metalness: 0.45 });
  const steelDark = new THREE.MeshStandardMaterial({ color: 0x8f8d86, roughness: 0.6, metalness: 0.4 });
  const postGeo = new THREE.BoxGeometry(0.38, H, 0.38);
  for (const [px, pz] of [[-2.6, -2.6], [2.6, -2.6], [-2.6, 2.6], [2.6, 2.6]] as [number, number][]) {
    const p = new THREE.Mesh(postGeo, steel);
    p.position.set(px, H / 2, pz);
    p.castShadow = true;
    g.add(p);
  }
  const ringGeoX = new THREE.BoxGeometry(5.6, 0.3, 0.3);
  const ringGeoZ = new THREE.BoxGeometry(0.3, 0.3, 5.6);
  const diagGeo = new THREE.BoxGeometry(0.17, 8.4, 0.17);
  for (let level = 1; level <= 14; level++) {
    const y = level * 6;
    for (const pz of [-2.6, 2.6]) {
      const b = new THREE.Mesh(ringGeoX, steelDark);
      b.position.set(0, y, pz); b.castShadow = true; g.add(b);
    }
    for (const px of [-2.6, 2.6]) {
      const b = new THREE.Mesh(ringGeoZ, steelDark);
      b.position.set(px, y, 0); g.add(b);
    }
    const ang = Math.atan2(5.2, 6);
    const d1 = new THREE.Mesh(diagGeo, steelDark); d1.position.set(0, y - 3, 2.6); d1.rotation.z = ang; d1.castShadow = true; g.add(d1);
    const d2 = new THREE.Mesh(diagGeo, steelDark); d2.position.set(0, y - 3, -2.6); d2.rotation.z = -ang; g.add(d2);
    const d3 = new THREE.Mesh(diagGeo, steelDark); d3.position.set(2.6, y - 3, 0); d3.rotation.x = ang; g.add(d3);
    const d4 = new THREE.Mesh(diagGeo, steelDark); d4.position.set(-2.6, y - 3, 0); d4.rotation.x = -ang; g.add(d4);
  }
  const top = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.9, 6.4), steelDark);
  top.position.y = H + 0.45; top.castShadow = true; g.add(top);
  const crane = new THREE.Mesh(new THREE.BoxGeometry(9, 0.7, 0.7), steel);
  crane.position.set(-3.5, H + 1.6, 0); crane.castShadow = true; g.add(crane);
  // umbilical arms toward the rocket (world -x direction)
  for (const y of [40, 58]) {
    const arm = new THREE.Mesh(new THREE.BoxGeometry(8.5, 1.7, 1.0), steel);
    arm.position.set(-6.4, y, 0); arm.castShadow = true; g.add(arm);
    const head = new THREE.Mesh(new THREE.BoxGeometry(1.2, 2.6, 1.6), steelDark);
    head.position.set(-10.4, y, 0); head.castShadow = true; g.add(head);
  }
  const base = new THREE.Mesh(new THREE.BoxGeometry(7.5, 1.2, 7.5), steelDark);
  base.position.y = 0.6; base.castShadow = true; base.receiveShadow = true; g.add(base);
  g.position.set(13, PAD_TOP, 0);
  return g;
}
scene.add(buildTower());

// ---------------- Lightning-protection masts ----------------
function buildMast(px: number, pz: number): THREE.Group {
  const g = new THREE.Group();
  const H = 74;
  const steel = new THREE.MeshStandardMaterial({ color: 0x9aa0a6, roughness: 0.5, metalness: 0.6 });
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.55, H, 8), steel);
  mast.position.y = H / 2; mast.castShadow = true; g.add(mast);
  const tip = new THREE.Mesh(
    new THREE.SphereGeometry(0.55, 12, 8),
    new THREE.MeshStandardMaterial({ color: 0xfff2c8, roughness: 0.4, emissive: 0xffd27a, emissiveIntensity: 0.8 })
  );
  tip.position.y = H + 0.3; g.add(tip);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + 0.5;
    const anchor = new THREE.Vector3(Math.sin(a) * 26, 0, Math.cos(a) * 26);
    const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, H * 0.92, 0), anchor]);
    const line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0x3a3d42, transparent: true, opacity: 0.85 }));
    g.add(line);
    const blk = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.6, 1.1), new THREE.MeshStandardMaterial({ color: 0x8a877f, roughness: 0.9 }));
    blk.position.set(anchor.x, 0.3, anchor.z); blk.castShadow = true; g.add(blk);
  }
  g.position.set(px, 0, pz);
  return g;
}
scene.add(buildMast(-56, -38));
scene.add(buildMast(52, -52));
scene.add(buildMast(-48, 46));
scene.add(buildMast(60, 42));

// ---------------- Buildings ----------------
const palette = [0xcfc9bc, 0xb8b2a4, 0xd9d2c4, 0xb3a898, 0xa9a294, 0xc4c0b2];
let placed = 0, attempts = 0;
while (placed < 18 && attempts < 300) {
  attempts++;
  const bx = (Math.random() - 0.5) * 3400;
  const bz = -1000 + Math.random() * 4800;
  if (Math.hypot(bx, bz) < 170) continue;
  if (Math.abs(bz - 250) < 45) continue;
  if (Math.abs(bz + 620) < 45) continue;
  if (Math.abs(bx - 330) < 45) continue;
  const w = 18 + Math.random() * 30, d = 16 + Math.random() * 28, hgt = 7 + Math.random() * 18;
  const col = palette[(Math.random() * palette.length) | 0];
  const b = new THREE.Mesh(
    new THREE.BoxGeometry(w, hgt, d),
    new THREE.MeshStandardMaterial({ color: col, roughness: 0.85, metalness: 0.05 })
  );
  b.position.set(bx, hgt / 2, bz);
  b.rotation.y = (Math.random() - 0.5) * 0.5;
  b.castShadow = true; b.receiveShadow = true;
  scene.add(b);
  placed++;
}
// hangars
const hangar = new THREE.Mesh(
  new THREE.BoxGeometry(110, 20, 48),
  new THREE.MeshStandardMaterial({ color: 0xd8d4c8, roughness: 0.6, metalness: 0.25 })
);
hangar.position.set(-650, 10, 950);
hangar.rotation.y = 0.12;
hangar.castShadow = true; hangar.receiveShadow = true;
scene.add(hangar);
const hangar2 = new THREE.Mesh(
  new THREE.BoxGeometry(80, 14, 38),
  new THREE.MeshStandardMaterial({ color: 0xc6c2b6, roughness: 0.7, metalness: 0.2 })
);
hangar2.position.set(840, 7, 1500);
hangar2.rotation.y = -0.08;
hangar2.castShadow = true; hangar2.receiveShadow = true;
scene.add(hangar2);

// ---------------- Vegetation (scrub tufts) ----------------
const tufts = new THREE.InstancedMesh(
  new THREE.SphereGeometry(1, 7, 5),
  new THREE.MeshStandardMaterial({ color: 0x4a5f2e, roughness: 1 }),
  320
);
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _c = new THREE.Color();
const tuftColors = [0x42582c, 0x51683a, 0x5b6e40, 0x3d5230, 0x6a7440];
let placedTuft = 0, att2 = 0;
while (placedTuft < 320 && att2 < 5000) {
  att2++;
  const tx = (Math.random() - 0.5) * 11000;
  const tz = -1300 + Math.random() * 7000;
  if (Math.hypot(tx, tz) < 150) continue;
  if (Math.abs(tz - 250) < 24) continue;
  if (Math.abs(tz + 620) < 26) continue;
  if (Math.abs(tx - 330) < 24) continue;
  const sc = 1.8 + Math.random() * 2.0;
  _p.set(tx, sc * 0.38, tz);
  _s.set(sc, sc * (0.38 + Math.random() * 0.3), sc * (0.8 + Math.random() * 0.4));
  _q.identity();
  _m4.compose(_p, _q, _s);
  tufts.setMatrixAt(placedTuft, _m4);
  _c.setHex(tuftColors[(Math.random() * tuftColors.length) | 0]);
  tufts.setColorAt(placedTuft, _c);
  placedTuft++;
}
tufts.instanceMatrix.needsUpdate = true;
if (tufts.instanceColor) tufts.instanceColor.needsUpdate = true;
tufts.receiveShadow = true;
scene.add(tufts);

// ============================= Sky / Stars =============================
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  uniforms: {
    uAlt: { value: 0 },
    uFogColor: { value: new THREE.Color(0xd7e4ee) },
    uSunDir: { value: sunDir }
  },
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vDir = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    varying vec3 vDir;
    uniform float uAlt;
    uniform vec3 uFogColor;
    uniform vec3 uSunDir;
    void main() {
      vec3 d = normalize(vDir);
      float a = clamp(uAlt / 100000.0, 0.0, 1.0);
      vec3 zen = vec3(0.18, 0.38, 0.78);
      zen = mix(zen, vec3(0.05, 0.11, 0.30), smoothstep(0.0, 0.38, a));
      zen = mix(zen, vec3(0.006, 0.009, 0.035), smoothstep(0.38, 0.75, a));
      zen = mix(zen, vec3(0.0, 0.0, 0.0), smoothstep(0.75, 1.0, a));
      float h = d.y;
      float t = pow(clamp(1.0 - h, 0.0, 1.0), 1.45);
      vec3 col = mix(zen, uFogColor, t);
      col = mix(col, uFogColor * 0.35, smoothstep(0.02, -0.10, h));
      float s = max(dot(d, uSunDir), 0.0);
      col += vec3(1.0, 0.97, 0.88) * pow(s, 2200.0) * 10.0;
      col += vec3(1.0, 0.88, 0.62) * pow(s, 90.0) * 0.45;
      gl_FragColor = vec4(col, 1.0);
    }
  `
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(8e6, 32, 20), skyMat);
sky.frustumCulled = false;
sky.renderOrder = -10;
scene.add(sky);

const starGeo = new THREE.BufferGeometry();
const starCount = 6000;
const sp = new Float32Array(starCount * 3);
let si = 0, sa = 0;
while (si < starCount && sa < 20000) {
  sa++;
  const vx = Math.random() * 2 - 1, vy = Math.random() * 2 - 1, vz = Math.random() * 2 - 1;
  const lenSq = vx * vx + vy * vy + vz * vz;
  if (lenSq > 1 || lenSq < 1e-4) continue;
  const len = Math.sqrt(lenSq);
  const ny = vy / len;
  if (ny < -0.06) continue;
  sp[si * 3] = (vx / len) * 7.2e6; sp[si * 3 + 1] = ny * 7.2e6; sp[si * 3 + 2] = (vz / len) * 7.2e6;
  si++;
}
starGeo.setAttribute('position', new THREE.BufferAttribute(sp, 3));
const starMat = new THREE.PointsMaterial({
  color: 0xffffff, size: 2.1, sizeAttenuation: false,
  map: starTex, transparent: true, opacity: 0,
  depthWrite: false, fog: false, blending: THREE.AdditiveBlending
});
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled = false;
scene.add(stars);

// ============================= Rocket =============================
const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

const bodyTex = makeBodyTexture();
const bodyMat = new THREE.MeshStandardMaterial({ map: bodyTex, roughness: 0.42, metalness: 0.12 });
const bodyMesh = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 49.8, 48, 1, false), bodyMat);
bodyMesh.position.y = 30.3;
bodyMesh.rotation.y = Math.PI + Math.atan2(CAM_PAD_POS.x, CAM_PAD_POS.z);
bodyMesh.castShadow = true;
bodyMesh.receiveShadow = true;
rocketGroup.add(bodyMesh);

const noseMat = new THREE.MeshStandardMaterial({ color: 0xf5f6f8, roughness: 0.35, metalness: 0.1, side: THREE.DoubleSide });
const nosePts: THREE.Vector2[] = [];
const noseH = 11.8;
for (let i = 0; i <= 24; i++) {
  const t = i / 24;
  nosePts.push(new THREE.Vector2(Math.max(1.85 * Math.cos(Math.pow(t, 1.5) * Math.PI / 2), 0.001), t * noseH));
}
const nose = new THREE.Mesh(new THREE.LatheGeometry(nosePts, 40), noseMat);
nose.position.y = 58.2;
nose.castShadow = true;
rocketGroup.add(nose);

const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 8), new THREE.MeshBasicMaterial({ color: 0xff3020 }));
beacon.position.y = 70.15;
rocketGroup.add(beacon);

const interMat = new THREE.MeshStandardMaterial({ color: 0x3a3e45, roughness: 0.55, metalness: 0.35 });
const inter = new THREE.Mesh(new THREE.CylinderGeometry(1.88, 1.88, 3.0, 48), interMat);
inter.position.y = 56.7;
inter.castShadow = true;
rocketGroup.add(inter);
const ringMat = new THREE.MeshStandardMaterial({ color: 0x25272c, roughness: 0.5, metalness: 0.5 });
for (const ry of [55.35, 57.85]) {
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1.9, 0.10, 10, 48), ringMat);
  ring.rotation.x = Math.PI / 2;
  ring.position.y = ry;
  rocketGroup.add(ring);
}

const bay = new THREE.Mesh(
  new THREE.CylinderGeometry(1.92, 1.92, 3.2, 40),
  new THREE.MeshStandardMaterial({ color: 0x2c2f34, roughness: 0.5, metalness: 0.55 })
);
bay.position.y = 3.8;
bay.castShadow = true;
rocketGroup.add(bay);

const nozzleGeo = new THREE.CylinderGeometry(0.34, 0.78, 2.3, 18, 1, true);
const nozzleMat = new THREE.MeshStandardMaterial({ color: 0x55565c, metalness: 0.9, roughness: 0.32, side: THREE.DoubleSide });
for (let i = 0; i < 7; i++) {
  const nozzle = new THREE.Mesh(nozzleGeo, nozzleMat);
  if (i === 0) nozzle.position.set(0, 1.15, 0);
  else {
    const a = ((i - 1) / 6) * Math.PI * 2;
    nozzle.position.set(Math.sin(a) * 1.05, 1.15, Math.cos(a) * 1.05);
  }
  nozzle.castShadow = true;
  rocketGroup.add(nozzle);
}

// Plume (additive, Mach-diamond-ish shader)
const plumeGeo = new THREE.CylinderGeometry(1.0, 2.6, 1, 24, 12, true);
plumeGeo.translate(0, -0.5, 0);
const plumeMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  uniforms: {
    uTime: { value: 0 },
    uFlicker: { value: 1 },
    uAlpha: { value: 0.9 },
    uBands: { value: 1 }
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    varying vec2 vUv;
    uniform float uTime;
    uniform float uFlicker;
    uniform float uAlpha;
    uniform float uBands;
    void main() {
      float t = vUv.y; // 1 = nozzle, 0 = far end
      float band = 0.5 + 0.5 * sin((1.0 - t) * 44.0 - uTime * 26.0);
      band *= smoothstep(0.45, 0.9, t) * uBands;
      vec3 hot = vec3(1.0, 0.96, 0.84);
      vec3 mid = vec3(1.0, 0.52, 0.10);
      vec3 cold = vec3(0.78, 0.26, 0.05);
      vec3 col = mix(cold, mid, smoothstep(0.0, 0.62, t));
      col = mix(col, hot, smoothstep(0.45, 0.95, t));
      col *= 2.3 * uFlicker;
      col += hot * band * 1.9;
      float alpha = uAlpha * (0.30 + 0.70 * t) * (0.8 + 0.2 * band) * uFlicker;
      gl_FragColor = vec4(col, alpha);
    }
  `
});
const plume = new THREE.Mesh(plumeGeo, plumeMat);
plume.visible = false;
plume.renderOrder = 20;
rocketGroup.add(plume);

// Blinding white-yellow core sprite at the nozzles
const coreMat = new THREE.SpriteMaterial({ map: flameTex, color: 0xffffff, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
const coreSprite = new THREE.Sprite(coreMat);
coreSprite.position.set(0, -1.4, 0);
coreSprite.scale.setScalar(7);
coreSprite.visible = false;
coreSprite.renderOrder = 21;
rocketGroup.add(coreSprite);

// Engine light
const engineLight = new THREE.PointLight(0xff9d4d, 0, 520, 2);
engineLight.position.set(0, -3.2, 0);
rocketGroup.add(engineLight);

// Trench glow (lights pad at ignition)
const trenchGlowMat = new THREE.SpriteMaterial({ map: flameTex, color: 0xffd9a0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
const trenchGlow = new THREE.Sprite(trenchGlowMat);
trenchGlow.position.set(0, PAD_TOP + 0.3, 0);
trenchGlow.scale.set(17, 17, 1);
trenchGlow.visible = false;
scene.add(trenchGlow);

// ============================= Clouds =============================
interface Cloud {
  spr: THREE.Sprite; mat: THREE.SpriteMaterial;
  life: number; maxLife: number;
  vx: number; vy: number; vz: number;
  s0: number; s1: number; op: number;
  active: boolean;
}
const clouds: Cloud[] = [];
for (let i = 0; i < 260; i++) {
  const mat = new THREE.SpriteMaterial({ map: softTex, color: 0xf3f4f5, transparent: true, opacity: 0, depthWrite: false, fog: true });
  const spr = new THREE.Sprite(mat);
  spr.visible = false;
  spr.scale.set(10, 10, 1);
  scene.add(spr);
  clouds.push({ spr, mat, life: 0, maxLife: 12, vx: 0, vy: 0, vz: 0, s0: 8, s1: 60, op: 0.45, active: false });
}
let cloudAcc = 0;

function spawnCloud() {
  const c = clouds.find(cc => !cc.active);
  if (!c) return;
  const side = Math.random() < 0.5 ? -1 : 1;
  c.active = true;
  c.life = 0;
  c.maxLife = 10 + Math.random() * 7;
  c.vx = (Math.random() - 0.5) * 5;
  c.vy = 1.2 + Math.random() * 2.2;
  c.vz = side * (9 + Math.random() * 13);
  c.spr.position.set(simX + (Math.random() - 0.5) * 7, PAD_TOP + 0.6 + Math.random() * 3, simZ + side * (16 + Math.random() * 7));
  c.s0 = 8 + Math.random() * 8;
  c.s1 = 46 + Math.random() * 34;
  c.op = 0.40 + Math.random() * 0.18;
  c.spr.visible = true;
}

function updateClouds(dt: number) {
  for (const c of clouds) {
    if (!c.active) continue;
    c.life += dt;
    if (c.life >= c.maxLife) { c.active = false; c.spr.visible = false; continue; }
    const t01 = c.life / c.maxLife;
    c.vy = Math.min(c.vy + 0.55 * dt, 6.5);
    c.vx = c.vx + (1.5 - c.vx) * 0.10 * dt;
    c.vz = c.vz + (0 - c.vz) * 0.11 * dt;
    c.spr.position.x += c.vx * dt;
    c.spr.position.y += c.vy * dt;
    c.spr.position.z += c.vz * dt;
    const eased = 1 - Math.pow(1 - t01, 2);
    const sc = c.s0 + (c.s1 - c.s0) * eased;
    c.spr.scale.set(sc, sc, 1);
    const fadeIn = Math.min(1, t01 / 0.14);
    const fadeOut = 1 - Math.min(1, Math.max(0, (t01 - 0.55) / 0.45));
    c.mat.opacity = c.op * fadeIn * fadeOut;
  }
}

function clearClouds() {
  for (const c of clouds) { c.active = false; c.spr.visible = false; }
}

// ============================= Contrail puffs =============================
interface Puff {
  spr: THREE.Sprite; mat: THREE.SpriteMaterial;
  life: number; maxLife: number;
  sx: number; sy: number;
  active: boolean;
}
const puffs: Puff[] = [];
for (let i = 0; i < 80; i++) {
  const mat = new THREE.SpriteMaterial({ map: softTex, color: 0xeef2f5, transparent: true, opacity: 0, depthWrite: false, fog: true });
  const spr = new THREE.Sprite(mat);
  spr.visible = false;
  scene.add(spr);
  puffs.push({ spr, mat, life: 0, maxLife: 6, sx: 3, sy: 14, active: false });
}
let puffAcc = 0;

function spawnPuff() {
  const p = puffs.find(pp => !pp.active);
  if (!p) return;
  p.active = true;
  p.life = 0;
  p.maxLife = 5.5 + Math.random() * 2.5;
  p.spr.position.set(simX + (Math.random() - 0.5) * 3, PAD_TOP + simY - 8 - Math.random() * 6, simZ + (Math.random() - 0.5) * 3);
  p.sx = 2.6 + Math.random() * 2.5;
  p.sy = 12 + Math.random() * 7;
  p.spr.visible = true;
}
function updatePuffs(dt: number) {
  for (const p of puffs) {
    if (!p.active) continue;
    p.life += dt;
    if (p.life >= p.maxLife) { p.active = false; p.spr.visible = false; continue; }
    const t01 = p.life / p.maxLife;
    p.spr.position.x += 0.8 * dt;
    p.spr.position.y += 0.25 * dt;
    p.spr.position.z += 0.45 * dt;
    const sc = p.sx + (p.sy - p.sx) * t01;
    p.spr.scale.set(sc, sc, 1);
    p.mat.opacity = 0.30 * (1 - t01) * Math.min(1, t01 / 0.1);
  }
}
function clearPuffs() {
  for (const p of puffs) { p.active = false; p.spr.visible = false; }
}

// ============================= Trail =============================
const TRAIL_MAX = 9000;
const trail: { x: number; y: number; z: number }[] = [];
const trailAttr = new THREE.BufferAttribute(new Float32Array(TRAIL_MAX * 3), 3).setUsage(THREE.DynamicDrawUsage);
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', trailAttr);
trailGeo.setDrawRange(0, 0);
const trailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, depthWrite: false }));
trailLine.frustumCulled = false;
scene.add(trailLine);

function updateTrailLine() {
  const n = Math.min(trail.length, TRAIL_MAX);
  const arr = trailAttr.array as Float32Array;
  for (let i = 0; i < n; i++) {
    const p = trail[i];
    if (!p) continue;
    arr[i * 3] = p.x; arr[i * 3 + 1] = p.y; arr[i * 3 + 2] = p.z;
  }
  trailAttr.needsUpdate = true;
  trailGeo.setDrawRange(0, n);
}
function driftTrail(dt: number) {
  if (trail.length < 2) return;
  const dx = 0.8 * dt, dy = 0.25 * dt, dz = 0.45 * dt;
  for (const p of trail) { p.x += dx; p.y += dy; p.z += dz; }
}

// ============================= Physics state =============================
let simT = 0, simX = 0, simY = 0, simZ = 0, simVx = 0, simVy = 0, lastAcc = 0;
let viewerSpeed: 1 | 10 | 30 | null = null;

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t >= 150) return 0.5;
  return 0.5 * (t - 10) / 140;
}
function currentSpeed(): number {
  return viewerSpeed ?? (simT < 10 ? 1 : 10);
}
function resetSim() {
  simT = 0; simX = 0; simY = 0; simZ = 0; simVx = 0; simVy = 0; lastAcc = 0;
  trail.length = 0;
  viewerSpeed = null;
}
function stepSim(dt: number) {
  let remaining = dt;
  while (remaining > 1e-9) {
    const h = Math.min(remaining, 0.02);
    const m = M0 + (M_DRY - M0) * Math.min(1, simT / BURN_TIME);
    const T = simT < BURN_TIME ? Math.min(T_LIFTOFF, 3 * m * G0) : 0;
    const pitch = pitchAt(simT);
    const alt = Math.max(simY, 0);
    const g = G0 * Math.pow(R_EARTH / (R_EARTH + alt), 2);
    const d = Math.sqrt(simX * simX + (R_EARTH + simY) * (R_EARTH + simY) + simZ * simZ);
    const ax = (T / m) * Math.sin(pitch) + g * (-simX / d);
    const ay = (T / m) * Math.cos(pitch) + g * (-(R_EARTH + simY) / d);
    simVx += ax * h;
    simVy += ay * h;
    simX += simVx * h;
    simY += simVy * h;
    if (simY < 0) { simY = 0; if (simVy < 0) simVy = 0; }
    simT += h;
    remaining -= h;
    lastAcc = ay;
  }
  trail.push({ x: simX, y: PAD_TOP + simY, z: simZ });
  if (trail.length > TRAIL_MAX) trail.splice(0, 2500);
}
function stateOf() {
  return {
    t: simT,
    alt: simY,
    vel: Math.hypot(simVx, simVy),
    acc: lastAcc,
    pitch: pitchAt(simT),
    speed: currentSpeed()
  };
}

// ============================= Camera rig =============================
const lookTarget = new THREE.Vector3(0, PAD_TOP + 32, 0);
const desiredPos = new THREE.Vector3();
const desiredLook = new THREE.Vector3();
const velDirTmp = new THREE.Vector3();

function snapCameraToPad() {
  camera.position.copy(CAM_PAD_POS);
  lookTarget.set(simX, PAD_TOP + 32, simZ);
  camera.lookAt(lookTarget);
}

function updateCamera(dt: number, rocketPos: THREE.Vector3) {
  const alt = simY;
  const chase = alt > 130;
  if (!chase) {
    desiredPos.copy(CAM_PAD_POS);
    const shakeAmp = 0.55 * (1 - Math.min(alt / 170, 1)) * (simT < BURN_TIME ? 1 : 0.4);
    desiredPos.x += (Math.random() - 0.5) * shakeAmp;
    desiredPos.y += (Math.random() - 0.5) * shakeAmp * 0.6;
    desiredPos.z += (Math.random() - 0.5) * shakeAmp;
    desiredLook.set(rocketPos.x, rocketPos.y + 30, rocketPos.z);
  } else {
    velDirTmp.set(simVx, simVy, 0);
    const speed = velDirTmp.length();
    if (speed > 0.5) velDirTmp.divideScalar(speed); else velDirTmp.set(0, 1, 0);
    const dist = 42 + Math.min(alt * 0.004, 26);
    desiredPos.copy(rocketPos).addScaledVector(velDirTmp, -dist);
    desiredPos.z += 15;
    desiredPos.y += 5;
    const shakeAmp = 0.12 * Math.max(0, 1 - alt / 900);
    desiredPos.x += (Math.random() - 0.5) * shakeAmp;
    desiredPos.y += (Math.random() - 0.5) * shakeAmp;
    desiredLook.copy(rocketPos).addScaledVector(velDirTmp, 18);
  }
  if (desiredPos.y < 0.9) desiredPos.y = 0.9;
  const k = 1 - Math.exp(-dt * 2.3);
  camera.position.lerp(desiredPos, k);
  lookTarget.lerp(desiredLook, k * 1.15);
  camera.lookAt(lookTarget);
}

// ============================= Fog & sky =============================
const fogAnchors: [number, number][] = [[0, 1.5e-4], [30000, 1.5e-5], [70000, 7e-6], [120000, 5e-6]];
function fogDensity(h: number): number {
  if (h <= fogAnchors[0][0]) return fogAnchors[0][1];
  for (let i = 0; i < fogAnchors.length - 1; i++) {
    const a = fogAnchors[i], b = fogAnchors[i + 1];
    if (!a || !b) continue;
    if (h <= b[0]) {
      return a[1] + (b[1] - a[1]) * ((h - a[0]) / (b[0] - a[0]));
    }
  }
  return fogAnchors[fogAnchors.length - 1][1];
}
const fogLow = new THREE.Color(0xd9e6ef);
const fogHigh = new THREE.Color(0x111b2e);
const fogColorTmp = new THREE.Color();

function updateSkyAndFog(alt: number) {
  const h = Math.max(alt, 0);
  skyMat.uniforms.uAlt.value = h;
  const f = scene.fog as THREE.FogExp2;
  f.density = fogDensity(h);
  fogColorTmp.lerpColors(fogLow, fogHigh, THREE.MathUtils.smoothstep(h, 0, 100000));
  f.color.copy(fogColorTmp);
  (skyMat.uniforms.uFogColor.value as THREE.Color).copy(fogColorTmp);
}

// ============================= HUD =============================
const hud = document.createElement('div');
hud.id = 'hud';
hud.innerHTML = `
  <div class="title">FALCON 9 · CAPE CANAVERAL</div>
  <div class="row">T+ <b id="hudT">00:00.0</b></div>
  <div class="row">ALT <b id="hudAlt">0.0</b> km</div>
  <div class="row">VEL <b id="hudVel">0.00</b> km/s</div>
  <div class="row">ACC <b id="hudAcc">+0.0</b> m/s² · PITCH <b id="hudPitch">0.0°</b></div>
  <div class="row">SPEED <b id="hudSpd">×1</b><span id="hudPaused" class="badge" style="display:none">PAUSED</span></div>
  <div class="btns">
    <button id="b1">×1</button><button id="b10">×10</button><button id="b30">×30</button>
    <button id="bPause">Pause</button><button id="bReset">Reset</button>
  </div>
  <div class="hint">keys 1 / 2 / 3 → speed · space → pause · R → reset</div>
`;
const styleEl = document.createElement('style');
styleEl.textContent = `
  #hud { position: fixed; top: 14px; left: 14px; z-index: 10; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color: #eaf2f8; background: rgba(8,14,22,0.55); border: 1px solid rgba(255,255,255,0.14); border-radius: 10px; padding: 10px 12px; backdrop-filter: blur(6px); user-select: none; box-shadow: 0 4px 24px rgba(0,0,0,0.35); max-width: 260px; }
  #hud .title { font-size: 11px; letter-spacing: 0.16em; color: #9fc0dd; margin-bottom: 6px; font-weight: 700; }
  #hud .row { font-size: 13px; line-height: 1.6; font-variant-numeric: tabular-nums; }
  #hud .row b { color: #ffd28a; font-weight: 600; }
  #hud .btns { display: flex; gap: 6px; margin-top: 8px; flex-wrap: wrap; }
  #hud button { background: rgba(255,255,255,0.08); color: #e8f0f8; border: 1px solid rgba(255,255,255,0.22); font: inherit; border-radius: 6px; padding: 4px 8px; cursor: pointer; font-size: 12px; }
  #hud button:hover { background: rgba(255,255,255,0.18); }
  #hud button.active { background: #ffd28a; color: #1a1410; border-color: #ffd28a; font-weight: 700; }
  #hud .hint { font-size: 10px; color: #8fa8bd; margin-top: 6px; letter-spacing: 0.03em; }
  #hud .badge { display: inline-block; margin-left: 6px; background: #ff5d3a; color: #fff; border-radius: 4px; padding: 1px 6px; font-size: 10px; letter-spacing: 0.1em; }
  #vignette { position: fixed; inset: 0; pointer-events: none; background: radial-gradient(ellipse at center, transparent 58%, rgba(2,4,12,0.38) 100%); z-index: 5; }
`;
document.head.appendChild(styleEl);
document.body.appendChild(hud);
const vignette = document.createElement('div');
vignette.id = 'vignette';
document.body.appendChild(vignette);

const hudT = document.getElementById('hudT')!;
const hudAlt = document.getElementById('hudAlt')!;
const hudVel = document.getElementById('hudVel')!;
const hudAcc = document.getElementById('hudAcc')!;
const hudPitch = document.getElementById('hudPitch')!;
const hudSpd = document.getElementById('hudSpd')!;
const hudPaused = document.getElementById('hudPaused')!;
const b1 = document.getElementById('b1') as HTMLButtonElement;
const b10 = document.getElementById('b10') as HTMLButtonElement;
const b30 = document.getElementById('b30') as HTMLButtonElement;
const bPause = document.getElementById('bPause') as HTMLButtonElement;
const bReset = document.getElementById('bReset') as HTMLButtonElement;

function fmtT(t: number): string {
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  const ss = s < 10 ? '0' + s.toFixed(1) : s.toFixed(1);
  return String(m).padStart(2, '0') + ':' + ss;
}

function refreshButtons() {
  b1.classList.toggle('active', viewerSpeed === 1);
  b10.classList.toggle('active', viewerSpeed === 10);
  b30.classList.toggle('active', viewerSpeed === 30);
  bPause.textContent = rocketObj.paused ? 'Resume' : 'Pause';
}

function setViewerSpeed(v: 1 | 10 | 30) {
  viewerSpeed = v;
  refreshButtons();
}

b1.addEventListener('click', () => { setViewerSpeed(1); b1.blur(); });
b10.addEventListener('click', () => { setViewerSpeed(10); b10.blur(); });
b30.addEventListener('click', () => { setViewerSpeed(30); b30.blur(); });
bPause.addEventListener('click', () => { rocketObj.paused = !rocketObj.paused; refreshButtons(); bPause.blur(); });
bReset.addEventListener('click', () => { rocketObj.reset(); bReset.blur(); });

window.addEventListener('keydown', (e) => {
  if (e.key === '1') setViewerSpeed(1);
  else if (e.key === '2') setViewerSpeed(10);
  else if (e.key === '3') setViewerSpeed(30);
  else if (e.code === 'Space') { e.preventDefault(); rocketObj.paused = !rocketObj.paused; refreshButtons(); }
  else if (e.key === 'r' || e.key === 'R') rocketObj.reset();
});

function updateHUD(s: { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number }) {
  hudT.textContent = fmtT(s.t);
  hudAlt.textContent = (s.alt / 1000).toFixed(1);
  hudVel.textContent = (s.vel / 1000).toFixed(2);
  hudAcc.textContent = (s.acc >= 0 ? '+' : '') + s.acc.toFixed(1);
  hudPitch.textContent = (s.pitch * 180 / Math.PI).toFixed(1) + '°';
  hudSpd.textContent = '×' + s.speed;
  hudPaused.style.display = rocketObj.paused ? '' : 'none';
  refreshButtons();
}

// ============================= Rocket API =============================
const rocketObj = {
  trail: trail,
  paused: false,
  reset() {
    resetSim();
    clearClouds();
    clearPuffs();
    snapCameraToPad();
    refreshButtons();
  },
  step(dt: number) {
    stepSim(dt);
  },
  state() {
    return stateOf();
  }
};
(window as any).__rocket = rocketObj;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

// ============================= Post-processing =============================
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.5, 0.55, 0.9);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

// ============================= Resize =============================
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

// ============================= Main loop =============================
const clock = new THREE.Clock();
let elapsed = 0;
let readySet = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  elapsed += dt;

  const speed = notPausedSpeed();
  if (!rocketObj.paused) {
    rocketObj.step(Math.min(dt, 1 / 30) * speed);
  }
  const s = rocketObj.state();

  // ---- Rocket pose ----
  const rocketPos = new THREE.Vector3(simX, PAD_TOP + simY, simZ);
  rocketGroup.position.copy(rocketPos);
  rocketGroup.rotation.z = -s.pitch;
  beacon.visible = (elapsed % 1.4) < 0.18;

  // ---- Plume & engine light ----
  const burnActive = simT < BURN_TIME;
  plume.visible = burnActive;
  coreSprite.visible = burnActive;
  engineLight.visible = burnActive;
  if (burnActive) {
    const alt = Math.max(simY, 0);
    plume.scale.set(1 + Math.min(alt, 100000) * 0.0009, 14 + Math.min(alt, 100000) * 0.0014, 1 + Math.min(alt, 100000) * 0.0009);
    plumeMat.uniforms.uTime.value = elapsed;
    plumeMat.uniforms.uFlicker.value = 0.8 + 0.2 * Math.sin(elapsed * 73.0) + Math.random() * 0.15;
    plumeMat.uniforms.uAlpha.value = 0.95;
    plumeMat.uniforms.uBands.value = Math.max(0, 1 - alt / 35000);
    const flick = 0.75 + Math.random() * 0.35;
    coreMat.opacity = 0.85 * flick;
    coreSprite.scale.setScalar((6.5 + 1.8 * Math.sin(elapsed * 51)) * (1 + Math.random() * 0.15));
    engineLight.intensity = 9000 + Math.sin(elapsed * 61.0) * 2500 + Math.random() * 3500;
  }
  trenchGlow.visible = burnActive && simY < 60;
  if (trenchGlow.visible) {
    trenchGlowMat.opacity = 0.5 + Math.random() * 0.25;
    const sc = 15 + Math.random() * 5;
    trenchGlow.scale.set(sc, sc, 1);
  }

  // ---- Clouds & puffs ----
  if (!rocketObj.paused) {
    const alt = simY;
    if (burnActive && alt < 170) {
      const rate = 105 * (1 - alt / 170);
      cloudAcc += rate * dt;
      while (cloudAcc >= 1) { cloudAcc -= 1; spawnCloud(); }
    }
    updateClouds(dt);
    puffAcc += dt / 0.055;
    while (puffAcc >= 1) { puffAcc -= 1; if (simY > 0.5 && simY < 120000) spawnPuff(); }
    updatePuffs(dt);
    driftTrail(dt);
  }
  updateTrailLine();

  // ---- Atmosphere ----
  updateSkyAndFog(simY + PAD_TOP);
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  starMat.opacity = THREE.MathUtils.smoothstep(simY + PAD_TOP, 70000, 100000) * 0.95;

  // ---- Camera ----
  updateCamera(dt, rocketPos);

  // ---- HUD ----
  updateHUD(s);

  composer.render();

  if (!readySet) { readySet = true; (window as any).__ready = true; }
});

function notPausedSpeed(): number {
  return rocketObj.paused ? 0 : currentSpeed();
}

// initial camera placement
snapCameraToPad();
refreshButtons();
```

Wait — `notPausedSpeed()` — I need speed even when... Actually the loop: `const speed = notPausedSpeed(); if (!rocketObj.paused) rocketObj.step(Math.min(dt,1/30)*speed)` — the `notPausedSpeed` is redundant since step is guarded. But state() is read before step — s computed AFTER step in my code — fine. Simplify: use currentSpeed() directly. Let me fix that in the final file — remove notPausedSpeed.

Also — `simZ` always 0 — used in trail ✓ fine.

Also — `spawnPuff` referenced `simX`,`simY` — fine.

One issue — puff spawn when rocket just lifts (simY > 0.5) ✓.

Also — `refreshButtons` inside `updateHUD` every frame — toggles classes every frame — fine (small).

Wait — updateHUD calls refreshButtons() which sets bPause textContent & classList toggles each frame — fine but button label toggle when paused — ✓.

Also — `hudPaused.style.display` — style property assignment ✓.

Missing: `renderer.setAnimationLoop` should be called... yes ✓.

Missing initial `rocketGroup` position — set in first frame ✓.

One more: `rocketObj` used in keydown handler before definition? Keydown handlers registered before rocketObj defined — but handlers execute on events (after definitions) ✓ fine.

Also — reset() references refreshButtons — hoisting ✓ function declaration hoisted ✓.

Trail: after reset, trail.length=0 and updateTrailLine sets drawRange 0 ✓.

Let me also double check `THREE.MathUtils.smoothstep` signature: `smoothstep(x, min, max)` ✓ (x first).

Also for stars: `THREE.MathUtils.smoothstep(h, 70000, 100000)` ✓ — at h=70000 → 0, at 100000 → 1 ✓ "clear above 100km" ✓.

Also `scene.fog as THREE.FogExp2` — scene.fog typed as Fog | null — cast ✓.

One more check: the `hudPaused` badge display logic: `style.display = rocketObj.paused ? '' : 'none'` ✓.

Also — the pause button shows 'Pause'/'Resume' ✓.

Check: clouds vy grows — when they rise past 300m, opacity already faded via t01 ✓ fine.

Also — `spawnCloud` uses `simX` — cloud spawns at rocket x — fine (rocket near pad during spawn).

Check `coreSprite.scale.setScalar(...)` — sprite scale.set(x,y,1) — setScalar sets z too — sprite ignores z — fine.

Check `trenchGlow.visible = burnActive && simY < 60` ✓.

Now — there's one more issue: `plume.visible = burnActive` — during rest (t=0, simY=0), plume visible, scale set — plume extends 14m down from nozzle — into the trench box — partially visible in trench gap ✓ fine.

Also `engineLight.intensity` — set only when burnActive — stays at last value when not burn — but engineLight.visible=false then ✓.

Initial render — renderer.setAnimationLoop handles everything ✓.

Also — the sky/stars recenter to camera — but camera at origin-ish — ✓.

Wait — one potential visual bug: `sky.renderOrder = -10` with `depthTest: false` — drawn first ✓ but the bloom pass... RenderPass renders scene depth — sky doesn't write depth (depthWrite false) ✓ fine, and RenderPass might also clear color ✓.

Also — the sky mesh radius 8e6 vs fog — sky material has no fog ✓.

One more — `stars.position.copy(camera.position)` — star points are at radius 7.2e6 around camera ✓ camera inside ✓.

Camera far 2.2e7 ✓ stars at 7.2e6 ✓ sky 8e6 ✓ earth surface 6.4e6 ✓.

The ocean plane extends to -16000 (16km) — visible to horizon at low alt ✓ beyond that earth sphere (ocean-colored) ✓.

Now — the engine light distance 520 — at high alt the light is far below rocket... light is child of rocket — at high alt, light at rocket position — affects nearby rocket materials ✓ tiny point glow near rocket — negligible (distance decays) — fine, maybe set distance 400.

One more check — `rocketGroup.rotation.z = -s.pitch` — but rotation.z rotates around the group's origin (nozzle tips at y=0) — rotating about the base — pivot at nozzles ✓ realistic for pitching ✓.

Alright — also ensure no TS errors around tuple types: `for (const [px, pz] of [...] as [number, number][])` ✓ used with cast ✓. `fogAnchors: [number, number][]` ✓.

`(skyMat.uniforms.uFogColor.value as THREE.Color).copy(...)` ✓.

`hudT` etc via getElementById — typed HTMLElement — `.textContent` ✓.

`bPause.addEventListener('click', ...)` ✓.

Now — one more consideration — the top-of-file `const camera = new THREE.PerspectiveCamera(58, ...)` — used inside makeBodyTexture (renderer) — fine order.

Wait — actually the makeBodyTexture uses `renderer` for anisotropy — renderer defined before ✓.

One last thing — the plume and core sprite at rest: plume scale y=14 — the trench glow sprite flickers ✓.

Now, is there an issue with `s.acc` at rest? lastAcc initialized 0 ✓.

Everything looks consistent. Final check — potential TS strict error: `const speed = notPausedSpeed()` — remove that; use `currentSpeed()`.

Also — in `updateCamera`, I referenced `rocketPos` param typed as THREE.Vector3 ✓.

Let me also double check `THREE.MathUtils.smoothstep` — actually the signature is smoothstep(x, min, max) ✓.

Alright, produce the final file.```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ============================= Physics constants =============================
const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const BURN_TIME = 200;
const T_LIFTOFF = 1.3 * M0 * G0;
const PAD_TOP = 2.5;

// ============================= Renderer / Scene =============================
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xd7e4ee, 1.5e-4);

const camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, 0.5, 2.2e7);
const CAM_PAD_POS = new THREE.Vector3(30, 3.0, 62);
camera.position.copy(CAM_PAD_POS);

// ============================= Lights =============================
const sunDir = new THREE.Vector3(0.55, 0.72, 0.42).normalize();
const sun = new THREE.DirectionalLight(0xfff1dd, 3.0);
sun.position.copy(sunDir).multiplyScalar(1600);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -170;
sun.shadow.camera.right = 170;
sun.shadow.camera.top = 170;
sun.shadow.camera.bottom = -170;
sun.shadow.camera.near = 200;
sun.shadow.camera.far = 4500;
sun.shadow.bias = -0.00025;
sun.shadow.normalBias = 0.4;
scene.add(sun);
scene.add(sun.target);

scene.add(new THREE.HemisphereLight(0xbfd6ee, 0x51523f, 0.55));
scene.add(new THREE.AmbientLight(0xffffff, 0.12));

// ============================= Canvas helpers =============================
function makeCanvas(w: number, h: number): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const x = c.getContext('2d')!;
  return [c, x];
}

function makeSoftTexture(size: number, stops: [number, string][]): THREE.CanvasTexture {
  const [c, x] = makeCanvas(size, size);
  const g = x.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  for (const [o, col] of stops) g.addColorStop(o, col);
  x.fillStyle = g;
  x.fillRect(0, 0, size, size);
  return new THREE.CanvasTexture(c);
}

const softTex = makeSoftTexture(128, [[0, 'rgba(255,255,255,1)'], [0.4, 'rgba(255,255,255,0.55)'], [0.72, 'rgba(255,255,255,0.14)'], [1, 'rgba(255,255,255,0)']]);
const flameTex = makeSoftTexture(128, [[0, 'rgba(255,255,250,1)'], [0.22, 'rgba(255,236,180,0.9)'], [0.55, 'rgba(255,150,60,0.42)'], [1, 'rgba(255,120,40,0)']]);
const starTex = makeSoftTexture(32, [[0, 'rgba(255,255,255,1)'], [0.5, 'rgba(255,255,255,0.6)'], [1, 'rgba(255,255,255,0)']]);

function makeFlag(x: CanvasRenderingContext2D, fx: number, fy: number, fw: number, fh: number) {
  for (let i = 0; i < 7; i++) {
    x.fillStyle = i % 2 === 0 ? '#c43a3a' : '#f5f2ec';
    x.fillRect(fx, fy + (i / 7) * fh, fw, fh / 7 + 1);
  }
  x.fillStyle = '#1d3557';
  x.fillRect(fx, fy, fw * 0.45, fh * 0.55);
  x.fillStyle = '#f5f2ec';
  for (let r = 0; r < 3; r++) for (let col = 0; col < 4; col++) {
    x.beginPath();
    x.arc(fx + fw * 0.08 + col * fw * 0.11, fy + fh * 0.10 + r * fh * 0.17, Math.max(fw * 0.02, 2.5), 0, Math.PI * 2);
    x.fill();
  }
}

function makeBodyTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(2048, 2048);
  x.fillStyle = '#f2f3f5';
  x.fillRect(0, 0, 2048, 2048);
  x.strokeStyle = 'rgba(110,116,128,0.16)';
  x.lineWidth = 3;
  for (let i = 0; i < 12; i++) {
    const px = (i / 12) * 2048;
    x.beginPath(); x.moveTo(px, 0); x.lineTo(px, 2048); x.stroke();
  }
  x.strokeStyle = 'rgba(110,116,128,0.12)';
  x.lineWidth = 2;
  for (let i = 1; i < 10; i++) {
    const py = (i / 10) * 2048;
    x.beginPath(); x.moveTo(0, py); x.lineTo(2048, py); x.stroke();
  }
  makeFlag(x, 1024 - 75, 400, 150, 108);
  x.save();
  x.translate(1024, 1400);
  x.rotate(-Math.PI / 2);
  x.fillStyle = '#191b20';
  x.font = '800 150px Arial, Helvetica, sans-serif';
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.fillText('FALCON 9', 0, 0);
  x.restore();
  x.save();
  x.translate(1024, 1620);
  x.rotate(-Math.PI / 2);
  x.fillStyle = '#4a4f58';
  x.font = '600 40px Arial, sans-serif';
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.fillText('CAPE CANAVERAL', 0, 0);
  x.restore();
  const grad = x.createLinearGradient(0, 1880, 0, 2048);
  grad.addColorStop(0, 'rgba(20,22,26,0)');
  grad.addColorStop(1, 'rgba(20,22,26,0.85)');
  x.fillStyle = grad;
  x.fillRect(0, 1880, 2048, 168);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return t;
}

function makeConcreteTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(256, 256);
  x.fillStyle = '#a8a49b'; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1600; i++) {
    x.fillStyle = Math.random() < 0.5 ? 'rgba(60,60,60,0.07)' : 'rgba(255,255,255,0.07)';
    x.fillRect(Math.random() * 256, Math.random() * 256, 2, 2);
  }
  x.strokeStyle = 'rgba(50,50,52,0.35)';
  x.lineWidth = 2;
  x.strokeRect(0, 0, 256, 256);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

function makeLandTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(2048, 2048);
  x.fillStyle = '#5d6f38';
  x.fillRect(0, 0, 2048, 2048);
  const patchColors = ['#687b40', '#4d6130', '#77804b', '#6f6a45', '#55683c'];
  for (let i = 0; i < 420; i++) {
    x.fillStyle = patchColors[(Math.random() * patchColors.length) | 0];
    x.globalAlpha = 0.25 + Math.random() * 0.3;
    x.beginPath();
    x.ellipse(Math.random() * 2048, Math.random() * 2048, 30 + Math.random() * 200, 20 + Math.random() * 130, Math.random() * Math.PI, 0, Math.PI * 2);
    x.fill();
  }
  x.globalAlpha = 1;
  for (let i = 0; i < 6000; i++) {
    x.fillStyle = Math.random() < 0.5 ? 'rgba(40,52,26,0.25)' : 'rgba(140,150,110,0.22)';
    x.fillRect(Math.random() * 2048, Math.random() * 2048, 2.5, 2.5);
  }
  const ax = 1024 - 11, ay = 214 - 17;
  x.fillStyle = '#7a776f';
  x.fillRect(ax, ay, 22, 34);
  for (const [wz, halfW] of [[250, 15], [-620, 11]] as [number, number][]) {
    const py = ((wz + 1400) / 13400) * 2048;
    x.fillStyle = '#3f4247';
    x.fillRect(0, py - halfW / 13400 * 2048, 2048, (halfW * 2 / 13400) * 2048);
    x.fillStyle = 'rgba(210,210,210,0.8)';
    x.fillRect(0, py - 1, 2048, 1.2);
  }
  const rpx = ((330 + 12000) / 24000) * 2048;
  x.fillStyle = '#3f4247';
  x.fillRect(rpx - 2, 0, 4, 2048);
  x.fillStyle = 'rgba(210,210,210,0.7)';
  x.fillRect(rpx - 0.6, 0, 1.1, 2048);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return t;
}

function makeEarthTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(1024, 256);
  x.fillStyle = '#2b5a76';
  x.fillRect(0, 0, 1024, 256);
  const cols = ['#3f6034', '#4a6a3c', '#7a6a45', '#2f5230'];
  for (let i = 0; i < 170; i++) {
    x.fillStyle = cols[(Math.random() * cols.length) | 0];
    x.globalAlpha = 0.6;
    x.beginPath();
    x.ellipse(Math.random() * 1024, Math.random() * 256, 8 + Math.random() * 44, 5 + Math.random() * 22, 0, 0, Math.PI * 2);
    x.fill();
  }
  x.globalAlpha = 1;
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ============================= World meshes =============================
const earth = new THREE.Mesh(
  new THREE.SphereGeometry(R_EARTH, 48, 32),
  new THREE.MeshStandardMaterial({ map: makeEarthTexture(), roughness: 0.9, metalness: 0.02 })
);
earth.position.set(0, -R_EARTH, 0);
scene.add(earth);

const land = new THREE.Mesh(
  new THREE.PlaneGeometry(24000, 13400),
  new THREE.MeshStandardMaterial({ map: makeLandTexture(), roughness: 0.96, metalness: 0 })
);
land.rotation.x = -Math.PI / 2;
land.position.set(0, 0, 5300);
land.receiveShadow = true;
scene.add(land);

const sand = new THREE.Mesh(
  new THREE.PlaneGeometry(24000, 260),
  new THREE.MeshStandardMaterial({ color: 0xcbbd93, roughness: 0.95 })
);
sand.rotation.x = -Math.PI / 2;
sand.position.set(0, 0.05, -1270);
sand.receiveShadow = true;
scene.add(sand);

const ocean = new THREE.Mesh(
  new THREE.PlaneGeometry(24000, 14600),
  new THREE.MeshPhongMaterial({ color: 0x1a4a66, specular: 0x8fb8d0, shininess: 160 })
);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -0.3, -8700);
scene.add(ocean);

// ---------------- Pad ----------------
const padMat = new THREE.MeshStandardMaterial({ map: makeConcreteTexture(), roughness: 0.9, metalness: 0.02 });
const padGeo = new THREE.BoxGeometry(18, PAD_TOP, 48);
const padL = new THREE.Mesh(padGeo, padMat);
padL.position.set(-15, PAD_TOP / 2, 0);
padL.castShadow = true; padL.receiveShadow = true;
const padR = new THREE.Mesh(padGeo, padMat);
padR.position.set(15, PAD_TOP / 2, 0);
padR.castShadow = true; padR.receiveShadow = true;
scene.add(padL); scene.add(padR);

const trenchBox = new THREE.Mesh(
  new THREE.BoxGeometry(11.6, 2.7, 46),
  new THREE.MeshStandardMaterial({ color: 0x1d1e22, roughness: 0.95 })
);
trenchBox.position.set(0, 1.25, 0);
scene.add(trenchBox);

const holdRing = new THREE.Mesh(
  new THREE.CylinderGeometry(2.65, 2.85, 0.3, 32),
  new THREE.MeshStandardMaterial({ color: 0x2e3034, roughness: 0.6, metalness: 0.4 })
);
holdRing.position.set(0, PAD_TOP + 0.15, 0);
holdRing.castShadow = true; holdRing.receiveShadow = true;
scene.add(holdRing);

// ---------------- Launch tower ----------------
function buildTower(): THREE.Group {
  const g = new THREE.Group();
  const H = 88;
  const steel = new THREE.MeshStandardMaterial({ color: 0xc9c6be, roughness: 0.55, metalness: 0.45 });
  const steelDark = new THREE.MeshStandardMaterial({ color: 0x8f8d86, roughness: 0.6, metalness: 0.4 });
  const postGeo = new THREE.BoxGeometry(0.38, H, 0.38);
  for (const [px, pz] of [[-2.6, -2.6], [2.6, -2.6], [-2.6, 2.6], [2.6, 2.6]] as [number, number][]) {
    const p = new THREE.Mesh(postGeo, steel);
    p.position.set(px, H / 2, pz);
    p.castShadow = true;
    g.add(p);
  }
  const ringGeoX = new THREE.BoxGeometry(5.6, 0.3, 0.3);
  const ringGeoZ = new THREE.BoxGeometry(0.3, 0.3, 5.6);
  const diagGeo = new THREE.BoxGeometry(0.17, 8.4, 0.17);
  for (let level = 1; level <= 14; level++) {
    const y = level * 6;
    for (const pz of [-2.6, 2.6]) {
      const b = new THREE.Mesh(ringGeoX, steelDark);
      b.position.set(0, y, pz); b.castShadow = true; g.add(b);
    }
    for (const px of [-2.6, 2.6]) {
      const b = new THREE.Mesh(ringGeoZ, steelDark);
      b.position.set(px, y, 0); g.add(b);
    }
    const ang = Math.atan2(5.2, 6);
    const d1 = new THREE.Mesh(diagGeo, steelDark); d1.position.set(0, y - 3, 2.6); d1.rotation.z = ang; d1.castShadow = true; g.add(d1);
    const d2 = new THREE.Mesh(diagGeo, steelDark); d2.position.set(0, y - 3, -2.6); d2.rotation.z = -ang; g.add(d2);
    const d3 = new THREE.Mesh(diagGeo, steelDark); d3.position.set(2.6, y - 3, 0); d3.rotation.x = ang; g.add(d3);
    const d4 = new THREE.Mesh(diagGeo, steelDark); d4.position.set(-2.6, y - 3, 0); d4.rotation.x = -ang; g.add(d4);
  }
  const top = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.9, 6.4), steelDark);
  top.position.y = H + 0.45; top.castShadow = true; g.add(top);
  const crane = new THREE.Mesh(new THREE.BoxGeometry(9, 0.7, 0.7), steel);
  crane.position.set(-3.5, H + 1.6, 0); crane.castShadow = true; g.add(crane);
  for (const y of [40, 58]) {
    const arm = new THREE.Mesh(new THREE.BoxGeometry(8.5, 1.7, 1.0), steel);
    arm.position.set(-6.4, y, 0); arm.castShadow = true; g.add(arm);
    const head = new THREE.Mesh(new THREE.BoxGeometry(1.2, 2.6, 1.6), steelDark);
    head.position.set(-10.4, y, 0); head.castShadow = true; g.add(head);
  }
  const base = new THREE.Mesh(new THREE.BoxGeometry(7.5, 1.2, 7.5), steelDark);
  base.position.y = 0.6; base.castShadow = true; base.receiveShadow = true; g.add(base);
  g.position.set(13, PAD_TOP, 0);
  return g;
}
scene.add(buildTower());

// ---------------- Lightning masts ----------------
function buildMast(px: number, pz: number): THREE.Group {
  const g = new THREE.Group();
  const H = 74;
  const steel = new THREE.MeshStandardMaterial({ color: 0x9aa0a6, roughness: 0.5, metalness: 0.6 });
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.55, H, 8), steel);
  mast.position.y = H / 2; mast.castShadow = true; g.add(mast);
  const tip = new THREE.Mesh(
    new THREE.SphereGeometry(0.55, 12, 8),
    new THREE.MeshStandardMaterial({ color: 0xfff2c8, roughness: 0.4, emissive: 0xffd27a, emissiveIntensity: 0.8 })
  );
  tip.position.y = H + 0.3; g.add(tip);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + 0.5;
    const anchor = new THREE.Vector3(Math.sin(a) * 26, 0, Math.cos(a) * 26);
    const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, H * 0.92, 0), anchor]);
    const line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0x3a3d42, transparent: true, opacity: 0.85 }));
    g.add(line);
    const blk = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.6, 1.1), new THREE.MeshStandardMaterial({ color: 0x8a877f, roughness: 0.9 }));
    blk.position.set(anchor.x, 0.3, anchor.z); blk.castShadow = true; g.add(blk);
  }
  g.position.set(px, 0, pz);
  return g;
}
scene.add(buildMast(-56, -38));
scene.add(buildMast(52, -52));
scene.add(buildMast(-48, 46));
scene.add(buildMast(60, 42));

// ---------------- Buildings ----------------
const palette = [0xcfc9bc, 0xb8b2a4, 0xd9d2c4, 0xb3a898, 0xa9a294, 0xc4c0b2];
let placed = 0, attempts = 0;
while (placed < 18 && attempts < 300) {
  attempts++;
  const bx = (Math.random() - 0.5) * 3400;
  const bz = -1000 + Math.random() * 4800;
  if (Math.hypot(bx, bz) < 170) continue;
  if (Math.abs(bz - 250) < 45) continue;
  if (Math.abs(bz + 620) < 45) continue;
  if (Math.abs(bx - 330) < 45) continue;
  const w = 18 + Math.random() * 30, d = 16 + Math.random() * 28, hgt = 7 + Math.random() * 18;
  const col = palette[(Math.random() * palette.length) | 0];
  const b = new THREE.Mesh(
    new THREE.BoxGeometry(w, hgt, d),
    new THREE.MeshStandardMaterial({ color: col, roughness: 0.85, metalness: 0.05 })
  );
  b.position.set(bx, hgt / 2, bz);
  b.rotation.y = (Math.random() - 0.5) * 0.5;
  b.castShadow = true; b.receiveShadow = true;
  scene.add(b);
  placed++;
}
const hangar = new THREE.Mesh(
  new THREE.BoxGeometry(110, 20, 48),
  new THREE.MeshStandardMaterial({ color: 0xd8d4c8, roughness: 0.6, metalness: 0.25 })
);
hangar.position.set(-650, 10, 950);
hangar.rotation.y = 0.12;
hangar.castShadow = true; hangar.receiveShadow = true;
scene.add(hangar);
const hangar2 = new THREE.Mesh(
  new THREE.BoxGeometry(80, 14, 38),
  new THREE.MeshStandardMaterial({ color: 0xc6c2b6, roughness: 0.7, metalness: 0.2 })
);
hangar2.position.set(840, 7, 1500);
hangar2.rotation.y = -0.08;
hangar2.castShadow = true; hangar2.receiveShadow = true;
scene.add(hangar2);

// ---------------- Vegetation ----------------
const tufts = new THREE.InstancedMesh(
  new THREE.SphereGeometry(1, 7, 5),
  new THREE.MeshStandardMaterial({ color: 0x4a5f2e, roughness: 1 }),
  320
);
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _c = new THREE.Color();
const tuftColors = [0x42582c, 0x51683a, 0x5b6e40, 0x3d5230, 0x6a7440];
let placedTuft = 0, att2 = 0;
while (placedTuft < 320 && att2 < 5000) {
  att2++;
  const tx = (Math.random() - 0.5) * 11000;
  const tz = -1300 + Math.random() * 7000;
  if (Math.hypot(tx, tz) < 150) continue;
  if (Math.abs(tz - 250) < 24) continue;
  if (Math.abs(tz + 620) < 26) continue;
  if (Math.abs(tx - 330) < 24) continue;
  const sc = 1.8 + Math.random() * 2.0;
  _p.set(tx, sc * 0.38, tz);
  _s.set(sc, sc * (0.38 + Math.random() * 0.3), sc * (0.8 + Math.random() * 0.4));
  _q.identity();
  _m4.compose(_p, _q, _s);
  tufts.setMatrixAt(placedTuft, _m4);
  _c.setHex(tuftColors[(Math.random() * tuftColors.length) | 0]);
  tufts.setColorAt(placedTuft, _c);
  placedTuft++;
}
tufts.instanceMatrix.needsUpdate = true;
if (tufts.instanceColor) tufts.instanceColor.needsUpdate = true;
tufts.receiveShadow = true;
scene.add(tufts);

// ============================= Sky & Stars =============================
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  uniforms: {
    uAlt: { value: 0 },
    uFogColor: { value: new THREE.Color(0xd7e4ee) },
    uSunDir: { value: sunDir }
  },
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vDir = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    varying vec3 vDir;
    uniform float uAlt;
    uniform vec3 uFogColor;
    uniform vec3 uSunDir;
    void main() {
      vec3 d = normalize(vDir);
      float a = clamp(uAlt / 100000.0, 0.0, 1.0);
      vec3 zen = vec3(0.18, 0.38, 0.78);
      zen = mix(zen, vec3(0.05, 0.11, 0.30), smoothstep(0.0, 0.38, a));
      zen = mix(zen, vec3(0.006, 0.009, 0.035), smoothstep(0.38, 0.75, a));
      zen = mix(zen, vec3(0.0, 0.0, 0.0), smoothstep(0.75, 1.0, a));
      float h = d.y;
      float t = pow(clamp(1.0 - h, 0.0, 1.0), 1.45);
      vec3 col = mix(zen, uFogColor, t);
      col = mix(col, uFogColor * 0.35, smoothstep(0.02, -0.10, h));
      float s = max(dot(d, uSunDir), 0.0);
      col += vec3(1.0, 0.97, 0.88) * pow(s, 2200.0) * 10.0;
      col += vec3(1.0, 0.88, 0.62) * pow(s, 90.0) * 0.45;
      gl_FragColor = vec4(col, 1.0);
    }
  `
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(8e6, 32, 20), skyMat);
sky.frustumCulled = false;
sky.renderOrder = -10;
scene.add(sky);

const starGeo = new THREE.BufferGeometry();
const starCount = 6000;
const sp = new Float32Array(starCount * 3);
let si = 0, sa = 0;
while (si < starCount && sa < 20000) {
  sa++;
  const vx = Math.random() * 2 - 1, vy = Math.random() * 2 - 1, vz = Math.random() * 2 - 1;
  const lenSq = vx * vx + vy * vy + vz * vz;
  if (lenSq > 1 || lenSq < 1e-4) continue;
  const len = Math.sqrt(lenSq);
  const ny = vy / len;
  if (ny < -0.06) continue;
  sp[si * 3] = (vx / len) * 7.2e6; sp[si * 3 + 1] = ny * 7.2e6; sp[si * 3 + 2] = (vz / len) * 7.2e6;
  si++;
}
starGeo.setAttribute('position', new THREE.BufferAttribute(sp, 3));
const starMat = new THREE.PointsMaterial({
  color: 0xffffff, size: 2.1, sizeAttenuation: false,
  map: starTex, transparent: true, opacity: 0,
  depthWrite: false, fog: false, blending: THREE.AdditiveBlending
});
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled = false;
scene.add(stars);

// ============================= Rocket =============================
const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

const bodyTex = makeBodyTexture();
const bodyMat = new THREE.MeshStandardMaterial({ map: bodyTex, roughness: 0.42, metalness: 0.12 });
const bodyMesh = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 49.8, 48, 1, false), bodyMat);
bodyMesh.position.y = 30.3;
bodyMesh.rotation.y = Math.PI + Math.atan2(CAM_PAD_POS.x, CAM_PAD_POS.z);
bodyMesh.castShadow = true;
bodyMesh.receiveShadow = true;
rocketGroup.add(bodyMesh);

const nosePts: THREE.Vector2[] = [];
const noseH = 11.8;
for (let i = 0; i <= 24; i++) {
  const t = i / 24;
  nosePts.push(new THREE.Vector2(Math.max(1.85 * Math.cos(Math.pow(t, 1.5) * Math.PI / 2), 0.001), t * noseH));
}
const nose = new THREE.Mesh(
  new THREE.LatheGeometry(nosePts, 40),
  new THREE.MeshStandardMaterial({ color: 0xf5f6f8, roughness: 0.35, metalness: 0.1, side: THREE.DoubleSide })
);
nose.position.y = 58.2;
nose.castShadow = true;
rocketGroup.add(nose);

const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 8), new THREE.MeshBasicMaterial({ color: 0xff3020 }));
beacon.position.y = 70.15;
rocketGroup.add(beacon);

const inter = new THREE.Mesh(
  new THREE.CylinderGeometry(1.88, 1.88, 3.0, 48),
  new THREE.MeshStandardMaterial({ color: 0x3a3e45, roughness: 0.55, metalness: 0.35 })
);
inter.position.y = 56.7;
inter.castShadow = true;
rocketGroup.add(inter);
const ringMat = new THREE.MeshStandardMaterial({ color: 0x25272c, roughness: 0.5, metalness: 0.5 });
for (const ry of [55.35, 57.85]) {
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1.9, 0.10, 10, 48), ringMat);
  ring.rotation.x = Math.PI / 2;
  ring.position.y = ry;
  rocketGroup.add(ring);
}

const bay = new THREE.Mesh(
  new THREE.CylinderGeometry(1.92, 1.92, 3.2, 40),
  new THREE.MeshStandardMaterial({ color: 0x2c2f34, roughness: 0.5, metalness: 0.55 })
);
bay.position.y = 3.8;
bay.castShadow = true;
rocketGroup.add(bay);

const nozzleGeo = new THREE.CylinderGeometry(0.34, 0.78, 2.3, 18, 1, true);
const nozzleMat = new THREE.MeshStandardMaterial({ color: 0x55565c, metalness: 0.9, roughness: 0.32, side: THREE.DoubleSide });
for (let i = 0; i < 7; i++) {
  const nozzle = new THREE.Mesh(nozzleGeo, nozzleMat);
  if (i === 0) nozzle.position.set(0, 1.15, 0);
  else {
    const a = ((i - 1) / 6) * Math.PI * 2;
    nozzle.position.set(Math.sin(a) * 1.05, 1.15, Math.cos(a) * 1.05);
  }
  nozzle.castShadow = true;
  rocketGroup.add(nozzle);
}

// Plume
const plumeGeo = new THREE.CylinderGeometry(1.0, 2.6, 1, 24, 12, true);
plumeGeo.translate(0, -0.5, 0);
const plumeMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  uniforms: {
    uTime: { value: 0 },
    uFlicker: { value: 1 },
    uAlpha: { value: 0.9 },
    uBands: { value: 1 }
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    varying vec2 vUv;
    uniform float uTime;
    uniform float uFlicker;
    uniform float uAlpha;
    uniform float uBands;
    void main() {
      float t = vUv.y;
      float band = 0.5 + 0.5 * sin((1.0 - t) * 44.0 - uTime * 26.0);
      band *= smoothstep(0.45, 0.9, t) * uBands;
      vec3 hot = vec3(1.0, 0.96, 0.84);
      vec3 mid = vec3(1.0, 0.52, 0.10);
      vec3 cold = vec3(0.78, 0.26, 0.05);
      vec3 col = mix(cold, mid, smoothstep(0.0, 0.62, t));
      col = mix(col, hot, smoothstep(0.45, 0.95, t));
      col *= 2.3 * uFlicker;
      col += hot * band * 1.9;
      float alpha = uAlpha * (0.30 + 0.70 * t) * (0.8 + 0.2 * band) * uFlicker;
      gl_FragColor = vec4(col, alpha);
    }
  `
});
const plume = new THREE.Mesh(plumeGeo, plumeMat);
plume.visible = false;
plume.renderOrder = 20;
rocketGroup.add(plume);

const coreMat = new THREE.SpriteMaterial({ map: flameTex, color: 0xffffff, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
const coreSprite = new THREE.Sprite(coreMat);
coreSprite.position.set(0, -1.4, 0);
coreSprite.scale.setScalar(7);
coreSprite.visible = false;
coreSprite.renderOrder = 21;
rocketGroup.add(coreSprite);

const engineLight = new THREE.PointLight(0xff9d4d, 0, 520, 2);
engineLight.position.set(0, -3.2, 0);
rocketGroup.add(engineLight);

const trenchGlowMat = new THREE.SpriteMaterial({ map: flameTex, color: 0xffd9a0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
const trenchGlow = new THREE.Sprite(trenchGlowMat);
trenchGlow.position.set(0, PAD_TOP + 0.3, 0);
trenchGlow.scale.set(17, 17, 1);
trenchGlow.visible = false;
scene.add(trenchGlow);

// ============================= Clouds =============================
interface Cloud {
  spr: THREE.Sprite; mat: THREE.SpriteMaterial;
  life: number; maxLife: number;
  vx: number; vy: number; vz: number;
  s0: number; s1: number; op: number;
  active: boolean;
}
const clouds: Cloud[] = [];
for (let i = 0; i < 260; i++) {
  const mat = new THREE.SpriteMaterial({ map: softTex, color: 0xf3f4f5, transparent: true, opacity: 0, depthWrite: false, fog: true });
  const spr = new THREE.Sprite(mat);
  spr.visible = false;
  spr.scale.set(10, 10, 1);
  scene.add(spr);
  clouds.push({ spr, mat, life: 0, maxLife: 12, vx: 0, vy: 0, vz: 0, s0: 8, s1: 60, op: 0.45, active: false });
}
let cloudAcc = 0;

function spawnCloud() {
  const c = clouds.find(cc => !cc.active);
  if (!c) return;
  const side = Math.random() < 0.5 ? -1 : 1;
  c.active = true;
  c.life = 0;
  c.maxLife = 10 + Math.random() * 7;
  c.vx = (Math.random() - 0.5) * 5;
  c.vy = 1.2 + Math.random() * 2.2;
  c.vz = side * (9 + Math.random() * 13);
  c.spr.position.set(simX + (Math.random() - 0.5) * 7, PAD_TOP + 0.6 + Math.random() * 3, simZ + side * (16 + Math.random() * 7));
  c.s0 = 8 + Math.random() * 8;
  c.s1 = 46 + Math.random() * 34;
  c.op = 0.40 + Math.random() * 0.18;
  c.spr.visible = true;
}

function updateClouds(dt: number) {
  for (const c of clouds) {
    if (!c.active) continue;
    c.life += dt;
    if (c.life >= c.maxLife) { c.active = false; c.spr.visible = false; continue; }
    const t01 = c.life / c.maxLife;
    c.vy = Math.min(c.vy + 0.55 * dt, 6.5);
    c.vx = c.vx + (1.5 - c.vx) * 0.10 * dt;
    c.vz = c.vz + (0 - c.vz) * 0.11 * dt;
    c.spr.position.x += c.vx * dt;
    c.spr.position.y += c.vy * dt;
    c.spr.position.z += c.vz * dt;
    const eased = 1 - Math.pow(1 - t01, 2);
    const sc = c.s0 + (c.s1 - c.s0) * eased;
    c.spr.scale.set(sc, sc, 1);
    const fadeIn = Math.min(1, t01 / 0.14);
    const fadeOut = 1 - Math.min(1, Math.max(0, (t01 - 0.55) / 0.45));
    c.mat.opacity = c.op * fadeIn * fadeOut;
  }
}

function clearClouds() {
  for (const c of clouds) { c.active = false; c.spr.visible = false; }
}

// ============================= Contrail puffs =============================
interface Puff {
  spr: THREE.Sprite; mat: THREE.SpriteMaterial;
  life: number; maxLife: number;
  sx: number; sy: number;
  active: boolean;
}
const puffs: Puff[] = [];
for (let i = 0; i < 80; i++) {
  const mat = new THREE.SpriteMaterial({ map: softTex, color: 0xeef2f5, transparent: true, opacity: 0, depthWrite: false, fog: true });
  const spr = new THREE.Sprite(mat);
  spr.visible = false;
  scene.add(spr);
  puffs.push({ spr, mat, life: 0, maxLife: 6, sx: 3, sy: 14, active: false });
}
let puffAcc = 0;

function spawnPuff() {
  const p = puffs.find(pp => !pp.active);
  if (!p) return;
  p.active = true;
  p.life = 0;
  p.maxLife = 5.5 + Math.random() * 2.5;
  p.spr.position.set(simX + (Math.random() - 0.5) * 3, PAD_TOP + simY - 8 - Math.random() * 6, simZ + (Math.random() - 0.5) * 3);
  p.sx = 2.6 + Math.random() * 2.5;
  p.sy = 12 + Math.random() * 7;
  p.spr.visible = true;
}
function updatePuffs(dt: number) {
  for (const p of puffs) {
    if (!p.active) continue;
    p.life += dt;
    if (p.life >= p.maxLife) { p.active = false; p.spr.visible = false; continue; }
    const t01 = p.life / p.maxLife;
    p.spr.position.x += 0.8 * dt;
    p.spr.position.y += 0.25 * dt;
    p.spr.position.z += 0.45 * dt;
    const sc = p.sx + (p.sy - p.sx) * t01;
    p.spr.scale.set(sc, sc, 1);
    p.mat.opacity = 0.30 * (1 - t01) * Math.min(1, t01 / 0.1);
  }
}
function clearPuffs() {
  for (const p of puffs) { p.active = false; p.spr.visible = false; }
}

// ============================= Trail =============================
const TRAIL_MAX = 9000;
const trail: { x: number; y: number; z: number }[] = [];
const trailAttr = new THREE.BufferAttribute(new Float32Array(TRAIL_MAX * 3), 3).setUsage(THREE.DynamicDrawUsage);
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', trailAttr);
trailGeo.setDrawRange(0, 0);
const trailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, depthWrite: false }));
trailLine.frustumCulled = false;
scene.add(trailLine);

function updateTrailLine() {
  const n = Math.min(trail.length, TRAIL_MAX);
  const arr = trailAttr.array as Float32Array;
  for (let i = 0; i < n; i++) {
    const p = trail[i];
    if (!p) continue;
    arr[i * 3] = p.x; arr[i * 3 + 1] = p.y; arr[i * 3 + 2] = p.z;
  }
  trailAttr.needsUpdate = true;
  trailGeo.setDrawRange(0, n);
}
function driftTrail(dt: number) {
  if (trail.length < 2) return;
  const dx = 0.8 * dt, dy = 0.25 * dt, dz = 0.45 * dt;
  for (const p of trail) { p.x += dx; p.y += dy; p.z += dz; }
}

// ============================= Physics state =============================
let simT = 0, simX = 0, simY = 0, simZ = 0, simVx = 0, simVy = 0, lastAcc = 0;
let viewerSpeed: 1 | 10 | 30 | null = null;

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t >= 150) return 0.5;
  return 0.5 * (t - 10) / 140;
}
function currentSpeed(): number {
  return viewerSpeed ?? (simT < 10 ? 1 : 10);
}
function resetSim() {
  simT = 0; simX = 0; simY = 0; simZ = 0; simVx = 0; simVy = 0; lastAcc = 0;
  trail.length = 0;
  viewerSpeed = null;
}
function stepSim(dt: number) {
  let remaining = dt;
  while (remaining > 1e-9) {
    const h = Math.min(remaining, 0.02);
    const m = M0 + (M_DRY - M0) * Math.min(1, simT / BURN_TIME);
    const T = simT < BURN_TIME ? Math.min(T_LIFTOFF, 3 * m * G0) : 0;
    const pitch = pitchAt(simT);
    const alt = Math.max(simY, 0);
    const g = G0 * Math.pow(R_EARTH / (R_EARTH + alt), 2);
    const d = Math.sqrt(simX * simX + (R_EARTH + simY) * (R_EARTH + simY) + simZ * simZ);
    const ax = (T / m) * Math.sin(pitch) + g * (-simX / d);
    const ay = (T / m) * Math.cos(pitch) + g * (-(R_EARTH + simY) / d);
    simVx += ax * h;
    simVy += ay * h;
    simX += simVx * h;
    simY += simVy * h;
    if (simY < 0) { simY = 0; if (simVy < 0) simVy = 0; }
    simT += h;
    remaining -= h;
    lastAcc = ay;
  }
  trail.push({ x: simX, y: PAD_TOP + simY, z: simZ });
  if (trail.length > TRAIL_MAX) trail.splice(0, 2500);
}
function stateOf() {
  return {
    t: simT,
    alt: simY,
    vel: Math.hypot(simVx, simVy),
    acc: lastAcc,
    pitch: pitchAt(simT),
    speed: currentSpeed()
  };
}

// ============================= Camera rig =============================
const lookTarget = new THREE.Vector3(0, PAD_TOP + 32, 0);
const desiredPos = new THREE.Vector3();
const desiredLook = new THREE.Vector3();
const velDirTmp = new THREE.Vector3();

function snapCameraToPad() {
  camera.position.copy(CAM_PAD_POS);
  lookTarget.set(simX, PAD_TOP + 32, simZ);
  camera.lookAt(lookTarget);
}

function updateCamera(dt: number, rocketPos: THREE.Vector3) {
  const alt = simY;
  const chase = alt > 130;
  if (!chase) {
    desiredPos.copy(CAM_PAD_POS);
    const shakeAmp = 0.55 * (1 - Math.min(alt / 170, 1)) * (simT < BURN_TIME ? 1 : 0.4);
    desiredPos.x += (Math.random() - 0.5) * shakeAmp;
    desiredPos.y += (Math.random() - 0.5) * shakeAmp * 0.6;
    desiredPos.z += (Math.random() - 0.5) * shakeAmp;
    desiredLook.set(rocketPos.x, rocketPos.y + 30, rocketPos.z);
  } else {
    velDirTmp.set(simVx, simVy, 0);
    const speed = velDirTmp.length();
    if (speed > 0.5) velDirTmp.divideScalar(speed); else velDirTmp.set(0, 1, 0);
    const dist = 42 + Math.min(alt * 0.004, 26);
    desiredPos.copy(rocketPos).addScaledVector(velDirTmp, -dist);
    desiredPos.z += 15;
    desiredPos.y += 5;
    const shakeAmp = 0.12 * Math.max(0, 1 - alt / 900);
    desiredPos.x += (Math.random() - 0.5) * shakeAmp;
    desiredPos.y += (Math.random() - 0.5) * shakeAmp;
    desiredLook.copy(rocketPos).addScaledVector(velDirTmp, 18);
  }
  if (desiredPos.y < 0.9) desiredPos.y = 0.9;
  const k = 1 - Math.exp(-dt * 2.3);
  camera.position.lerp(desiredPos, k);
  lookTarget.lerp(desiredLook, k * 1.15);
  camera.lookAt(lookTarget);
}

// ============================= Fog & sky =============================
const fogAnchors: [number, number][] = [[0, 1.5e-4], [30000, 1.5e-5], [70000, 7e-6], [120000, 5e-6]];
function fogDensity(h: number): number {
  if (h <= fogAnchors[0][0]) return fogAnchors[0][1];
  for (let i = 0; i < fogAnchors.length - 1; i++) {
    const a = fogAnchors[i], b = fogAnchors[i + 1];
    if (!a || !b) continue;
    if (h <= b[0]) return a[1] + (b[1] - a[1]) * ((h - a[0]) / (b[0] - a[0]));
  }
  return fogAnchors[fogAnchors.length - 1][1];
}
const fogLow = new THREE.Color(0xd9e6ef);
const fogHigh = new THREE.Color(0x111b2e);
const fogColorTmp = new THREE.Color();

function updateSkyAndFog(alt: number) {
  const h = Math.max(alt, 0);
  skyMat.uniforms.uAlt.value = h;
  const f = scene.fog as THREE.FogExp2;
  f.density = fogDensity(h);
  fogColorTmp.lerpColors(fogLow, fogHigh, THREE.MathUtils.smoothstep(h, 0, 100000));
  f.color.copy(fogColorTmp);
  (skyMat.uniforms.uFogColor.value as THREE.Color).copy(fogColorTmp);
}

// ============================= HUD =============================
const hud = document.createElement('div');
hud.id = 'hud';
hud.innerHTML = `
  <div class="title">FALCON 9 · CAPE CANAVERAL</div>
  <div class="row">T+ <b id="hudT">00:00.0</b></div>
  <div class="row">ALT <b id="hudAlt">0.0</b> km</div>
  <div class="row">VEL <b id="hudVel">0.00</b> km/s</div>
  <div class="row">ACC <b id="hudAcc">+0.0</b> m/s² · PITCH <b id="hudPitch">0.0°</b></div>
  <div class="row">SPEED <b id="hudSpd">×1</b><span id="hudPaused" class="badge" style="display:none">PAUSED</span></div>
  <div class="btns">
    <button id="b1">×1</button><button id="b10">×10</button><button id="b30">×30</button>
    <button id="bPause">Pause</button><button id="bReset">Reset</button>
  </div>
  <div class="hint">keys 1 / 2 / 3 → speed · space → pause · R → reset</div>
`;
const styleEl = document.createElement('style');
styleEl.textContent = `
  #hud { position: fixed; top: 14px; left: 14px; z-index: 10; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color: #eaf2f8; background: rgba(8,14,22,0.55); border: 1px solid rgba(255,255,255,0.14); border-radius: 10px; padding: 10px 12px; backdrop-filter: blur(6px); user-select: none; box-shadow: 0 4px 24px rgba(0,0,0,0.35); max-width: 260px; }
  #hud .title { font-size: 11px; letter-spacing: 0.16em; color: #9fc0dd; margin-bottom: 6px; font-weight: 700; }
  #hud .row { font-size: 13px; line-height: 1.6; font-variant-numeric: tabular-nums; }
  #hud .row b { color: #ffd28a; font-weight: 600; }
  #hud .btns { display: flex; gap: 6px; margin-top: 8px; flex-wrap: wrap; }
  #hud button { background: rgba(255,255,255,0.08); color: #e8f0f8; border: 1px solid rgba(255,255,255,0.22); font: inherit; border-radius: 6px; padding: 4px 8px; cursor: pointer; font-size: 12px; }
  #hud button:hover { background: rgba(255,255,255,0.18); }
  #hud button.active { background: #ffd28a; color: #1a1410; border-color: #ffd28a; font-weight: 700; }
  #hud .hint { font-size: 10px; color: #8fa8bd; margin-top: 6px; letter-spacing: 0.03em; }
  #hud .badge { display: inline-block; margin-left: 6px; background: #ff5d3a; color: #fff; border-radius: 4px; padding: 1px 6px; font-size: 10px; letter-spacing: 0.1em; }
  #vignette { position: fixed; inset: 0; pointer-events: none; background: radial-gradient(ellipse at center, transparent 58%, rgba(2,4,12,0.38) 100%); z-index: 5; }
`;
document.head.appendChild(styleEl);
document.body.appendChild(hud);
const vignette = document.createElement('div');
vignette.id = 'vignette';
document.body.appendChild(vignette);

const hudT = document.getElementById('hudT')!;
const hudAlt = document.getElementById('hudAlt')!;
const hudVel = document.getElementById('hudVel')!;
const hudAcc = document.getElementById('hudAcc')!;
const hudPitch = document.getElementById('hudPitch')!;
const hudSpd = document.getElementById('hudSpd')!;
const hudPaused = document.getElementById('hudPaused')!;
const b1 = document.getElementById('b1') as HTMLButtonElement;
const b10 = document.getElementById('b10') as HTMLButtonElement;
const b30 = document.getElementById('b30') as HTMLButtonElement;
const bPause = document.getElementById('bPause') as HTMLButtonElement;
const bReset = document.getElementById('bReset') as HTMLButtonElement;

function fmtT(t: number): string {
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  const ss = s < 10 ? '0' + s.toFixed(1) : s.toFixed(1);
  return String(m).padStart(2, '0') + ':' + ss;
}

function refreshButtons() {
  b1.classList.toggle('active', viewerSpeed === 1);
  b10.classList.toggle('active', viewerSpeed === 10);
  b30.classList.toggle('active', viewerSpeed === 30);
  bPause.textContent = rocketObj.paused ? 'Resume' : 'Pause';
}

function setViewerSpeed(v: 1 | 10 | 30) {
  viewerSpeed = v;
  refreshButtons();
}

b1.addEventListener('click', () => { setViewerSpeed(1); b1.blur(); });
b10.addEventListener('click', () => { setViewerSpeed(10); b10.blur(); });
b30.addEventListener('click', () => { setViewerSpeed(30); b30.blur(); });
bPause.addEventListener('click', () => { rocketObj.paused = !rocketObj.paused; refreshButtons(); bPause.blur(); });
bReset.addEventListener('click', () => { rocketObj.reset(); bReset.blur(); });

window.addEventListener('keydown', (e) => {
  if (e.key === '1') setViewerSpeed(1);
  else if (e.key === '2') setViewerSpeed(10);
  else if (e.key === '3') setViewerSpeed(30);
  else if (e.code === 'Space') { e.preventDefault(); rocketObj.paused = !rocketObj.paused; refreshButtons(); }
  else if (e.key === 'r' || e.key === 'R') rocketObj.reset();
});

function updateHUD(s: { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number }) {
  hudT.textContent = fmtT(s.t);
  hudAlt.textContent = (s.alt / 1000).toFixed(1);
  hudVel.textContent = (s.vel / 1000).toFixed(2);
  hudAcc.textContent = (s.acc >= 0 ? '+' : '') + s.acc.toFixed(1);
  hudPitch.textContent = (s.pitch * 180 / Math.PI).toFixed(1) + '°';
  hudSpd.textContent = '×' + s.speed;
  hudPaused.style.display = rocketObj.paused ? '' : 'none';
  refreshButtons();
}

// ============================= Rocket API =============================
const rocketObj = {
  trail: trail,
  paused: false,
  reset() {
    resetSim();
    clearClouds();
    clearPuffs();
    snapCameraToPad();
    refreshButtons();
  },
  step(dt: number) {
    stepSim(dt);
  },
  state() {
    return stateOf();
  }
};
(window as any).__rocket = rocketObj;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

// ============================= Post-processing =============================
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.5, 0.55, 0.9);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

// ============================= Resize =============================
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

// ============================= Main loop =============================
const clock = new THREE.Clock();
let elapsed = 0;
let readySet = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  elapsed += dt;

  const speed = currentSpeed();
  if (!rocketObj.paused) {
    rocketObj.step(Math.min(dt, 1 / 30) * speed);
  }
  const s = rocketObj.state();

  // Rocket pose
  const rocketPos = new THREE.Vector3(simX, PAD_TOP + simY, simZ);
  rocketGroup.position.copy(rocketPos);
  rocketGroup.rotation.z = -s.pitch;
  beacon.visible = (elapsed % 1.4) < 0.18;

  // Plume & ignition light
  const burnActive = simT < BURN_TIME;
  plume.visible = burnActive;
  coreSprite.visible = burnActive;
  engineLight.visible = burnActive;
  if (burnActive) {
    const alt = Math.max(simY, 0);
    const wid = 1 + Math.min(alt, 100000) * 0.0009;
    plume.scale.set(wid, 14 + Math.min(alt, 100000) * 0.0014, wid);
    plumeMat.uniforms.uTime.value = elapsed;
    plumeMat.uniforms.uFlicker.value = 0.8 + 0.2 * Math.sin(elapsed * 73.0) + Math.random() * 0.15;
    plumeMat.uniforms.uAlpha.value = 0.95;
    plumeMat.uniforms.uBands.value = Math.max(0, 1 - alt / 35000);
    const flick = 0.75 + Math.random() * 0.35;
    coreMat.opacity = 0.85 * flick;
    coreSprite.scale.setScalar((6.5 + 1.8 * Math.sin(elapsed * 51)) * (1 + Math.random() * 0.15));
    engineLight.intensity = 9000 + Math.sin(elapsed * 61.0) * 2500 + Math.random() * 3500;
  }
  trenchGlow.visible = burnActive && simY < 60;
  if (trenchGlow.visible) {
    trenchGlowMat.opacity = 0.5 + Math.random() * 0.25;
    const sc = 15 + Math.random() * 5;
    trenchGlow.scale.set(sc, sc, 1);
  }

  // Clouds & puffs
  if (!rocketObj.paused) {
    const alt = simY;
    if (burnActive && alt < 170) {
      const rate = 105 * (1 - alt / 170);
      cloudAcc += rate * dt;
      while (cloudAcc >= 1) { cloudAcc -= 1; spawnCloud(); }
    }
    updateClouds(dt);
    puffAcc += dt / 0.055;
    while (puffAcc >= 1) { puffAcc -= 1; if (simY > 0.5 && simY < 120000) spawnPuff(); }
    updatePuffs(dt);
    driftTrail(dt);
  }
  updateTrailLine();

  // Atmosphere
  updateSkyAndFog(simY + PAD_TOP);
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  starMat.opacity = THREE.MathUtils.smoothstep(simY + PAD_TOP, 70000, 100000) * 0.95;

  // Camera
  updateCamera(dt, rocketPos);

  // HUD
  updateHUD(s);

  composer.render();

  if (!readySet) { readySet = true; (window as any).__ready = true; }
});

snapCameraToPad();
refreshButtons();
```