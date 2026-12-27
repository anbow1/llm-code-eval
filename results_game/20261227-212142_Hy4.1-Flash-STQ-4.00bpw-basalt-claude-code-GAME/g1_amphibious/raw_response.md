```ts
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// ---------- Constants ----------
const G = 9.81;
const WATER_DENSITY = 1000;
const FIXED_DT = 1 / 120;
const L = 6.74;          // length
const W = 2.94;          // width over tracks
const HULL_W = 2.64;
const CLEARANCE = 0.37;
const HULL_H = 18 / (L * HULL_W); // 1.011 m -> 18 m3 watertight hull
const WHEEL_R = 0.3;
const HULL_VOLUME = 18;

// ---------- Terrain ----------
export function groundHeight(x: number, z: number): number {
  const ax = Math.abs(x);
  let h: number;
  if (ax <= 12) h = -4;
  else if (ax < 45) {
    const u = (ax - 12) / 33;
    h = -4 + 6 * (u - 0.2 * Math.sin(2 * Math.PI * u) / (2 * Math.PI));
  } else h = 2;
  const amp = ax < 50 ? 0.028 : 0.012;
  return h + amp * (0.6 * Math.sin(x * 0.17 + z * 0.11) + 0.4 * Math.sin(z * 0.07 - x * 0.09));
}

function waveHeight(x: number, z: number, t: number): number {
  return 0.042 * (0.4 * Math.sin(0.55 * x + 1.35 * t + 0.42 * z)
    + 0.32 * Math.sin(0.31 * x - 0.82 * z + 1.05 * t)
    + 0.28 * Math.sin(1.05 * z + 1.75 * t - 0.47 * x));
}

// ---------- Renderer / Scene ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xa9c3d2);
scene.fog = new THREE.FogExp2(0xb4c9d2, 0.0042);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 900);
camera.position.set(-55, 12, 24);

const sun = new THREE.DirectionalLight(0xfff2dc, 2.6);
sun.position.set(-60, 90, 50);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50;
sun.shadow.camera.right = 50;
sun.shadow.camera.top = 50;
sun.shadow.camera.bottom = -50;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 260;
sun.shadow.bias = -0.0005;
scene.add(sun);
scene.add(new THREE.HemisphereLight(0xd7e9f7, 0x5d6446, 1.05));

// ---------- Deterministic noise & procedural textures ----------
let seed = 137;
function rand(): number {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
}
function hash2(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
function smoothNoise(x: number, z: number): number {
  const xi = Math.floor(x), zi = Math.floor(z);
  const fx = x - xi, fz = z - zi;
  const sx = fx * fx * (3 - 2 * fx), sz = fz * fz * (3 - 2 * fz);
  const a = hash2(xi, zi), b = hash2(xi + 1, zi);
  const c = hash2(xi, zi + 1), d = hash2(xi + 1, zi + 1);
  return (a + (b - a) * sx) * (1 - sz) + (c + (d - c) * sx) * sz;
}
function noise2(x: number, z: number): number {
  return 0.6 * smoothNoise(x, z) + 0.3 * smoothNoise(x * 2.3, z * 2.3) + 0.1 * smoothNoise(x * 5.1, z * 5.1);
}
function canvasTexture(c: HTMLCanvasElement, srgb = true): THREE.CanvasTexture {
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  if (srgb) tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// Sky dome and environment map for PBR reflections
const skyCanvas = document.createElement('canvas');
skyCanvas.width = 16; skyCanvas.height = 256;
{
  const ctx = skyCanvas.getContext('2d')!;
  const grad = ctx.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0.0, '#4677a6');
  grad.addColorStop(0.35, '#7ba5c5');
  grad.addColorStop(0.56, '#b9ced8');
  grad.addColorStop(0.62, '#d7d9cb');
  grad.addColorStop(1.0, '#8a9576');
  ctx.fillStyle = grad; ctx.fillRect(0, 0, 16, 256);
  // Soft high haze and thin cloud bands
  for (let i = 0; i < 4; i++) {
    const y = 70 + i * 22;
    const cg = ctx.createLinearGradient(0, y - 10, 0, y + 10);
    cg.addColorStop(0, 'rgba(255,255,255,0)');
    cg.addColorStop(0.5, `rgba(240,246,248,${0.16 - i * 0.02})`);
    cg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = cg; ctx.fillRect(0, y - 10, 16, 20);
  }
}
const skyTex = canvasTexture(skyCanvas);
skyTex.wrapS = THREE.ClampToEdgeWrapping;
const skyMat = new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false, depthWrite: false });
const skyDome = new THREE.Mesh(new THREE.SphereGeometry(460, 32, 20), skyMat);
scene.add(skyDome);
{
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.add(new THREE.Mesh(new THREE.SphereGeometry(50, 24, 16), skyMat));
  const envGround = new THREE.Mesh(new THREE.PlaneGeometry(100, 100),
    new THREE.MeshBasicMaterial({ color: 0x6d7452, side: THREE.DoubleSide }));
  envGround.rotation.x = -Math.PI / 2; envGround.position.y = -5;
  envScene.add(envGround);
  scene.environment = pmrem.fromScene(envScene, 0.04).texture;
  pmrem.dispose();
}
// Sun glow disc on the sky
{
  const cc = document.createElement('canvas'); cc.width = cc.height = 128;
  const ctx = cc.getContext('2d')!;
  const g = ctx.createRadialGradient(64, 64, 2, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,250,230,1)');
  g.addColorStop(0.15, 'rgba(255,244,210,0.8)');
  g.addColorStop(1, 'rgba(255,240,200,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map: canvasTexture(cc), transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending,
  }));
  sprite.position.set(-250, 320, 230); sprite.scale.set(95, 95, 1);
  scene.add(sprite);
}

// Ground diffuse texture: soil grain and dry grass streaks
const groundCanvas = document.createElement('canvas');
groundCanvas.width = groundCanvas.height = 256;
{
  const ctx = groundCanvas.getContext('2d')!;
  ctx.fillStyle = '#c8c8bc'; ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) {
    const x = rand() * 256, y = rand() * 256, r = 1 + rand() * 9;
    const v = Math.floor(175 + (rand() - 0.5) * 65);
    ctx.fillStyle = `rgba(${v},${v - 3},${v - 14},${0.08 + rand() * 0.16})`;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  }
  for (let i = 0; i < 550; i++) {
    ctx.strokeStyle = `rgba(110,105,82,${0.06 + rand() * 0.14})`;
    ctx.lineWidth = 0.6 + rand();
    const x = rand() * 256, y = rand() * 256;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (rand() - 0.5) * 12, y + 5 + rand() * 14); ctx.stroke();
  }
}
const groundTex = canvasTexture(groundCanvas);
groundTex.repeat.set(96, 96);

// ---------- Terrain mesh ----------
{
  const segX = 240, segZ = 200;
  const g = new THREE.PlaneGeometry(400, 400, segX, segZ);
  g.rotateX(-Math.PI / 2);
  const pos = g.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const c = new THREE.Color();
  const mud = new THREE.Color(0x6b5b42), wetMud = new THREE.Color(0x4b4331);
  const grass1 = new THREE.Color(0x677942), grass2 = new THREE.Color(0x4a5e32);
  const dry = new THREE.Color(0x93865a), bed = new THREE.Color(0x3e4332);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    const y = groundHeight(x, z);
    pos.setY(i, y);
    const n = noise2(x * 0.06, z * 0.06), n2 = noise2(x * 0.22, z * 0.22);
    const shoreN = noise2(x * 0.14 + 4.1, z * 0.14 - 2.3);
    const mudEdge = 0.5 + (shoreN - 0.5) * 1.0;
    if (y < -0.4) c.copy(bed).lerp(mud, Math.max(0, (y + 4) / 3.6) * 0.35);
    else if (y < mudEdge) c.copy(wetMud).lerp(mud, Math.max(0, Math.min(1, (y + 0.4) / (mudEdge + 0.4))));
    else {
      c.copy(grass1).lerp(grass2, n);
      c.lerp(dry, Math.max(0, (n2 - 0.55) * 1.1));
      c.lerp(mud, Math.max(0, Math.min(1, (mudEdge + 0.45 - y) / 0.45)) * 0.7);
    }
    c.offsetHSL(0, 0, (n2 - 0.5) * 0.045);
    colors[i * 3] = c.r; colors[i * 3 + 1] = c.g; colors[i * 3 + 2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  g.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({
    map: groundTex, vertexColors: true, roughness: 0.96, metalness: 0.0,
  });
  const mesh = new THREE.Mesh(g, m);
  mesh.receiveShadow = true;
  scene.add(mesh);
}

// ---------- Water mesh ----------
const waterGeo = new THREE.PlaneGeometry(400, 400, 160, 160);
waterGeo.rotateX(-Math.PI / 2);
{
  const pos = waterGeo.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const c = new THREE.Color();
  const shallow = new THREE.Color(0x516754), mid = new THREE.Color(0x25464c), deep = new THREE.Color(0x163039);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    const depth = -groundHeight(x, z);
    if (depth < 2.2) c.copy(shallow).lerp(mid, Math.max(0, depth) / 2.2);
    else c.copy(mid).lerp(deep, Math.min(1, (depth - 2.2) / 2));
    colors[i * 3] = c.r; colors[i * 3 + 1] = c.g; colors[i * 3 + 2] = c.b;
  }
  waterGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
}
// Small ripple normal map
const rippleCanvas = document.createElement('canvas');
rippleCanvas.width = rippleCanvas.height = 128;
{
  const ctx = rippleCanvas.getContext('2d')!;
  const img = ctx.createImageData(128, 128);
  for (let y = 0; y < 128; y++) for (let x = 0; x < 128; x++) {
    const u = x / 128 * Math.PI * 2, w = y / 128 * Math.PI * 2;
    const dx = Math.cos(u * 3 + Math.sin(w * 2)) * 0.35 + Math.cos(u * 7 - w * 5) * 0.15;
    const dy = Math.cos(w * 4 + Math.sin(u * 3)) * 0.35 + Math.sin(w * 6 + u * 3) * 0.15;
    const i = (y * 128 + x) * 4;
    img.data[i] = 128 + dx * 90; img.data[i + 1] = 128 + dy * 90; img.data[i + 2] = 245;
    img.data[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
}
const rippleTex = canvasTexture(rippleCanvas, false);
rippleTex.repeat.set(26, 26);
const waterMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, vertexColors: true, normalMap: rippleTex,
  normalScale: new THREE.Vector2(0.11, 0.11),
  roughness: 0.24, metalness: 0.03, transparent: true, opacity: 0.94,
  side: THREE.DoubleSide,
});
const waterMesh = new THREE.Mesh(waterGeo, waterMat);
waterMesh.position.y = 0;
waterMesh.receiveShadow = true;
scene.add(waterMesh);

// ---------- Shoreline foam ribbons ----------
const foamCanvas = document.createElement('canvas');
foamCanvas.width = 256; foamCanvas.height = 64;
{
  const ctx = foamCanvas.getContext('2d')!;
  const img = ctx.createImageData(256, 64);
  for (let y = 0; y < 64; y++) for (let x = 0; x < 256; x++) {
    const nx = x / 256, ny = y / 64;
    const fade = Math.sin(ny * Math.PI);
    const n = noise2(x * 0.08, y * 0.16);
    const a = Math.max(0, (n - 0.36) * 1.7) * fade * fade;
    const i = (y * 256 + x) * 4;
    img.data[i] = 224; img.data[i + 1] = 236; img.data[i + 2] = 232;
    img.data[i + 3] = Math.min(255, a * 210);
  }
  ctx.putImageData(img, 0, 0);
}
const shoreFoamTex = canvasTexture(foamCanvas);
shoreFoamTex.repeat.set(28, 1);
for (const side of [-1, 1]) {
  const ribbon = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 400),
    new THREE.MeshBasicMaterial({ map: shoreFoamTex, transparent: true, opacity: 0.72, depthWrite: false }));
  ribbon.rotation.x = -Math.PI / 2;
  ribbon.position.set(side * 12.3, 0.035, 0);
  scene.add(ribbon);
}

// ---------- Vegetation ----------
const dummy = new THREE.Object3D();
const vcol = new THREE.Color();
function scatter(geo: THREE.BufferGeometry, mat: THREE.Material, count: number,
  place: (i: number) => { x: number; z: number; y?: number; s: number; rot?: number; col: number } | null): THREE.InstancedMesh {
  const im = new THREE.InstancedMesh(geo, mat, count);
  let n = 0;
  for (let i = 0; i < count; i++) {
    const p = place(i);
    if (!p) continue;
    dummy.position.set(p.x, p.y !== undefined ? p.y : groundHeight(p.x, p.z), p.z);
    dummy.rotation.set(0, p.rot !== undefined ? p.rot : rand() * 6.28, 0);
    dummy.scale.setScalar(p.s);
    dummy.updateMatrix();
    im.setMatrixAt(n, dummy.matrix);
    im.setColorAt(n, vcol.setHex(p.col));
    n++;
  }
  im.count = n;
  im.instanceMatrix.needsUpdate = true;
  if (im.instanceColor) im.instanceColor.needsUpdate = true;
  scene.add(im);
  return im;
}
const vegMat = new THREE.MeshStandardMaterial({ roughness: 0.94, metalness: 0, side: THREE.DoubleSide });
function mergeParts(parts: THREE.BufferGeometry[]): THREE.BufferGeometry {
  const m = mergeGeometries(parts, false)!;
  for (const p of parts) p.dispose();
  return m;
}
// Low grass tufts: three thin blades per tuft
{
  const blades: THREE.BufferGeometry[] = [];
  for (const [dx, tilt] of [[-0.07, 0.34], [0, -0.06], [0.07, -0.34]] as const) {
    const b = new THREE.ConeGeometry(0.032, 0.34, 3);
    b.rotateZ(tilt); b.translate(dx, 0.16, 0);
    blades.push(b);
  }
  const g = mergeParts(blades);
  scatter(g, vegMat, 2400, () => {
    const x = (rand() < 0.5 ? -1 : 1) * (13.5 + rand() * 115);
    const z = (rand() - 0.5) * 260;
    if (groundHeight(x, z) < 0.3) return null;
    return { x, z, s: 0.75 + rand() * 1.0, col: rand() < 0.5 ? 0x536631 : (rand() < 0.5 ? 0x68773c : 0x435529) };
  });
}
// Reeds along both water lines
{
  const g = new THREE.CylinderGeometry(0.01, 0.022, 1.35, 4);
  g.translate(0, 0.67, 0);
  scatter(g, vegMat, 900, () => {
    const side = rand() < 0.5 ? -1 : 1;
    const x = side * (11.6 + rand() * 3.0);
    const z = (rand() - 0.5) * 250;
    if (side > 0 && z > -5 && z < 28 && rand() < 0.82) return null;
    return { x, z, y: Math.min(groundHeight(x, z), 0.15) - 0.05, s: 0.6 + rand() * 0.9,
      col: rand() < 0.4 ? 0x83794b : 0x576a37 };
  });
}
// Bushes: irregular low foliage clumps
{
  const parts: THREE.BufferGeometry[] = [];
  for (const [ox, oy, oz, r] of [[0, 0.55, 0, 0.75], [0.55, 0.42, 0.2, 0.55], [-0.48, 0.4, -0.25, 0.5]] as const) {
    const b = new THREE.IcosahedronGeometry(r, 1);
    b.scale(1, 0.78, 1); b.translate(ox, oy, oz);
    parts.push(b);
  }
  const g = mergeParts(parts);
  scatter(g, vegMat, 300, () => {
    const x = (rand() < 0.5 ? -1 : 1) * (16 + rand() * 110);
    const z = (rand() - 0.5) * 240;
    if (Math.abs(z) < 14 && Math.abs(x) < 72) return null;
    if (z > 2 && z < 26 && Math.abs(x) < 75) return null;
    return { x, z, s: 0.55 + rand() * 1.25, col: rand() < 0.5 ? 0x45582b : 0x374a25 };
  });
}
// Deciduous trees: trunks and multi-lobed, irregular crowns
const trunkGeo = new THREE.CylinderGeometry(0.12, 0.24, 3.6, 6);
trunkGeo.translate(0, 1.8, 0);
const canopyParts: THREE.BufferGeometry[] = [];
for (const [ox, oy, oz, r, sy] of [
  [0, 4.5, 0, 1.5, 0.85], [0.95, 4.1, 0.3, 1.15, 0.8], [-0.85, 4.25, -0.4, 1.2, 0.85],
  [0.2, 5.4, -0.3, 1.0, 0.75], [-0.3, 3.75, 0.8, 0.95, 0.8],
] as const) {
  const b = new THREE.IcosahedronGeometry(r, 1);
  b.scale(1, sy, 1); b.translate(ox, oy, oz);
  canopyParts.push(b);
}
const canopyGeo = mergeParts(canopyParts);
const trunkMat = new THREE.MeshStandardMaterial({ color: 0x453827, roughness: 0.95 });
const treePos: { x: number; z: number; s: number }[] = [];
for (let i = 0; i < 190; i++) {
  const x = (rand() < 0.5 ? -1 : 1) * (24 + rand() * 145);
  const z = (rand() - 0.5) * 270;
  if (Math.abs(z) < 20 && Math.abs(x) < 78) continue;
  if (z > -2 && z < 26 && Math.abs(x) < 80) continue;
  treePos.push({ x, z, s: 0.7 + rand() * 0.8 });
}
scatter(trunkGeo, trunkMat, treePos.length, (i) => ({ ...treePos[i], col: 0xffffff }));
scatter(canopyGeo, vegMat, treePos.length, (i) => ({
  ...treePos[i], col: rand() < 0.5 ? 0x3b4f28 : (rand() < 0.5 ? 0x304322 : 0x4b5e33),
}));
// Distant wooded horizon: mixed rounded and conical silhouettes softened by haze
{
  const round = new THREE.IcosahedronGeometry(2.5, 1);
  round.scale(1, 1.35, 1); round.translate(0, 6.4, 0);
  const cone = new THREE.ConeGeometry(2.1, 9, 7);
  cone.translate(0, 4.5, 0);
  for (const g of [round, cone]) {
    scatter(g, vegMat, 160, (i) => {
      const x = -200 + (i / 160) * 400 + (rand() - 0.5) * 8;
      const z = -145 - rand() * 45;
      return { x, z, s: 0.7 + rand() * 0.85, col: rand() < 0.5 ? 0x43583a : 0x4e6243 };
    });
  }
}

function paintTexture(base: string, dirty: boolean): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 900; i++) {
    const x = rand() * 256, y = rand() * 256, r = 2 + rand() * 16;
    const v = Math.floor((rand() - 0.5) * 40);
    ctx.fillStyle = `rgba(${88 + v},${96 + v},${56 + v},${0.03 + rand() * 0.09})`;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  }
  for (let i = 0; i < 180; i++) {
    ctx.strokeStyle = `rgba(30,32,20,${0.05 + rand() * 0.14})`;
    ctx.lineWidth = 0.5 + rand() * 1.5;
    const x = rand() * 256, y = rand() * 256;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (rand() - 0.5) * 30, y + (rand() - 0.5) * 30); ctx.stroke();
  }
  if (dirty) {
    const grad = ctx.createLinearGradient(0, 160, 0, 256);
    grad.addColorStop(0, 'rgba(74,58,36,0)');
    grad.addColorStop(1, 'rgba(72,54,32,0.75)');
    ctx.fillStyle = grad; ctx.fillRect(0, 160, 256, 96);
    for (let i = 0; i < 260; i++) {
      ctx.fillStyle = `rgba(64,48,30,${0.1 + rand() * 0.3})`;
      ctx.beginPath(); ctx.arc(rand() * 256, 185 + rand() * 71, 1 + rand() * 6, 0, Math.PI * 2); ctx.fill();
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.repeat.set(2, 1);
  return tex;
}

const oliveMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, map: paintTexture('#525c36', false), roughness: 0.72, metalness: 0.16,
});
const turretMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, map: paintTexture('#455030', false), roughness: 0.76, metalness: 0.15,
});
const hullMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, map: paintTexture('#4d5633', true), roughness: 0.82, metalness: 0.14,
});
const darkSteel = new THREE.MeshStandardMaterial({ color: 0x2a2d24, roughness: 0.88, metalness: 0.35 });
const rubberMat = new THREE.MeshStandardMaterial({ color: 0x22231d, roughness: 0.96, metalness: 0.05 });
const wornMetal = new THREE.MeshStandardMaterial({ color: 0x6c6e5e, roughness: 0.55, metalness: 0.55 });
const mudMat = new THREE.MeshStandardMaterial({ color: 0x3b3223, roughness: 0.98, metalness: 0.02 });

// ---------- Vehicle ----------
const vehicle = new THREE.Group();
vehicle.rotation.order = 'YZX';
scene.add(vehicle);
function addPart(geo: THREE.BufferGeometry, mat: THREE.Material, x: number, y: number, z: number, name?: string): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true;
  if (name) m.name = name;
  vehicle.add(m);
  return m;
}

// Watertight hull: low body, long flat ribbed glacis, sharp nose
const hullShape = new THREE.Shape();
hullShape.moveTo(3.37, 0.55);
hullShape.lineTo(1.95, 1.38);
hullShape.lineTo(-3.22, 1.38);
hullShape.lineTo(-3.37, 1.18);
hullShape.lineTo(-3.37, 0.42);
hullShape.lineTo(3.10, 0.42);
hullShape.closePath();
const hullGeo = new THREE.ExtrudeGeometry(hullShape, {
  depth: HULL_W - 0.08, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.02, bevelSegments: 2,
});
hullGeo.translate(0, 0, -(HULL_W - 0.08) / 2);
// UVs on extruded faces are world-ish; scale for texture tiling
{
  const uv = hullGeo.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 0.25, uv.getY(i) * 0.5);
}
const hullMesh = new THREE.Mesh(hullGeo, hullMat);
hullMesh.name = 'hull';
hullMesh.castShadow = true; hullMesh.receiveShadow = true;
vehicle.add(hullMesh);

// Ribs on the front glacis
const glacisAngle = Math.atan2(1.38 - 0.55, 3.37 - 1.95);
for (let i = 0; i < 8; i++) {
  const f = (i + 0.5) / 8;
  const x = 3.37 - f * (3.37 - 1.95);
  const y = 0.55 + f * (1.38 - 0.55);
  const rib = addPart(new THREE.BoxGeometry(0.055, 0.028, HULL_W - 0.22), wornMetal,
    x, y + 0.025, 0);
  rib.rotation.z = glacisAngle;
}
// Nose splash guard / folding trim vane
const vaneGeo = new THREE.BoxGeometry(0.06, 0.85, HULL_W - 0.14);
vaneGeo.translate(0, 0.425, 0);
const trimVane = addPart(vaneGeo, hullMat, 3.30, 0.57, 0);
trimVane.rotation.z = -0.05;
// Driver's periscope block and hatch
addPart(new THREE.BoxGeometry(0.36, 0.09, 0.44), darkSteel, 1.45, 1.42, 0.45);
addPart(new THREE.BoxGeometry(0.46, 0.05, 0.42), oliveMat, 1.25, 1.41, 0.0);
// Roof hatches
for (const hz of [-0.78, 0.78]) {
  addPart(new THREE.CylinderGeometry(0.28, 0.28, 0.045, 16), oliveMat, 0.72, 1.41, hz);
  addPart(new THREE.BoxGeometry(0.12, 0.025, 0.04), wornMetal, 0.72, 1.44, hz);
}
// Rear troop doors, hinges and stowage
for (const dz of [-0.62, 0.62]) {
  addPart(new THREE.BoxGeometry(0.05, 0.82, 0.58), oliveMat, -3.34, 0.88, dz);
  for (const hy of [0.62, 1.12]) addPart(new THREE.BoxGeometry(0.07, 0.08, 0.09), darkSteel, -3.36, hy, dz + Math.sign(dz) * 0.26);
}
addPart(new THREE.BoxGeometry(0.55, 0.28, 0.75), mudMat, -2.85, 1.52, -0.92);
addPart(new THREE.BoxGeometry(0.3, 0.16, 1.9), oliveMat, -2.3, 1.46, 0);
// Side skirts over tracks
for (const side of [-1, 1]) {
  const skirt = addPart(new THREE.BoxGeometry(5.95, 0.66, 0.055), hullMat, -0.05, 0.86, side * 1.45);
  skirt.name = side < 0 ? 'skirt_L' : 'skirt_R';
  for (let i = 0; i < 4; i++) {
    addPart(new THREE.BoxGeometry(0.03, 0.64, 0.07), darkSteel, -2.4 + i * 1.6, 0.86, side * 1.46);
  }
  addPart(new THREE.BoxGeometry(1.1, 0.14, 0.07), mudMat, 2.1, 0.55, side * 1.46);
}

// Turret: small flat cone in the middle
addPart(new THREE.CylinderGeometry(1.20, 1.22, 0.06, 24), darkSteel, -0.35, 1.40, 0);
const turretMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.72, 1.16, 0.44, 24), turretMat);
turretMesh.name = 'turret';
turretMesh.position.set(-0.35, 1.60, 0);
turretMesh.castShadow = true; turretMesh.receiveShadow = true;
vehicle.add(turretMesh);
addPart(new THREE.CylinderGeometry(0.34, 0.36, 0.16, 16), oliveMat, -0.15, 1.88, 0.56);
addPart(new THREE.CylinderGeometry(0.31, 0.31, 0.035, 16), wornMetal, -0.15, 1.97, 0.56);
addPart(new THREE.CylinderGeometry(0.22, 0.26, 0.11, 14), darkSteel, -0.95, 1.86, -0.42);
addPart(new THREE.BoxGeometry(0.42, 0.32, 0.40), oliveMat, 0.48, 1.60, 0);
// Short gun barrel
const gunMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.066, 1.85, 12), darkSteel);
gunMesh.name = 'gun_barrel';
gunMesh.rotation.z = -Math.PI / 2;
gunMesh.position.set(1.52, 1.62, 0);
gunMesh.castShadow = true;
vehicle.add(gunMesh);
addPart(new THREE.CylinderGeometry(0.082, 0.082, 0.28, 12), wornMetal, 1.15, 1.62, 0).rotation.z = -Math.PI / 2;
addPart(new THREE.CylinderGeometry(0.075, 0.075, 0.16, 12), darkSteel, 2.42, 1.62, 0).rotation.z = -Math.PI / 2;
// Antenna
const antenna = addPart(new THREE.CylinderGeometry(0.008, 0.015, 1.5, 6), darkSteel, -1.18, 2.12, 0.88);
antenna.name = 'antenna';
antenna.castShadow = false;

// Running gear: track belts, road wheels, sprockets, idlers, rollers
const wheelMeshes: THREE.Object3D[] = [];
const trackLinkGeo = new THREE.BoxGeometry(0.18, 0.055, 0.46);
const grouserGeo = new THREE.BoxGeometry(0.055, 0.025, 0.46);
const TRACK_Z = W / 2 - 0.22;
function trackPathPoint(s: number): { x: number; y: number; a: number } {
  // total perimeter: 2*5.5 + 2*pi*0.44 = 13.764
  const straight = 5.5, arc = Math.PI * 0.44, per = 2 * straight + 2 * arc;
  s = ((s % per) + per) % per;
  if (s < straight) return { x: -2.75 + s, y: 0.045, a: 0 };
  s -= straight;
  if (s < arc) {
    const th = -Math.PI / 2 + s / 0.44;
    return { x: 2.75 + 0.44 * Math.cos(th), y: 0.485 + 0.44 * Math.sin(th), a: th + Math.PI / 2 };
  }
  s -= arc;
  if (s < straight) return { x: 2.75 - s, y: 0.925, a: Math.PI };
  s -= straight;
  const th = Math.PI / 2 + s / 0.44;
  return { x: -2.75 + 0.44 * Math.cos(th), y: 0.485 + 0.44 * Math.sin(th), a: th + Math.PI / 2 };
}
for (const side of ['L', 'R'] as const) {
  const sz = side === 'L' ? -1 : 1;
  const tz = sz * TRACK_Z;
  const trackGroup = new THREE.Group();
  trackGroup.name = 'track_' + side;
  vehicle.add(trackGroup);
  const count = 76;
  const per = 2 * 5.5 + 2 * Math.PI * 0.44;
  const links = new THREE.InstancedMesh(trackLinkGeo, rubberMat, count);
  const grousers = new THREE.InstancedMesh(grouserGeo, darkSteel, count);
  links.castShadow = true; grousers.castShadow = true;
  const mat4 = new THREE.Matrix4(), q4 = new THREE.Quaternion();
  for (let i = 0; i < count; i++) {
    const p = trackPathPoint(i * per / count);
    q4.setFromAxisAngle(new THREE.Vector3(0, 0, 1), p.a);
    mat4.compose(new THREE.Vector3(p.x, p.y, tz), q4, new THREE.Vector3(1, 1, 1));
    links.setMatrixAt(i, mat4);
    const gx = p.x - Math.cos(p.a) * 0.075, gy = p.y - Math.sin(p.a) * 0.075;
    mat4.compose(new THREE.Vector3(gx, gy, tz), q4, new THREE.Vector3(1, 1, 1));
    grousers.setMatrixAt(i, mat4);
  }
  links.instanceMatrix.needsUpdate = true;
  grousers.instanceMatrix.needsUpdate = true;
  trackGroup.add(links, grousers);

  for (let i = 1; i <= 6; i++) {
    const wx = -2.2 + (i - 1) * 0.88;
    const w = new THREE.Mesh(new THREE.CylinderGeometry(WHEEL_R, WHEEL_R, 0.22, 20), darkSteel);
    w.name = `wheel_${side}${i}`;
    w.rotation.x = Math.PI / 2;
    w.position.set(wx, WHEEL_R, tz * 0.96);
    w.castShadow = true;
    vehicle.add(w);
    wheelMeshes.push(w);
    // Hub, rim and spoke bar rotate with the wheel
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.245, 12), wornMetal);
    w.add(hub);
    for (let k = 0; k < 4; k++) {
      const spoke = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.035, 0.235), mudMat);
      spoke.rotation.y = k * Math.PI / 4;
      w.add(spoke);
    }
  }
  // Front drive sprocket and rear idler
  for (const [sx, rad] of [[2.75, 0.42], [-2.75, 0.40]] as const) {
    const sp = new THREE.Mesh(new THREE.CylinderGeometry(rad, rad, 0.24, 18), darkSteel);
    sp.rotation.x = Math.PI / 2;
    sp.position.set(sx, 0.485, tz * 0.96);
    sp.castShadow = true;
    vehicle.add(sp);
    for (let k = 0; k < 10; k++) {
      const tooth = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.07, 0.25), wornMetal);
      const a = k * Math.PI * 2 / 10;
      tooth.position.set(sx + Math.cos(a) * (rad + 0.02), 0.485 + Math.sin(a) * (rad + 0.02), tz * 0.96);
      tooth.rotation.z = a;
      vehicle.add(tooth);
    }
  }
  for (const rx of [-1.5, 0, 1.5]) {
    const roller = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.18, 12), darkSteel);
    roller.rotation.x = Math.PI / 2;
    roller.position.set(rx, 0.86, tz * 0.96);
    vehicle.add(roller);
  }
}

// ---------- Wake: bow wave, foam trail, churned water and spray ----------
const wake = new THREE.Group();
wake.name = 'wake';
wake.visible = false;
scene.add(wake);
const wakeCanvas = document.createElement('canvas');
wakeCanvas.width = wakeCanvas.height = 128;
{
  const ctx = wakeCanvas.getContext('2d')!;
  const img = ctx.createImageData(128, 128);
  for (let y = 0; y < 128; y++) for (let x = 0; x < 128; x++) {
    const u = x / 128, w = y / 128;
    const ex = Math.sin(Math.PI * u), ey = Math.sin(Math.PI * w);
    const n = noise2(x * 0.09, y * 0.09) * 0.6 + noise2(x * 0.25, y * 0.25) * 0.4;
    const a = Math.min(1, Math.max(0, (n - 0.17) * 1.85)) * Math.pow(ex * ey, 0.5);
    const i = (y * 128 + x) * 4;
    img.data[i] = 226; img.data[i + 1] = 237; img.data[i + 2] = 233;
    img.data[i + 3] = Math.min(255, a * 230);
  }
  ctx.putImageData(img, 0, 0);
}
const wakeTex = canvasTexture(wakeCanvas);
wakeTex.wrapS = wakeTex.wrapT = THREE.ClampToEdgeWrapping;
function wakeMat(opacity: number): THREE.MeshBasicMaterial {
  return new THREE.MeshBasicMaterial({
    map: wakeTex, transparent: true, opacity, depthWrite: false, side: THREE.DoubleSide,
  });
}
// Bow wave: two angled crests plus foam patch in front of the hull
const bowFoam = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 2.5), wakeMat(0.58));
bowFoam.rotation.x = -Math.PI / 2;
wake.add(bowFoam);
const bowArms: THREE.Mesh[] = [];
const flatQuat = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2);
for (const s of [-1, 1]) {
  const arm = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 1.4), wakeMat(0.46));
  arm.quaternion.setFromAxisAngle(new THREE.Vector3(0, 1, 0), s * 0.42).multiply(flatQuat);
  wake.add(arm); bowArms.push(arm);
}
// Tapered foam trail that widens behind the tracks
const trailGeo = new THREE.PlaneGeometry(12, 1, 12, 1);
{
  const p = trailGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const u = (p.getX(i) + 6) / 12;
    p.setY(i, p.getY(i) * (2.6 + 3.4 * u));
  }
  trailGeo.computeVertexNormals();
}
const trail = new THREE.Mesh(trailGeo, wakeMat(0.42));
trail.rotation.x = -Math.PI / 2;
wake.add(trail);
// Churned water streaks directly behind each track
const churn: THREE.Mesh[] = [];
for (const s of [-1, 1]) {
  const c = new THREE.Mesh(new THREE.PlaneGeometry(8, 1.05), wakeMat(0.5));
  c.rotation.x = -Math.PI / 2;
  wake.add(c); churn.push(c);
}
// Spray droplets thrown up by the bow and tracks
const sprayGeo = new THREE.IcosahedronGeometry(0.055, 0);
const sprayMat = new THREE.MeshBasicMaterial({ color: 0xd6e4e1, transparent: true, opacity: 0.45, depthWrite: false });
const sprayCount = 24;
const spray = new THREE.InstancedMesh(sprayGeo, sprayMat, sprayCount);
spray.frustumCulled = false;
wake.add(spray);

// ---------- Simulation state ----------
interface Sim {
  t: number;
  x: number; y: number; z: number;
  heading: number; pitch: number; roll: number;
  vx: number; vy: number; vz: number;
  wx: number; wy: number; wz: number; // angular velocity in world frame
  mass: number;
  waves: boolean;
  autopilot: boolean;
  throttle: number;
  steer: number;
  submergedVolume: number;
  afloat: boolean;
  wheelAngle: number;
  accum: number;
  restTimer: number;
  wetness: number;
}
const sim: Sim = {
  t: 0, x: -55, y: 2, z: 0, heading: 0, pitch: 0, roll: 0,
  vx: 0, vy: 0, vz: 0, wx: 0, wy: 0, wz: 0,
  mass: 13200, waves: true, autopilot: true, throttle: 0, steer: 0,
  submergedVolume: 0, afloat: false, wheelAngle: 0, accum: 0, restTimer: 0, wetness: 0,
};

const I_BODY = new THREE.Vector3(
  sim.mass / 12 * (W * W + 2 * 2),
  sim.mass / 12 * (L * L + W * W),
  sim.mass / 12 * (L * L + 2 * 2)
);

function restY(x: number, z: number, mass: number, t: number): number {
  const wl = sim.waves ? waveHeight(x, z, t) : 0;
  return wl - (CLEARANCE + (mass / WATER_DENSITY) / (L * HULL_W));
}

function reset(opts: Partial<Sim> = {}): void {
  sim.t = 0;
  sim.vx = sim.vy = sim.vz = 0;
  sim.wx = sim.wy = sim.wz = 0;
  sim.throttle = sim.steer = 0;
  sim.wheelAngle = 0;
  sim.accum = 0;
  sim.restTimer = 0;
  sim.wetness = 0;
  sim.mass = opts.mass !== undefined ? opts.mass : 13200;
  sim.waves = opts.waves !== undefined ? opts.waves : true;
  sim.autopilot = opts.autopilot !== undefined ? opts.autopilot : true;
  sim.x = opts.x !== undefined ? opts.x : -55;
  sim.z = opts.z !== undefined ? opts.z : 0;
  sim.heading = opts.heading !== undefined ? opts.heading : 0;
  sim.pitch = opts.pitch !== undefined ? opts.pitch : 0;
  sim.roll = opts.roll !== undefined ? opts.roll : 0;
  const gh = groundHeight(sim.x, sim.z);
  sim.y = opts.y !== undefined ? opts.y : (gh < -1.5 ? restY(sim.x, sim.z, sim.mass, 0) : gh);
  I_BODY.set(
    sim.mass / 12 * (W * W + 4),
    sim.mass / 12 * (L * L + W * W),
    sim.mass / 12 * (L * L + 4)
  );
  updateBuoyancyState();
  syncVehicle();
}

function updateBuoyancyState(): void {
  const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(sim.roll, sim.heading, sim.pitch, 'YZX'));
  const pos = new THREE.Vector3(sim.x, sim.y, sim.z);
  let sub = 0, contacts = 0;
  const cellY = CLEARANCE + HULL_H / 2;
  for (const c of CELLS) {
    const wp = new THREE.Vector3(c.x, cellY, c.z).applyQuaternion(q).add(pos);
    const wl = sim.waves ? waveHeight(wp.x, wp.z, sim.t) : 0;
    sub += CELL_V * Math.max(0, Math.min(1, (wl - (wp.y - HULL_H / 2)) / HULL_H));
  }
  for (const side of [-1, 1]) for (const gx of GROUND_X) {
    const wp = new THREE.Vector3(gx, 0, side * (W / 2 - 0.22)).applyQuaternion(q).add(pos);
    if (groundHeight(wp.x, wp.z) > wp.y - 0.02) contacts++;
  }
  sim.submergedVolume = sub;
  sim.afloat = contacts === 0 && sub > sim.mass / WATER_DENSITY * 0.5;
}

function syncVehicle(): void {
  vehicle.position.set(sim.x, sim.y, sim.z);
  vehicle.rotation.set(sim.roll, sim.heading, sim.pitch, 'YZX');
  for (const w of wheelMeshes) w.rotation.set(Math.PI / 2, -sim.wheelAngle, 0);
  // Trim vane rises for swimming, folds back over the glacis on land
  trimVane.rotation.z = 0.95 - (sim.afloat ? 1.0 : 0.0) * Math.min(1, 0.7 + sim.wetness * 0.3);
  hullMat.roughness = 0.82 - 0.42 * sim.wetness;
  hullMat.color.setRGB(1 - 0.16 * sim.wetness, 1 - 0.14 * sim.wetness, 1 - 0.12 * sim.wetness);
  const speed = Math.hypot(sim.vx, sim.vz);
  wake.visible = sim.afloat && (speed > 0.05 || Math.abs(sim.throttle) > 0.01);
  if (wake.visible) {
    const wl = sim.waves ? waveHeight(sim.x, sim.z, sim.t) : 0;
    wake.position.set(sim.x, wl + 0.05, sim.z);
    wake.rotation.set(0, sim.heading, 0);
    const power = Math.min(1, speed / 2);
    bowFoam.position.set(3.55, 0, 0);
    bowFoam.scale.set(0.8 + 0.4 * power, 0.8 + 0.3 * power, 1);
    bowArms[0].position.set(2.45, 0, -1.75 - 0.25 * power);
    bowArms[1].position.set(2.45, 0, 1.75 + 0.25 * power);
    trail.position.set(-6.2, 0, 0);
    (trail.material as THREE.MeshBasicMaterial).opacity = 0.18 + 0.34 * power;
    churn[0].position.set(-4.5, 0, -TRACK_Z);
    churn[1].position.set(-4.5, 0, TRACK_Z);
    (churn[0].material as THREE.MeshBasicMaterial).opacity = 0.22 + 0.32 * power;
    (churn[1].material as THREE.MeshBasicMaterial).opacity = 0.22 + 0.32 * power;
    const s4 = new THREE.Matrix4();
    const q4 = new THREE.Quaternion();
    const sc = new THREE.Vector3();
    const sp = new THREE.Vector3();
    for (let i = 0; i < sprayCount; i++) {
      const side = i % 2 === 0 ? -1 : 1;
      const phase = (sim.t * (1.4 + (i % 5) * 0.13) + i * 0.173) % 1;
      sp.set(3.1 - phase * (3.5 + (i % 4) * 0.5),
        0.1 + Math.sin(phase * Math.PI) * (0.35 + (i % 3) * 0.14),
        side * (1.1 + phase * (1.1 + (i % 3) * 0.25)));
      const size = (0.45 + 0.8 * Math.sin(phase * Math.PI)) * (0.3 + 0.7 * power);
      sc.setScalar(size);
      s4.compose(sp, q4, sc);
      spray.setMatrixAt(i, s4);
    }
    spray.instanceMatrix.needsUpdate = true;
    sprayMat.opacity = 0.12 + 0.28 * power;
  }
}

function state() {
  return {
    t: sim.t, x: sim.x, y: sim.y, z: sim.z,
    heading: sim.heading, pitch: sim.pitch, roll: sim.roll,
    vx: sim.vx, vy: sim.vy, vz: sim.vz,
    mass: sim.mass, submergedVolume: sim.submergedVolume,
    afloat: sim.afloat, wheelAngle: sim.wheelAngle,
  };
}

function autopilot(): void {
  const targetX = 60, targetZ = 0;
  const dx = targetX - sim.x, dz = targetZ - sim.z;
  const dist = Math.hypot(dx, dz);
  const targetHeading = Math.atan2(-dz, dx);
  let err = targetHeading - sim.heading;
  while (err > Math.PI) err -= 2 * Math.PI;
  while (err < -Math.PI) err += 2 * Math.PI;
  sim.steer = Math.max(-1, Math.min(1, -err * 1.4));
  const fwd = sim.vx * Math.cos(sim.heading) - sim.vz * Math.sin(sim.heading);
  const aim = Math.max(0.3, 1 - Math.abs(err) * 0.9);
  const targetSpeed = dist < 3 ? 0 : (sim.afloat ? 1.9 : 5.5) * aim;
  sim.throttle = Math.max(-1, Math.min(1, (targetSpeed - fwd) * 0.8));
  if (dist < 1.0 && Math.abs(fwd) < 0.15) {
    sim.throttle = 0; sim.steer = 0;
    sim.restTimer += FIXED_DT;
  }
}

// Buoyancy grid
const NX = 14, NZ = 6;
const CELL_V = HULL_VOLUME / (NX * NZ);
const CELLS: { x: number; z: number }[] = [];
for (let ix = 0; ix < NX; ix++) {
  for (let iz = 0; iz < NZ; iz++) {
    CELLS.push({
      x: -L / 2 + (ix + 0.5) * L / NX,
      z: -HULL_W / 2 + (iz + 0.5) * HULL_W / NZ,
    });
  }
}
const GROUND_X = [-2.9, -1.93, -0.97, 0, 0.97, 1.93, 2.9];
const R = new THREE.Matrix4(), e = new THREE.Euler();
const v = new THREE.Vector3(), cb = new THREE.Vector3(), force = new THREE.Vector3();
const torque = new THREE.Vector3(), tmp = new THREE.Vector3(), invI = new THREE.Matrix4();

function integrate(dt: number): void {
  sim.t += dt;
  if (sim.autopilot) autopilot();
  e.set(sim.roll, sim.heading, sim.pitch, 'YZX');
  R.makeRotationFromEuler(e);
  const q = new THREE.Quaternion().setFromEuler(e);
  const qInv = q.clone().invert();

  force.set(0, -sim.mass * G, 0);
  torque.set(0, 0, 0);
  const comOffset = v.set(0, 0.65, 0).applyQuaternion(q);
  const comPos = comOffset.clone().add(new THREE.Vector3(sim.x, sim.y, sim.z));
  const pos = new THREE.Vector3(sim.x, sim.y, sim.z);
  const velPoint = new THREE.Vector3();
  const omegaW = new THREE.Vector3(sim.wx, sim.wy, sim.wz);

  // Buoyancy
  cb.set(0, 0, 0);
  let subVol = 0;
  const cellY = CLEARANCE + HULL_H / 2;
  for (const c of CELLS) {
    const local = new THREE.Vector3(c.x, cellY, c.z);
    const rl = local.clone().applyQuaternion(q);
    const wp = rl.clone().add(pos);
    const wl = sim.waves ? waveHeight(wp.x, wp.z, sim.t) : 0;
    const bottom = wp.y - HULL_H / 2;
    const frac = Math.max(0, Math.min(1, (wl - bottom) / HULL_H));
    if (frac <= 0) continue;
    const vol = CELL_V * frac;
    subVol += vol;
    const f = WATER_DENSITY * G * vol;
    velPoint.copy(omegaW).cross(rl).add(new THREE.Vector3(sim.vx, sim.vy, sim.vz));
    const dw = -550 * vol * velPoint.y;
    force.y += f + dw;
    cb.addScaledVector(wp, vol);
    tmp.copy(wp).sub(comPos);
    torque.add(tmp.clone().cross(new THREE.Vector3(0, f + dw, 0)));
  }
  sim.submergedVolume = subVol;
  if (subVol > 0) cb.divideScalar(subVol);

  // Ground springs
  let groundContact = 0;
  const kSpring = 400000, cSpring = 15500;
  for (const side of [-1, 1]) {
    for (const gx of GROUND_X) {
      const local = new THREE.Vector3(gx, 0, side * (W / 2 - 0.22));
      const rl = local.clone().applyQuaternion(q);
      const wp = rl.clone().add(pos);
      const gh = groundHeight(wp.x, wp.z);
      const pen = gh - wp.y;
      if (pen <= 0) continue;
      groundContact++;
      velPoint.copy(omegaW).cross(rl).add(new THREE.Vector3(sim.vx, sim.vy, sim.vz));
      const fn = Math.max(0, kSpring * pen - cSpring * velPoint.y);
      force.y += fn;
      tmp.copy(wp).sub(comPos);
      torque.add(tmp.clone().cross(new THREE.Vector3(0, fn, 0)));
    }
  }

  // Horizontal drag / drive
  const fwdW = new THREE.Vector3(1, 0, 0).applyQuaternion(q);
  fwdW.y = 0; fwdW.normalize();
  const vh = new THREE.Vector3(sim.vx, 0, sim.vz);
  const fwdSpeed = vh.dot(fwdW);
  const speed = vh.length();
  const waterFrac = Math.max(0, Math.min(1, subVol / (sim.mass / WATER_DENSITY)));
  const landFrac = (groundContact > 0 ? 1 : 0) * (1 - waterFrac) * (1 - waterFrac);
  const landTaper = Math.max(0, 1 - Math.pow(Math.max(0, fwdSpeed) / 18.6, 3));
  const waterThrust = sim.throttle * 10000 * waterFrac;
  const landThrust = sim.throttle * 55000 * landFrac * landTaper;
  const dragMag = waterFrac * (4000 * speed + 600 * speed * speed)
    + (1 - waterFrac) * (0.025 * sim.mass * G + 1.0 * speed * speed);
  const driveForce = fwdW.clone().multiplyScalar(waterThrust + landThrust);
  if (speed > 1e-4) {
    force.addScaledVector(vh, -dragMag / speed);
  }
  force.add(driveForce);

  // Steering torque
  const yawSign = -1; // steer=1 turns right (heading decreases)
  const steerAuth = (1 - waterFrac) * (32000 + 6000 * Math.min(1, speed / 5)) + waterFrac * 16000;
  const yawDamp = (1 - waterFrac) * 70000 + waterFrac * 55000;
  torque.y += yawSign * sim.steer * steerAuth - yawDamp * sim.wy;
  // Roll/pitch water damping
  torque.x -= 9000 * sim.wx * waterFrac;
  torque.z -= 16000 * sim.wz * waterFrac;

  // Acceleration
  const addedMass = waterFrac * sim.mass * 0.7;
  const effM = sim.mass + addedMass;
  const prevX = sim.x, prevZ = sim.z;
  sim.vx += force.x / effM * dt;
  sim.vy += force.y / effM * dt;
  sim.vz += force.z / effM * dt;
  sim.x += sim.vx * dt;
  sim.y += sim.vy * dt;
  sim.z += sim.vz * dt;

  // Angular acceleration (world inertia approximation)
  invI.makeRotationFromQuaternion(q);
  const diag = new THREE.Matrix3().set(
    I_BODY.x, 0, 0, 0, I_BODY.y, 0, 0, 0, I_BODY.z
  );
  const r = new THREE.Matrix3().setFromMatrix4(invI);
  const rT = r.clone().transpose();
  const m3 = new THREE.Matrix3();
  // I_world^-1 = R * I_body^-1 * R^T
  m3.set(1 / I_BODY.x, 0, 0, 0, 1 / I_BODY.y, 0, 0, 0, 1 / I_BODY.z);
  const iwInv = r.clone().multiply(m3).multiply(rT);
  const alpha = torque.clone().applyMatrix3(iwInv);
  sim.wx += alpha.x * dt;
  sim.wy += alpha.y * dt;
  sim.wz += alpha.z * dt;
  e.set(sim.roll, sim.heading, sim.pitch, 'YZX');
  q.setFromEuler(e);
  // update Euler from world angular velocity
  const dq = new THREE.Quaternion().setFromAxisAngle(
    new THREE.Vector3(sim.wx, sim.wy, sim.wz).normalize(),
    Math.hypot(sim.wx, sim.wy, sim.wz) * dt
  );
  q.premultiply(dq).normalize();
  e.setFromQuaternion(q, 'YZX');
  sim.roll = e.x; sim.heading = e.y; sim.pitch = e.z;

  const dTravel = Math.hypot(sim.x - prevX, sim.z - prevZ);
  sim.wheelAngle += (fwdSpeed >= 0 ? 1 : -1) * dTravel / WHEEL_R;
  sim.afloat = groundContact === 0 && subVol > sim.mass / WATER_DENSITY * 0.5;
  sim.wetness = Math.max(0, Math.min(1,
    sim.wetness + (sim.afloat ? 0.35 : -0.012) * dt));
  void qInv; void diag;
  syncVehicle();
}

function step(dt: number): void {
  const d = Math.max(0, Math.min(60, dt));
  sim.accum += d;
  while (sim.accum >= FIXED_DT - 1e-9) {
    integrate(FIXED_DT);
    sim.accum -= FIXED_DT;
  }
  syncVehicle();
}

// ---------- Input ----------
const keys = new Set<string>();
window.addEventListener('keydown', (ev) => {
  keys.add(ev.key.toLowerCase());
  if (ev.key.toLowerCase() === 'r') restart();
});
window.addEventListener('keyup', (ev) => keys.delete(ev.key.toLowerCase()));
function restart(): void { reset(); }

// ---------- UI ----------
const hud = document.createElement('div');
hud.style.cssText = 'position:fixed;top:12px;left:12px;color:#fff;font:14px monospace;background:rgba(0,0,0,.45);padding:6px 10px;border-radius:4px;pointer-events:none';
document.body.appendChild(hud);

// ---------- Loop ----------
let last = performance.now();
function animate(now: number): void {
  const delta = Math.min(0.05, (now - last) / 1000);
  last = now;
  if (!(window as any).__paused) {
    const kT = (keys.has('w') ? 1 : 0) - (keys.has('s') ? 1 : 0);
    const kS = (keys.has('d') ? 1 : 0) - (keys.has('a') ? 1 : 0);
    if (kT !== 0 || kS !== 0) { sim.autopilot = false; sim.throttle = kT; sim.steer = kS; }
    step(delta);
    if (sim.autopilot && sim.restTimer > 5) restart();
    // animate water
    const pos = waterGeo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) {
      pos.setY(i, sim.waves ? waveHeight(pos.getX(i), pos.getZ(i), sim.t) : 0);
    }
    pos.needsUpdate = true;
    waterGeo.computeVertexNormals();
    rippleTex.offset.set(sim.t * 0.018, sim.t * 0.012);
    shoreFoamTex.offset.x = sim.t * 0.006;
  }
  // Chase camera from side and slightly above
  const heading = sim.heading;
  const rightX = Math.sin(heading), rightZ = Math.cos(heading);
  const camX = sim.x - Math.cos(heading) * 3 + rightX * 11.5;
  const camZ = sim.z + Math.sin(heading) * 3 + rightZ * 11.5;
  const minY = Math.max(groundHeight(camX, camZ), 0) + 2.2;
  camera.position.set(camX, Math.max(sim.y + 5.2, minY), camZ);
  camera.lookAt(sim.x, Math.max(sim.y + 0.9, 0.4), sim.z);
  const speedKmh = Math.hypot(sim.vx, sim.vz) * 3.6;
  hud.textContent = `${speedKmh.toFixed(1)} km/h  draught ${Math.max(0, sim.submergedVolume / (L * HULL_W)).toFixed(2)} m  ${sim.afloat ? 'afloat' : 'on tracks'}`;
  renderer.render(scene, camera);
  if (!(window as any).__ready) (window as any).__ready = true;
}

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__paused = false;
(window as any).__game = {
  get paused() { return (window as any).__paused as boolean; },
  set paused(v: boolean) { (window as any).__paused = v; },
  vehicle,
  reset,
  control(c: { throttle?: number; steer?: number }) {
    if (c.throttle !== undefined) sim.throttle = Math.max(-1, Math.min(1, c.throttle));
    if (c.steer !== undefined) sim.steer = Math.max(-1, Math.min(1, c.steer));
  },
  step,
  state,
  groundHeight,
};

reset();
renderer.setAnimationLoop(animate);

```