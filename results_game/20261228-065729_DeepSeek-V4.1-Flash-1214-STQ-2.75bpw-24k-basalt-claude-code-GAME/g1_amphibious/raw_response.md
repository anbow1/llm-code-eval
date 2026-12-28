```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const WATER_Y = 0;
const RHO = 1000;
const G = 9.81;
const H_STEP = 1 / 120;
const DEG = Math.PI / 180;

// ---------- World shape ----------
function clamp(v: number, a: number, b: number): number {
  return v < a ? a : v > b ? b : v;
}

function groundHeight(x: number, z: number): number {
  const ax = Math.abs(x);
  if (ax <= 12) return -4;
  // bank rises from -4 at |x| = 12 to 2 at |x| ~ 34.4 (about 15 degrees), flat after
  if (ax < 45) {
    const rise = (ax - 12) * Math.tan(15 * DEG);
    return Math.min(2, -4 + rise);
  }
  // flat far ground with very small bumps only beyond |x| = 60
  let bump = 0;
  if (ax >= 60) {
    bump = 0.018 * Math.sin(x * 0.19 + z * 0.11) * Math.cos(z * 0.27)
         + 0.011 * Math.sin(x * 0.53 - z * 0.17 + 1.3);
    bump = clamp(bump, -0.03, 0.03);
  }
  return 2 + bump;
}

function waveHeight(x: number, z: number, t: number, on: boolean): number {
  if (!on) return 0;
  return 0.022 * Math.sin(0.22 * x + 0.07 * z + 1.15 * t)
       + 0.012 * Math.sin(-0.16 * x + 0.31 * z + 1.7 * t + 0.7)
       + 0.006 * Math.sin(0.55 * x + 0.43 * z + 2.6 * t + 2.1);
}

// ---------- Renderer / scene ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.78;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const FOG_COLOR = new THREE.Color(0xc3d0d8);
scene.fog = new THREE.FogExp2(FOG_COLOR, 0.0038);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 2500);

// sky and environment
const sky = new Sky();
sky.scale.setScalar(2000);
const skyU = sky.material.uniforms;
skyU['turbidity'].value = 4.5;
skyU['rayleigh'].value = 1.4;
skyU['mieCoefficient'].value = 0.006;
skyU['mieDirectionalG'].value = 0.82;
const sunDir = new THREE.Vector3(0.55, 0.62, 0.56).normalize();
skyU['sunPosition'].value.copy(sunDir);
scene.add(sky);

const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTex;
scene.environmentIntensity = 0.42;

const sun = new THREE.DirectionalLight(0xfff0d8, 2.6);
sun.position.copy(sunDir).multiplyScalar(80);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 160;
sun.shadow.camera.left = -22;
sun.shadow.camera.right = 22;
sun.shadow.camera.top = 22;
sun.shadow.camera.bottom = -22;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
scene.add(sun);
scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0xcfe4ff, 0x4b5138, 0.65);
scene.add(hemi);

// ---------- Ground and water ----------
function makeCanvasTex(size: number, draw: (ctx: CanvasRenderingContext2D, s: number) => void): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const ctx = c.getContext('2d')!;
  draw(ctx, size);
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const groundTex = makeCanvasTex(256, (ctx, s) => {
  const r = makeRng(7331);
  ctx.fillStyle = '#e6e4d8';
  ctx.fillRect(0, 0, s, s);
  for (let i = 0; i < 900; i++) {
    const x = r() * s, y = r() * s, rad = 2 + r() * 14;
    const g = 190 + Math.floor(r() * 65);
    const a = 0.08 + r() * 0.16;
    const col = r() < 0.4 ? `rgba(${g},${g - 12},${g - 40},${a})` : `rgba(${g - 35},${g},${g - 45},${a})`;
    ctx.fillStyle = col;
    ctx.beginPath();
    ctx.ellipse(x, y, rad, rad * (0.4 + r() * 0.8), r() * 3.14, 0, 6.3);
    ctx.fill();
  }
  for (let i = 0; i < 2600; i++) {
    const g = 120 + Math.floor(r() * 135);
    ctx.fillStyle = `rgba(${g},${g},${g - 15},0.35)`;
    ctx.fillRect(r() * s, r() * s, 1 + r() * 1.5, 1 + r() * 2.5);
  }
});
groundTex.repeat.set(70, 70);

const groundGeo = new THREE.PlaneGeometry(620, 760, 190, 210);
groundGeo.rotateX(-Math.PI / 2);
{
  const pos = groundGeo.attributes.position as THREE.BufferAttribute;
  const cols = new Float32Array(pos.count * 3);
  const cA = new THREE.Color(), cB = new THREE.Color(), cOut = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    const y = groundHeight(x, z);
    pos.setY(i, y);
    const n = 0.5 * Math.sin(x * 0.31 + z * 0.17) + 0.3 * Math.sin(x * 0.11 - z * 0.43 + 1.1)
            + 0.2 * Math.sin(x * 0.73 + z * 0.61 + 2.3);
    if (y <= -0.15) {
      cOut.setHex(0x3d4632);
    } else if (y < 0.35) {
      cA.setHex(0x4a4233); cB.setHex(0x7b6a4a);
      cOut.copy(cA).lerp(cB, (y + 0.15) / 0.5);
    } else if (y < 1.35) {
      cA.setHex(0x7b6a4a); cB.setHex(0x536b32);
      cOut.copy(cA).lerp(cB, (y - 0.35) / 1.0);
    } else {
      cA.setHex(0x48622c); cB.setHex(0x7b8648);
      cOut.copy(cA).lerp(cB, clamp(0.5 + 0.5 * n, 0, 1));
      if (y < 2.1) { cA.setHex(0x7f7a4a); cOut.lerp(cA, 0.25 * (1 - (y - 1.35) / 0.75)); }
    }
    cOut.multiplyScalar(0.9 + 0.1 * n);
    cols[i * 3] = cOut.r; cols[i * 3 + 1] = cOut.g; cols[i * 3 + 2] = cOut.b;
  }
  groundGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  groundGeo.computeVertexNormals();
}
const groundMat = new THREE.MeshStandardMaterial({
  map: groundTex, vertexColors: true, roughness: 0.96, metalness: 0, envMapIntensity: 0.35
});
const ground = new THREE.Mesh(groundGeo, groundMat);
ground.name = 'ground';
ground.receiveShadow = true;
scene.add(ground);

// Outer flat water reaching the horizon, then a detailed wave mesh over the crossing area.
const waterFarGeo = new THREE.PlaneGeometry(2400, 2400, 1, 1);
waterFarGeo.rotateX(-Math.PI / 2);
const waterFarMat = new THREE.MeshStandardMaterial({ color: 0x1b4049, roughness: 0.28, metalness: 0.05 });
const waterFar = new THREE.Mesh(waterFarGeo, waterFarMat);
waterFar.name = 'water_far';
waterFar.position.y = WATER_Y - 0.08;
scene.add(waterFar);

const waterGeo = new THREE.PlaneGeometry(210, 190, 132, 118);
waterGeo.rotateX(-Math.PI / 2);
{
  const pos = waterGeo.attributes.position as THREE.BufferAttribute;
  const cols = new Float32Array(pos.count * 3);
  const deep = new THREE.Color(0x16414c), shallow = new THREE.Color(0x386157), foam = new THREE.Color(0xbccbc5);
  const cOut = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const depth = -groundHeight(pos.getX(i), pos.getZ(i));
    if (depth <= 0.0) cOut.copy(foam);
    else if (depth < 0.25) cOut.copy(foam).lerp(shallow, depth / 0.25);
    else cOut.copy(shallow).lerp(deep, clamp((depth - 0.25) / 1.6, 0, 1));
    cols[i * 3] = cOut.r; cols[i * 3 + 1] = cOut.g; cols[i * 3 + 2] = cOut.b;
  }
  waterGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  waterGeo.computeVertexNormals();
}
const waterMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, vertexColors: true, roughness: 0.09, metalness: 0.05,
  transparent: true, opacity: 0.86, envMapIntensity: 1.1
});
const water = new THREE.Mesh(waterGeo, waterMat);
water.name = 'water';
water.position.y = WATER_Y;
water.renderOrder = 1;
scene.add(water);

function updateWaterMesh(): void {
  const pos = waterGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    pos.setY(i, waveHeight(pos.getX(i), pos.getZ(i), sim.t, sim.waves));
  }
  pos.needsUpdate = true;
  waterGeo.computeVertexNormals();
}

// ---------- Vehicle (BMP-1 / BWP-1) ----------
const vehicle = new THREE.Group();
vehicle.name = 'vehicle';
scene.add(vehicle);

function makeRng(seed: number): () => number {
  let s = seed >>> 0;
  return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
}

function makePaintTextures(): { map: THREE.CanvasTexture; rough: THREE.CanvasTexture } {
  const S = 256;
  const rng = makeRng(4711);
  const grid = (n: number) => { const g = new Float32Array(n * n); for (let i = 0; i < g.length; i++) g[i] = rng(); return g; };
  const g1 = grid(13), g2 = grid(29), g3 = grid(7);
  const sample = (g: Float32Array, n: number, u: number, v: number): number => {
    const x = u * (n - 1), y = v * (n - 1);
    const x0 = Math.floor(x), y0 = Math.floor(y);
    const fx = x - x0, fy = y - y0;
    const x1 = Math.min(n - 1, x0 + 1), y1 = Math.min(n - 1, y0 + 1);
    const a = g[y0 * n + x0], b = g[y0 * n + x1], c = g[y1 * n + x0], d = g[y1 * n + x1];
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy;
  };
  const cc = document.createElement('canvas'), cr = document.createElement('canvas');
  cc.width = cc.height = cr.width = cr.height = S;
  const xc = cc.getContext('2d')!, xr = cr.getContext('2d')!;
  const ic = xc.createImageData(S, S), ir = xr.createImageData(S, S);
  for (let py = 0; py < S; py++) {
    for (let px = 0; px < S; px++) {
      const u = px / S, v = py / S;
      const n = sample(g1, 13, u, v) * 0.5 + sample(g2, 29, u, v) * 0.3 + sample(g3, 7, u, v) * 0.2;
      const dirt = clamp((sample(g3, 7, u * 0.7 + 0.13, v * 0.7 + 0.31) - 0.56) * 4.5, 0, 1);
      let r = 86 + (n - 0.5) * 38, g = 98 + (n - 0.5) * 38, b = 56 + (n - 0.5) * 26;
      r = r * (1 - dirt * 0.42) + 112 * dirt * 0.42;
      g = g * (1 - dirt * 0.42) + 96 * dirt * 0.42;
      b = b * (1 - dirt * 0.42) + 68 * dirt * 0.42;
      const i = (py * S + px) * 4;
      ic.data[i] = clamp(r, 0, 255); ic.data[i + 1] = clamp(g, 0, 255); ic.data[i + 2] = clamp(b, 0, 255); ic.data[i + 3] = 255;
      const rv = clamp(185 + (n - 0.5) * 95 - dirt * 40, 60, 255);
      ir.data[i] = ir.data[i + 1] = ir.data[i + 2] = rv; ir.data[i + 3] = 255;
    }
  }
  xc.putImageData(ic, 0, 0); xr.putImageData(ir, 0, 0);
  for (let k = 0; k < 34; k++) {
    const ax = rng() * S, ay = rng() * S, bx = ax + (rng() - 0.5) * 46, by = ay + (rng() - 0.5) * 46;
    xc.strokeStyle = 'rgba(180,185,165,0.20)'; xc.lineWidth = 0.8;
    xc.beginPath(); xc.moveTo(ax, ay); xc.lineTo(bx, by); xc.stroke();
    xr.strokeStyle = 'rgba(245,245,245,0.45)'; xr.lineWidth = 1.2;
    xr.beginPath(); xr.moveTo(ax, ay); xr.lineTo(bx, by); xr.stroke();
  }
  const map = new THREE.CanvasTexture(cc); map.colorSpace = THREE.SRGBColorSpace;
  const rough = new THREE.CanvasTexture(cr);
  for (const t of [map, rough]) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  }
  return { map, rough };
}

const paintTex = makePaintTextures();
const hullPaintMat = new THREE.MeshStandardMaterial({
  map: paintTex.map, roughnessMap: paintTex.rough, roughness: 0.98, metalness: 0.2, envMapIntensity: 0.75
});
const skirtMat = new THREE.MeshStandardMaterial({
  map: paintTex.map, roughnessMap: paintTex.rough, roughness: 1.0, metalness: 0.14, envMapIntensity: 0.6
});
skirtMat.color.setRGB(0.84, 0.79, 0.69);
const trackMat = new THREE.MeshStandardMaterial({ color: 0x35332c, roughness: 0.84, metalness: 0.55 });
const rubberMat = new THREE.MeshStandardMaterial({ color: 0x20211e, roughness: 0.9, metalness: 0.05 });
const hubMat = new THREE.MeshStandardMaterial({ color: 0x535846, roughness: 0.58, metalness: 0.65 });
const darkMat = new THREE.MeshStandardMaterial({ color: 0x23261f, roughness: 0.85, metalness: 0.3 });
const mudMat = new THREE.MeshStandardMaterial({ color: 0x5c4e3a, roughness: 0.97, metalness: 0.03 });
const gunMat = new THREE.MeshStandardMaterial({ color: 0x3f4439, roughness: 0.52, metalness: 0.6 });
const lensMat = new THREE.MeshStandardMaterial({ color: 0xbab088, roughness: 0.22, metalness: 0.35 });

type HullStation = { x: number; yb: number; yt: number; ws: number; wt: number; wb: number };
function loftHull(stations: HullStation[]): THREE.BufferGeometry {
  const pos: number[] = [], uvs: number[] = [];
  type V3 = [number, number, number];
  const ringOf = (s: HullStation): [number, number][] => {
    const c = Math.min(0.2, (s.yt - s.yb) * 0.28);
    return [[s.wb, s.yb], [s.ws, s.yb + c], [s.ws, s.yt - c], [s.wt, s.yt],
            [-s.wt, s.yt], [-s.ws, s.yt - c], [-s.ws, s.yb + c], [-s.wb, s.yb]];
  };
  const push = (p: V3) => {
    pos.push(p[0], p[1], p[2]);
    uvs.push((p[0] + 3.37) / 6.74 * 2.4, (p[1] - 0.37) / 1.4 + p[2] * 0.12);
  };
  const tri = (a: V3, b: V3, c: V3, inside: V3) => {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const cx = (a[0] + b[0] + c[0]) / 3 - inside[0];
    const cy = (a[1] + b[1] + c[1]) / 3 - inside[1];
    const cz = (a[2] + b[2] + c[2]) / 3 - inside[2];
    if (nx * cx + ny * cy + nz * cz < 0) { const t = b; b = c; c = t; }
    push(a); push(b); push(c);
  };
  for (let i = 0; i < stations.length - 1; i++) {
    const sA = stations[i], sB = stations[i + 1];
    const rA = ringOf(sA), rB = ringOf(sB);
    const inside: V3 = [(sA.x + sB.x) / 2, (sA.yb + sA.yt) / 2, 0];
    for (let k = 0; k < 8; k++) {
      const k2 = (k + 1) % 8;
      const a: V3 = [sA.x, rA[k][1], rA[k][0]], b: V3 = [sB.x, rB[k][1], rB[k][0]];
      const c: V3 = [sB.x, rB[k2][1], rB[k2][0]], d: V3 = [sA.x, rA[k2][1], rA[k2][0]];
      tri(a, b, c, inside); tri(a, c, d, inside);
    }
  }
  const rear = stations[0], front = stations[stations.length - 1];
  const rRear = ringOf(rear), rFront = ringOf(front);
  const cRear: V3 = [rear.x - 1, (rear.yb + rear.yt) / 2, 0];
  const cFront: V3 = [front.x + 1, (front.yb + front.yt) / 2, 0];
  for (let k = 1; k < 7; k++) {
    tri([rear.x, rRear[0][1], rRear[0][0]], [rear.x, rRear[k + 1][1], rRear[k + 1][0]], [rear.x, rRear[k][1], rRear[k][0]], cRear);
    tri([front.x, rFront[0][1], rFront[0][0]], [front.x, rFront[k][1], rFront[k][0]], [front.x, rFront[k + 1][1], rFront[k + 1][0]], cFront);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.computeVertexNormals();
  return geo;
}

const hull = new THREE.Mesh(loftHull([
  { x: -3.37, yb: 0.42, yt: 1.62, ws: 0.86, wt: 0.70, wb: 0.68 },
  { x: -2.90, yb: 0.37, yt: 1.72, ws: 0.95, wt: 0.80, wb: 0.78 },
  { x: -1.20, yb: 0.37, yt: 1.77564, ws: 0.95, wt: 0.84, wb: 0.82 },
  { x: 0.80, yb: 0.37, yt: 1.77564, ws: 0.95, wt: 0.84, wb: 0.82 },
  { x: 1.95, yb: 0.37, yt: 1.70, ws: 0.95, wt: 0.82, wb: 0.80 },
  { x: 2.55, yb: 0.42, yt: 1.42, ws: 0.93, wt: 0.78, wb: 0.76 },
  { x: 3.05, yb: 0.58, yt: 1.18, ws: 0.88, wt: 0.68, wb: 0.68 },
  { x: 3.37, yb: 0.80, yt: 1.04, ws: 0.64, wt: 0.50, wb: 0.50 }
]), hullPaintMat);
hull.name = 'hull';
hull.castShadow = true;
hull.receiveShadow = true;
vehicle.add(hull);

const addBox = (name: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, mat: THREE.Material): THREE.Mesh => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat);
  m.name = name; m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; vehicle.add(m); return m;
};

// glacis angle and ribs on the long front plate
const GLACIS_ANGLE = Math.atan2(1.04 - 1.70, 3.37 - 1.95);
const GLACIS_SLOPE = (1.04 - 1.70) / (3.37 - 1.95);
const glacisY = (x: number): number => 1.70 + GLACIS_SLOPE * (x - 1.95);
for (let i = 0; i < 5; i++) {
  const gx = 2.14 + i * 0.23;
  const rib = addBox('glacis_rib', 0.062, 0.026, 1.36 - i * 0.12, gx + 0.012, glacisY(gx) + 0.017, 0, hubMat);
  rib.rotation.z = GLACIS_ANGLE;
}

// side skirts, fenders and rear doors
for (const side of [-1, 1] as const) {
  const z = side * 1.45;
  for (let i = 0; i < 3; i++) {
    const p = addBox('side_skirt', 1.52, 0.50, 0.04, -2.30 + i * 1.56, 0.70, z, skirtMat);
    p.castShadow = true;
  }
  addBox('skirt_mud', 4.75, 0.085, 0.038, -0.74, 0.475, side * 1.451, mudMat);
  addBox('fender', 6.30, 0.035, 0.42, -0.05, 0.965, side * 1.22, skirtMat);
}
for (const dz of [-0.30, 0.30]) {
  addBox('rear_door', 0.016, 0.80, 0.50, -3.362, 1.00, dz, darkMat);
  addBox('door_handle', 0.03, 0.06, 0.10, -3.354, 1.05, dz + 0.17, hubMat);
}
// roof hatches and engine grille
for (const [hx, hz, hr] of [[-1.15, -0.33, 0.26], [-1.15, 0.33, 0.26], [1.25, 0.0, 0.24]] as const) {
  const hatch = new THREE.Mesh(new THREE.CylinderGeometry(hr, hr, 0.038, 22), hullPaintMat);
  hatch.name = 'hatch'; hatch.position.set(hx, 1.792, hz); hatch.castShadow = true; vehicle.add(hatch);
}
for (let i = 0; i < 6; i++) addBox('grille', 0.94, 0.018, 0.055, -2.12, 1.785, -0.33 + i * 0.132, darkMat);
// headlights and exhaust
for (const side of [-1, 1] as const) {
  const ex = addBox('exhaust', 0.72, 0.10, 0.10, -1.75, 1.58, side * 1.0, darkMat);
  ex.rotation.x = side * 0.12;
  const lampGeo = new THREE.CylinderGeometry(0.072, 0.072, 0.07, 14); lampGeo.rotateZ(Math.PI / 2);
  const lamp = new THREE.Mesh(lampGeo, lensMat); lamp.name = 'headlight'; lamp.position.set(2.03, 1.66, side * 0.52); vehicle.add(lamp);
}

// trim vane, folded on the glacis until the vehicle swims
const trimVane = new THREE.Group();
trimVane.name = 'trim_vane';
trimVane.position.set(2.50, glacisY(2.50) + 0.025, 0);
const vanePlate = new THREE.Mesh(new THREE.BoxGeometry(0.84, 0.026, 1.12), skirtMat);
vanePlate.position.x = 0.42; vanePlate.castShadow = true; trimVane.add(vanePlate);
trimVane.rotation.z = GLACIS_ANGLE;
vehicle.add(trimVane);

// turret, hatches and gun
const turret = new THREE.Group();
turret.name = 'turret';
turret.position.set(0.25, 0, 0);
vehicle.add(turret);
const turretBase = new THREE.Mesh(new THREE.CylinderGeometry(0.74, 0.76, 0.075, 28), hullPaintMat);
turretBase.position.y = 1.775 + 0.0375; turretBase.castShadow = true; turret.add(turretBase);
const turretCone = new THREE.Mesh(new THREE.CylinderGeometry(0.40, 0.70, 0.30, 28, 1), hullPaintMat);
turretCone.position.y = 1.85 + 0.15; turretCone.castShadow = true; turret.add(turretCone);
const tHatch1 = new THREE.Mesh(new THREE.CylinderGeometry(0.215, 0.225, 0.045, 20), hullPaintMat);
tHatch1.position.set(-0.14, 2.172, 0.10); tHatch1.castShadow = true; turret.add(tHatch1);
const tHatch2 = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.16, 0.04, 18), hullPaintMat);
tHatch2.position.set(0.10, 2.165, -0.16); tHatch2.castShadow = true; turret.add(tHatch2);
for (let i = 0; i < 5; i++) {
  const a = -0.9 + i * 0.45;
  const vg = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.05, 0.11), darkMat);
  vg.position.set(0.25 + Math.cos(a) * 0.43, 2.035, -Math.sin(a) * 0.43); vg.rotation.y = a; turret.add(vg);
}
const gunBarrel = new THREE.Group();
gunBarrel.name = 'gun_barrel';
vehicle.add(gunBarrel);
const mantletGeo = new THREE.CylinderGeometry(0.115, 0.13, 0.22, 16); mantletGeo.rotateZ(Math.PI / 2);
const mantlet = new THREE.Mesh(mantletGeo, gunMat); mantlet.position.set(0.86, 2.0, 0); mantlet.castShadow = true; gunBarrel.add(mantlet);
const barrelGeo = new THREE.CylinderGeometry(0.038, 0.046, 1.92, 14); barrelGeo.rotateZ(Math.PI / 2);
const barrel = new THREE.Mesh(barrelGeo, gunMat); barrel.position.set(1.86, 2.0, 0); barrel.castShadow = true; gunBarrel.add(barrel);
const muzzleGeo = new THREE.CylinderGeometry(0.062, 0.062, 0.17, 14); muzzleGeo.rotateZ(Math.PI / 2);
const muzzle = new THREE.Mesh(muzzleGeo, gunMat); muzzle.position.set(2.83, 2.0, 0); gunBarrel.add(muzzle);

const antennaGeo = new THREE.CylinderGeometry(0.008, 0.015, 1.45, 6);
const antenna = new THREE.Mesh(antennaGeo, darkMat);
antenna.name = 'antenna';
antenna.position.set(-0.26, 2.15 + 0.725, -0.22);
antenna.rotation.z = 0.06;
vehicle.add(antenna);

// running gear: road wheels, sprockets, idlers, support rollers
const wheelGeoCache = new Map<string, THREE.CylinderGeometry>();
const cylZ = (rTop: number, rBot: number, len: number, seg: number): THREE.CylinderGeometry => {
  const key = `${rTop},${rBot},${len},${seg}`;
  let g = wheelGeoCache.get(key);
  if (!g) { g = new THREE.CylinderGeometry(rTop, rBot, len, seg); g.rotateX(Math.PI / 2); wheelGeoCache.set(key, g); }
  return g;
};
const roadWheels: THREE.Group[] = [];
const spinners: { obj: THREE.Object3D; ratio: number }[] = [];
function makeWheel(name: string, x: number, y: number, z: number, r: number, w: number, detailed: boolean): THREE.Group {
  const g = new THREE.Group(); g.name = name; g.position.set(x, y, z);
  const tire = new THREE.Mesh(cylZ(r, r, w, 26), rubberMat); tire.castShadow = true; g.add(tire);
  const hub = new THREE.Mesh(cylZ(r * 0.55, r * 0.55, w + 0.025, 18), hubMat); hub.castShadow = true; g.add(hub);
  if (detailed) {
    const cap = new THREE.Mesh(cylZ(r * 0.24, r * 0.24, w + 0.055, 12), darkMat); g.add(cap);
    for (let k = 0; k < 5; k++) {
      const a = k * Math.PI * 2 / 5;
      const b = new THREE.Mesh(cylZ(0.026, 0.026, w + 0.032, 8), darkMat);
      b.position.set(Math.cos(a) * r * 0.38, Math.sin(a) * r * 0.38, 0); g.add(b);
    }
  }
  vehicle.add(g); return g;
}
const wheelX = [-2.05, -1.25, -0.45, 0.35, 1.15, 1.95];
for (const side of [-1, 1] as const) {
  const label = side < 0 ? 'L' : 'R';
  for (let i = 0; i < 6; i++) {
    const w = makeWheel('wheel_' + label + (i + 1), wheelX[i], 0.30, side * 1.27, 0.30, 0.26, true);
    roadWheels.push(w);
  }
  const sprocket = makeWheel('drive_sprocket_' + label, 2.86, 0.55, side * 1.29, 0.25, 0.22, false);
  spinners.push({ obj: sprocket, ratio: 0.30 / 0.25 });
  for (let k = 0; k < 10; k++) {
    const a = k * Math.PI * 2 / 10;
    const tooth = new THREE.Mesh(new THREE.BoxGeometry(0.055, 0.045, 0.20), trackMat);
    tooth.position.set(Math.cos(a) * 0.265, Math.sin(a) * 0.265, 0); tooth.rotation.z = a; sprocket.add(tooth);
  }
  const idler = makeWheel('rear_idler_' + label, -2.96, 0.42, side * 1.27, 0.21, 0.24, false);
  spinners.push({ obj: idler, ratio: 0.30 / 0.21 });
  for (let i = 0; i < 3; i++) {
    const roller = makeWheel('support_roller_' + label + (i + 1), -1.05 + i * 1.05, 0.735, side * 1.29, 0.085, 0.25, false);
    spinners.push({ obj: roller, ratio: 0.30 / 0.085 });
  }
}

// tracks: instanced links along a closed belt path
const TRACK_PTS: [number, number][] = [
  [-2.70, 0.022], [-1.45, 0.022], [-0.20, 0.022], [1.05, 0.022], [2.10, 0.030],
  [2.55, 0.130], [2.89, 0.300], [3.13, 0.500], [3.14, 0.680], [2.90, 0.820],
  [2.35, 0.842], [1.10, 0.842], [-0.40, 0.842], [-1.80, 0.842], [-2.60, 0.830],
  [-3.05, 0.740], [-3.22, 0.560], [-3.20, 0.340], [-2.98, 0.130]
];
const linkGeo = new THREE.BoxGeometry(0.145, 0.038, 0.34);
const dummy = new THREE.Object3D();
for (const side of [-1, 1] as const) {
  const label = side < 0 ? 'L' : 'R';
  const curve = new THREE.CatmullRomCurve3(TRACK_PTS.map(p => new THREE.Vector3(p[0], p[1], 0)), true, 'catmullrom', 0.5);
  const COUNT = 88;
  const track = new THREE.InstancedMesh(linkGeo, trackMat, COUNT);
  track.name = 'track_' + label;
  for (let i = 0; i < COUNT; i++) {
    const u = i / COUNT;
    const p = curve.getPointAt(u), tan = curve.getTangentAt(u);
    dummy.position.set(clamp(p.x, -3.33, 3.30), Math.max(p.y, 0.0205), side * 1.295);
    dummy.rotation.set(0, 0, Math.atan2(tan.y, tan.x));
    dummy.updateMatrix();
    track.setMatrixAt(i, dummy.matrix);
  }
  track.instanceMatrix.needsUpdate = true;
  track.castShadow = true; track.receiveShadow = true;
  track.computeBoundingBox();
  track.computeBoundingSphere();
  vehicle.add(track);
}

// Wake: foam trail, bow foam strips and spray points, all attached to the vehicle frame.
const wake = new THREE.Group();
wake.name = 'wake';
wake.visible = false;
scene.add(wake);

const trailTex = makeCanvasTex(256, (ctx, s) => {
  const r = makeRng(4242);
  ctx.clearRect(0, 0, s, s);
  for (let i = 0; i < 900; i++) {
    const u = r();                       // 0 = far behind, 1 = at the stern
    const fade = 0.05 + 0.85 * u * u;
    const y = s * (0.5 + (r() - 0.5) * (0.25 + 0.55 * (1 - u)));
    const rad = (4 + r() * 13) * (0.5 + 0.7 * u);
    ctx.fillStyle = `rgba(226,236,234,${(0.05 + r() * 0.15) * fade})`;
    ctx.beginPath();
    ctx.ellipse(u * s, y, rad * 1.9, rad, 0, 0, 6.3);
    ctx.fill();
  }
});
trailTex.wrapS = trailTex.wrapT = THREE.ClampToEdgeWrapping;
trailTex.colorSpace = THREE.SRGBColorSpace;

const foamTex = makeCanvasTex(128, (ctx, s) => {
  const r = makeRng(9898);
  ctx.clearRect(0, 0, s, s);
  for (let i = 0; i < 260; i++) {
    const x = r() * s, y = r() * s, rad = 2 + r() * 8;
    ctx.fillStyle = `rgba(238,244,242,${0.12 + r() * 0.3})`;
    for (const ox of [-s, 0, s]) for (const oy of [-s, 0, s]) {
      ctx.beginPath(); ctx.ellipse(x + ox, y + oy, rad * 1.6, rad, 0, 0, 6.3); ctx.fill();
    }
  }
});
foamTex.repeat.set(2, 1);

function foamMaterial(map: THREE.Texture, opacity: number): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({
    map, color: 0xc2cfcc, roughness: 0.85, metalness: 0, transparent: true, opacity,
    depthWrite: false, envMapIntensity: 0.6
  });
}
const trailMat = foamMaterial(trailTex, 0.6);
const trailGeo = new THREE.PlaneGeometry(19, 5.4, 1, 1);
trailGeo.rotateX(-Math.PI / 2);
const trail = new THREE.Mesh(trailGeo, trailMat);
trail.position.set(-12.2, 0.045, 0);
trail.renderOrder = 3;
wake.add(trail);

const bowMat = foamMaterial(foamTex, 0.45);
const bowL = new THREE.Mesh(new THREE.PlaneGeometry(5.0, 0.8).rotateX(-Math.PI / 2), bowMat);
const bowR = new THREE.Mesh(new THREE.PlaneGeometry(5.0, 0.8).rotateX(-Math.PI / 2), bowMat);
bowL.position.set(1.3, 0.05, -1.2); bowL.rotation.y = -0.13;
bowR.position.set(1.3, 0.05, 1.2); bowR.rotation.y = 0.13;
bowL.renderOrder = 3; bowR.renderOrder = 3;
bowL.visible = false; bowR.visible = false;   // flat sheets read badly; the trail and spray carry the wake

// Spray: small white points thrown up at the bow while swimming.
const SPRAY_N = 56;
const spraySeeds: number[] = [];
{
  const r = makeRng(5151);
  for (let i = 0; i < SPRAY_N; i++) spraySeeds.push(r());
}
const sprayGeo = new THREE.BufferGeometry();
sprayGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SPRAY_N * 3), 3));
const sprayMat = new THREE.PointsMaterial({
  color: 0xe4ecea, size: 0.13, sizeAttenuation: true, transparent: true, opacity: 0.75, depthWrite: false
});
const spray = new THREE.Points(sprayGeo, sprayMat);
spray.frustumCulled = false;
spray.renderOrder = 4;
wake.add(spray);

// Visual-only wake animation (deterministic, driven by the physics clock).
function updateWakeFx(): void {
  const speed = Math.hypot(sim.vx, sim.vz);
  const k = clamp(speed / 1.9, 0, 1);
  trailMat.opacity = wake.visible ? (0.18 + 0.42 * k) * (0.9 + 0.1 * Math.sin(sim.t * 5.0)) : 0;
  bowMat.opacity = wake.visible ? 0.15 + 0.28 * k : 0;
  foamTex.offset.y = 0.35 * sim.t;
  trail.position.y = waveHeight(sim.x - 12.2, sim.z, sim.t, sim.waves) + 0.06;
  bowL.position.y = waveHeight(sim.x + 1.3, sim.z - 1.2, sim.t, sim.waves) + 0.06;
  bowR.position.y = waveHeight(sim.x + 1.3, sim.z + 1.2, sim.t, sim.waves) + 0.06;
  const sp = sprayGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < SPRAY_N; i++) {
    const s = spraySeeds[i];
    const age = (sim.t * 1.25 + s * 7.0) % 1;
    const side = i % 2 === 0 ? -1 : 1;
    const out = 0.9 + 1.4 * age * (0.6 + 0.4 * s);
    sp.setXYZ(i,
      2.4 - 1.1 * age + 0.5 * s,
      0.12 + 1.25 * age * (1 - age) * (0.7 + 0.6 * s),
      side * out);
  }
  sp.needsUpdate = true;
  sprayMat.opacity = wake.visible ? 0.35 + 0.4 * k : 0;
}

// ---------- Vegetation: trees on the flats, bushes and reeds along the banks ----------
{
  const dummy = new THREE.Object3D();
  const col = new THREE.Color();

  // Trees (trunk + two stacked cones). The lane z in (-8, 16) stays clear for the drive and camera.
  const treeData: { x: number; z: number; gy: number; h: number; w: number; tint: number }[] = [];
  const rTree = makeRng(1214);
  let guard = 0;
  while (treeData.length < 130 && guard++ < 4000) {
    const x = (rTree() < 0.5 ? -1 : 1) * (37 + rTree() * 108);
    const z = -92 + rTree() * 184;
    if (z > -8 && z < 16) continue;
    const gy = groundHeight(x, z);
    treeData.push({ x, z, gy, h: 5.5 + rTree() * 5.5, w: 1.7 + rTree() * 1.5, tint: rTree() });
  }
  const trunkGeo = new THREE.CylinderGeometry(0.12, 0.17, 1, 6);
  trunkGeo.translate(0, 0.5, 0);
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x4a3a2b, roughness: 0.95 });
  const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, treeData.length);
  const crownGeo = new THREE.ConeGeometry(1, 1, 7);
  crownGeo.translate(0, 0.5, 0);
  const crownMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.93, flatShading: true });
  const crowns = new THREE.InstancedMesh(crownGeo, crownMat, treeData.length * 2);
  for (let i = 0; i < treeData.length; i++) {
    const t = treeData[i];
    dummy.position.set(t.x, t.gy, t.z);
    dummy.rotation.set(0, t.tint * 6.28, 0);
    dummy.scale.set(1, t.h * 0.42, 1);
    dummy.updateMatrix();
    trunks.setMatrixAt(i, dummy.matrix);
    dummy.position.set(t.x, t.gy + t.h * 0.22, t.z);
    dummy.scale.set(t.w, t.h * 0.58, t.w);
    dummy.updateMatrix();
    crowns.setMatrixAt(i * 2, dummy.matrix);
    dummy.position.set(t.x, t.gy + t.h * 0.52, t.z);
    dummy.scale.set(t.w * 0.68, t.h * 0.5, t.w * 0.68);
    dummy.updateMatrix();
    crowns.setMatrixAt(i * 2 + 1, dummy.matrix);
    const pal = [0x2c4824, 0x38562a, 0x44602e, 0x506a34];
    const pi = Math.floor(t.tint * pal.length) % pal.length;
    col.setHex(pal[pi]);
    crowns.setColorAt(i * 2, col);
    col.setHex(pal[(pi + 1) % pal.length]);
    crowns.setColorAt(i * 2 + 1, col);
  }
  trunks.castShadow = true; trunks.receiveShadow = true;
  crowns.castShadow = true; crowns.receiveShadow = true;
  trunks.instanceMatrix.needsUpdate = true;
  crowns.instanceMatrix.needsUpdate = true;
  if (crowns.instanceColor) crowns.instanceColor.needsUpdate = true;
  scene.add(trunks, crowns);

  // Bushes on the upper bank.
  const bushGeo = new THREE.IcosahedronGeometry(1, 1);
  const bushMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.95, flatShading: true });
  const BUSH_N = 85;
  const bushes = new THREE.InstancedMesh(bushGeo, bushMat, BUSH_N);
  const rBush = makeRng(808);
  for (let i = 0; i < BUSH_N; i++) {
    const x = (rBush() < 0.5 ? -1 : 1) * (30 + rBush() * 42);
    let z = -85 + rBush() * 170;
    if (z > -9 && z < 17) z -= 30;
    const gy = groundHeight(x, z);
    const sw = 1.1 + rBush() * 1.3;
    dummy.position.set(x, gy + sw * 0.38, z);
    dummy.rotation.set(0, rBush() * 6.28, 0);
    dummy.scale.set(sw * 1.25, sw * 0.72, sw * 1.15);
    dummy.updateMatrix();
    bushes.setMatrixAt(i, dummy.matrix);
    const bpal = [0x33461f, 0x3f5126, 0x2a3c1b, 0x4a5a2c];
    col.setHex(bpal[Math.floor(rBush() * bpal.length) % bpal.length]);
    bushes.setColorAt(i, col);
  }
  bushes.castShadow = true; bushes.receiveShadow = true;
  bushes.instanceMatrix.needsUpdate = true;
  if (bushes.instanceColor) bushes.instanceColor.needsUpdate = true;
  scene.add(bushes);

  // Reeds standing at the waterline (shore is at |x| ~ 26.9), away from the crossing lane.
  const reedGeo = new THREE.ConeGeometry(0.045, 1, 4);
  reedGeo.translate(0, 0.5, 0);
  const reedMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, flatShading: true });
  const REED_N = 720;
  const reeds = new THREE.InstancedMesh(reedGeo, reedMat, REED_N);
  const rReed = makeRng(2718);
  for (let i = 0; i < REED_N; i++) {
    const side = rReed() < 0.5 ? -1 : 1;
    let x = side * (26.0 + rReed() * 2.8);
    let z = -95 + rReed() * 190;
    if (z > -16 && z < 16) z += z < 0 ? -35 : 35;
    let gy = groundHeight(x, z);
    // pull the reed toward the waterline if it landed too high or too deep
    if (gy > 0.5 || gy < -0.55) {
      const over = gy > 0.5 ? gy - 0.2 : gy + 0.25;
      x -= side * over / Math.tan(15 * DEG);
      gy = groundHeight(x, z);
    }
    const h = 1.0 + rReed() * 1.1;
    dummy.position.set(x, gy, z);
    dummy.rotation.set((rReed() - 0.5) * 0.25, rReed() * 6.28, (rReed() - 0.5) * 0.25);
    dummy.scale.set(1 + rReed() * 0.6, h, 1 + rReed() * 0.6);
    dummy.updateMatrix();
    reeds.setMatrixAt(i, dummy.matrix);
    const rpal = [0x7a7444, 0x6b6c38, 0x8a7d4c, 0x56612c];
    col.setHex(rpal[Math.floor(rReed() * rpal.length) % rpal.length]);
    reeds.setColorAt(i, col);
  }
  reeds.castShadow = false; reeds.receiveShadow = true;
  reeds.instanceMatrix.needsUpdate = true;
  if (reeds.instanceColor) reeds.instanceColor.needsUpdate = true;
  scene.add(reeds);
}

// ---------- Vehicle dimensions and physics constants ----------
const HULL_L = 6.74;
const HULL_W = 1.90;
const HULL_Y0 = 0.37;
const HULL_H = 18 / (HULL_L * HULL_W);
const HULL_Y1 = HULL_Y0 + HULL_H;
const COM_Y = 0.95;
const TRACK_Z = 1.30;
const WHEEL_R = 0.30;
const VMAX_LAND = 65 / 3.6;
const VMAX_REV = 3.0;
const ENGINE_FORCE = 80000;
const ENGINE_REV_FORCE = 45000;
const WATER_THRUST = 8000;
const WATER_SPEED = 7 / 3.6;
const C_WLIN = 1200;
const C_WQUAD = (WATER_THRUST - C_WLIN * WATER_SPEED) / (WATER_SPEED * WATER_SPEED);
const K_GROUND = 450000;
const C_GROUND = 45000;
const C_HEAVE = 28000;
const C_ROLL = 16500;
const C_PITCH = 113000;
const TURN_RATE = 0.6;
const CONTACT_X: number[] = [];
for (let i = 0; i < 7; i++) CONTACT_X.push(-3.05 + i * (6.1 / 6));

// Buoyancy cells spread over the watertight hull box (6.74 x 1.90 x HULL_H = 18 m3)
const NX = 12, NZ = 6, NY = 8;
const CELL_DX = HULL_L / NX, CELL_DZ = HULL_W / NZ, CELL_DY = HULL_H / NY;
const CELL_VOL = CELL_DX * CELL_DZ * CELL_DY;
const CELL_COUNT = NX * NZ * NY;
const cellX = new Float64Array(CELL_COUNT);
const cellY = new Float64Array(CELL_COUNT);
const cellZ = new Float64Array(CELL_COUNT);
{
  let n = 0;
  for (let ix = 0; ix < NX; ix++) {
    for (let iz = 0; iz < NZ; iz++) {
      for (let iy = 0; iy < NY; iy++) {
        cellX[n] = -HULL_L / 2 + (ix + 0.5) * CELL_DX;
        cellY[n] = HULL_Y0 + (iy + 0.5) * CELL_DY;
        cellZ[n] = -HULL_W / 2 + (iz + 0.5) * CELL_DZ;
        n++;
      }
    }
  }
}

const sim = {
  t: 0, x: -55, y: 2, z: 0, heading: 0, pitch: 0, roll: 0,
  vx: 0, vy: 0, vz: 0, pitchVel: 0, rollVel: 0, yawVel: 0,
  mass: 13200, waves: true, autopilot: true, throttle: 0, steer: 0,
  wheelAngle: 0, submergedVolume: 0, buoyancyForce: 0, contactCount: 0, afloat: false,
  wetness: 0
};

function updateWetLook(): void {
  const w = clamp(sim.wetness, 0, 1);
  hullPaintMat.roughness = 0.98 - 0.45 * w;
  hullPaintMat.color.setScalar(1 - 0.25 * w);
  skirtMat.roughness = 1.0 - 0.38 * w;
  skirtMat.color.setRGB(0.84, 0.79, 0.69).multiplyScalar(1 - 0.22 * w);
}

const mat4 = new THREE.Matrix4();
const quatNow = new THREE.Quaternion();
const AXIS_Y = new THREE.Vector3(0, 1, 0);
const AXIS_Z = new THREE.Vector3(0, 0, 1);
const AXIS_X = new THREE.Vector3(1, 0, 0);

function poseQuaternion(): THREE.Quaternion {
  const qH = new THREE.Quaternion().setFromAxisAngle(AXIS_Y, sim.heading);
  const qP = new THREE.Quaternion().setFromAxisAngle(AXIS_Z, sim.pitch);
  const qR = new THREE.Quaternion().setFromAxisAngle(AXIS_X, sim.roll);
  return qH.multiply(qP).multiply(qR);
}

function applyTransform(): void {
  vehicle.position.set(sim.x, sim.y, sim.z);
  vehicle.quaternion.copy(poseQuaternion());
  for (const w of roadWheels) w.rotation.z = -sim.wheelAngle;
  for (const s of spinners) s.obj.rotation.z = -sim.wheelAngle * s.ratio;
  const vaneLift = clamp((sim.submergedVolume - 2) / 8, 0, 1);
  trimVane.rotation.z = GLACIS_ANGLE + vaneLift * 1.05;
  wake.position.set(sim.x, 0, sim.z);
  wake.quaternion.setFromAxisAngle(AXIS_Y, sim.heading);
  const wakeSpeed = Math.hypot(sim.vx, sim.vz);
  wake.visible = sim.afloat && wakeSpeed > 0.08;
}

// Buoyancy force, torques about the centre of mass, and submerged volume.
function buoyancyForces(): { fy: number; tauRoll: number; tauPitch: number; vol: number } {
  mat4.makeRotationFromQuaternion(poseQuaternion());
  const e = mat4.elements;
  const m0 = e[0], m1 = e[1], m2 = e[2], m4 = e[4], m5 = e[5], m6 = e[6], m8 = e[8], m9 = e[9], m10 = e[10];
  const cx = sim.x + m4 * COM_Y;
  const cz = sim.z + m6 * COM_Y;
  let fy = 0, twx = 0, twz = 0, vol = 0;
  const halfDy = CELL_DY * 0.5;
  for (let i = 0; i < CELL_COUNT; i++) {
    const lx = cellX[i], ly = cellY[i], lz = cellZ[i];
    const wx = sim.x + m0 * lx + m4 * ly + m8 * lz;
    const wy = sim.y + m1 * lx + m5 * ly + m9 * lz;
    const wz = sim.z + m2 * lx + m6 * ly + m10 * lz;
    const surf = WATER_Y + waveHeight(wx, wz, sim.t, sim.waves);
    const f = clamp((surf - (wy - halfDy)) / CELL_DY, 0, 1);
    if (f <= 0) continue;
    vol += CELL_VOL * f;
    const F = RHO * G * CELL_VOL * f;
    fy += F;
    twx += -(wz - cz) * F;
    twz += (wx - cx) * F;
  }
  return {
    fy,
    tauRoll: twx * m0 + twz * m2,
    tauPitch: twx * m8 + twz * m10,
    vol
  };
}

function measureGround(): number {
  mat4.makeRotationFromQuaternion(poseQuaternion());
  const e = mat4.elements;
  let n = 0;
  for (const side of [-1, 1]) {
    for (const lx of CONTACT_X) {
      const lz = side * TRACK_Z;
      const wx = sim.x + e[0] * lx + e[8] * lz;
      const wy = sim.y + e[1] * lx + e[9] * lz;
      const wz = sim.z + e[2] * lx + e[10] * lz;
      if (groundHeight(wx, wz) - wy > 0.0005) n++;
    }
  }
  return n;
}

function refreshDiagnostics(): void {
  const b = buoyancyForces();
  sim.submergedVolume = b.vol;
  sim.buoyancyForce = b.fy;
  sim.contactCount = measureGround();
  sim.afloat = sim.contactCount === 0 && b.fy > 0.5 * sim.mass * G;
}

let paused = false;
let acc = 0;
let autopilotDone = false;

function wrapAngle(a: number): number {
  while (a > Math.PI) a -= 2 * Math.PI;
  while (a < -Math.PI) a += 2 * Math.PI;
  return a;
}

function reset(opts: {
  x?: number; y?: number; z?: number; heading?: number; pitch?: number; roll?: number;
  mass?: number; waves?: boolean; autopilot?: boolean;
} = {}): void {
  sim.t = 0; acc = 0; autopilotDone = false;
  sim.x = opts.x ?? -55; sim.z = opts.z ?? 0;
  sim.heading = opts.heading ?? 0; sim.pitch = opts.pitch ?? 0; sim.roll = opts.roll ?? 0;
  sim.mass = opts.mass ?? 13200;
  sim.waves = opts.waves ?? true;
  sim.autopilot = opts.autopilot ?? true;
  sim.vx = sim.vy = sim.vz = 0;
  sim.pitchVel = sim.rollVel = sim.yawVel = 0;
  sim.throttle = 0; sim.steer = 0; sim.wheelAngle = 0;
  if (opts.y !== undefined) sim.y = opts.y;
  else {
    const gy = groundHeight(sim.x, sim.z);
    const rest = -(HULL_Y0 + (sim.mass / RHO) / (HULL_L * HULL_W));
    const restClamped = Math.max(rest, -HULL_Y1);
    sim.y = gy < restClamped - 0.2 ? restClamped : gy;
  }
  refreshDiagnostics();
  sim.wetness = sim.submergedVolume > 0.2 ? 1 : 0;
  updateWetLook();
  applyTransform();
  updateCamera(0, true);
}

function control(c: { throttle?: number; steer?: number }): void {
  sim.throttle = clamp(c.throttle ?? 0, -1, 1);
  sim.steer = clamp(c.steer ?? 0, -1, 1);
}

function autopilotControls(): { throttle: number; steer: number } {
  const zTarget = 0;
  const desiredHeading = clamp(0.055 * (sim.z - zTarget), -0.3, 0.3);
  const steer = clamp(2.2 * wrapAngle(sim.heading - desiredHeading), -1, 1);
  const fwdX = Math.cos(sim.heading), fwdZ = -Math.sin(sim.heading);
  const vf = sim.vx * fwdX + sim.vz * fwdZ;
  const inWater = sim.afloat || (sim.submergedVolume > 3 && sim.contactCount === 0);
  let throttle = 0;
  if (inWater) {
    throttle = 1;
  } else if (sim.contactCount > 0) {
    const remain = 60 - sim.x;
    const desiredSpeed = clamp(remain * 0.55, 0, 6.0);
    const climbing = sim.pitch > 0.05 || (sim.x > 24 && sim.x < 37);
    if (remain <= 0.05 && Math.abs(vf) < 0.15) {
      throttle = 0;
    } else {
      const feed = climbing ? 0.62 : 0.16;
      throttle = clamp(feed + (desiredSpeed - vf) * 0.55, -1, 1);
      if (remain < 0.5 && vf > 0.2) throttle = -1;
    }
  } else {
    throttle = 0;
  }
  return { throttle, steer };
}

function fixedStep(dt: number): void {
  // controls for this fixed substep
  let throttle = sim.throttle;
  let steer = sim.steer;
  if (sim.autopilot) {
    const c = autopilotControls();
    throttle = c.throttle;
    steer = c.steer;
  }

  const mass = sim.mass;
  const weight = mass * G;
  const q = poseQuaternion();
  mat4.makeRotationFromQuaternion(q);
  const e = mat4.elements;
  const m0 = e[0], m1 = e[1], m2 = e[2], m4 = e[4], m5 = e[5], m6 = e[6], m8 = e[8], m9 = e[9], m10 = e[10];

  // --- buoyancy from cells ---
  const bf = buoyancyForces();
  let fy = bf.fy - weight;
  let fx = 0, fz = 0;
  let tauRoll = bf.tauRoll;
  let tauPitch = bf.tauPitch;
  sim.submergedVolume = bf.vol;

  // --- ground springs and dampers along both tracks ---
  const ox = sim.x, oy = sim.y, oz = sim.z;
  const comX = ox + m4 * COM_Y, comY = oy + m5 * COM_Y, comZ = oz + m6 * COM_Y;
  const wxAxisX = m0 * sim.rollVel + m4 * sim.yawVel + m8 * sim.pitchVel;
  const wxAxisZ = m2 * sim.rollVel + m6 * sim.yawVel + m10 * sim.pitchVel;
  let groundNormalPoints = 0;
  for (const side of [-1, 1]) {
    const lz = side * TRACK_Z;
    for (const lx of CONTACT_X) {
      const rwx = m0 * lx + m8 * lz; // point relative to origin in world
      const rwy = m1 * lx + m9 * lz;
      const rwz = m2 * lx + m10 * lz;
      const wx = ox + rwx, wy = oy + rwy, wz = oz + rwz;
      const pen = groundHeight(wx, wz) - wy;
      if (pen <= 0) continue;
      const vPointY = sim.vy + wxAxisZ * rwx - wxAxisX * rwz;
      const F = Math.max(0, K_GROUND * Math.min(pen, 0.4) - C_GROUND * vPointY);
      if (F !== 0) groundNormalPoints++;
      fy += F;
      const armX = wx - comX, armZ = wz - comZ;
      const twx = -armZ * F, twz = armX * F;
      tauRoll += twx * m0 + twz * m2;
      tauPitch += twx * m8 + twz * m10;
    }
  }
  sim.contactCount = groundNormalPoints;

  // --- drive, traction and drag ---
  const fwdX = Math.cos(sim.heading), fwdZ = -Math.sin(sim.heading);
  const rightX = Math.sin(sim.heading), rightZ = Math.cos(sim.heading);
  const vf = sim.vx * fwdX + sim.vz * fwdZ;
  const grounded = groundNormalPoints > 0 || measureGround() > 0;
  if (grounded) {
    // track grip kills sideways slip
    const lateral = sim.vx * rightX + sim.vz * rightZ;
    const keep = Math.exp(-6 * dt);
    sim.vx -= rightX * lateral * (1 - keep);
    sim.vz -= rightZ * lateral * (1 - keep);

    if (throttle > 0.0001) {
      const fade = clamp(1 - vf / VMAX_LAND, 0, 1);
      const F = throttle * ENGINE_FORCE * fade;
      fx += F * fwdX; fz += F * fwdZ;
    } else if (throttle < -0.0001) {
      const fade = clamp(1 + vf / VMAX_REV, 0, 1);
      const F = throttle * ENGINE_REV_FORCE * fade;
      fx += F * fwdX; fz += F * fwdZ;
    } else {
      const coast = -vf * 350;
      fx += coast * fwdX; fz += coast * fwdZ;
    }
  }

  // water thrust and hydrodynamic drag, scaled by wetted share of the hull
  const fw = clamp(bf.vol / 10, 0, 1);
  if (fw > 0.001) {
    const Fwater = throttle * WATER_THRUST * fw;
    fx += Fwater * fwdX; fz += Fwater * fwdZ;
    const vh = Math.hypot(sim.vx, sim.vz);
    fx -= fw * (C_WLIN + C_WQUAD * vh) * sim.vx;
    fz -= fw * (C_WLIN + C_WQUAD * vh) * sim.vz;
    fy -= C_HEAVE * fw * sim.vy;
    tauRoll -= C_ROLL * fw * sim.rollVel;
    tauPitch -= C_PITCH * fw * sim.pitchVel;
  }

  // --- steering --- (tracks bite hard on land, gentler in the water)
  const fwNow = clamp(bf.vol / 10, 0, 1);
  const turnRate = TURN_RATE * (1 - 0.63 * fwNow);
  const targetYaw = -steer * turnRate;
  sim.yawVel += (targetYaw - sim.yawVel) * Math.min(1, 5 * dt);

  // --- integrate ---
  const Iroll = mass / 12 * (2.94 * 2.94 + 2.0 * 2.0);
  const Ipitch = mass / 12 * (HULL_L * HULL_L + 2.0 * 2.0);
  sim.rollVel += (tauRoll / Iroll) * dt;
  sim.pitchVel += (tauPitch / Ipitch) * dt;
  sim.heading += sim.yawVel * dt;
  sim.roll += sim.rollVel * dt;
  sim.pitch += sim.pitchVel * dt;

  sim.vx += (fx / mass) * dt;
  sim.vy += (fy / mass) * dt;
  sim.vz += (fz / mass) * dt;
  sim.x += sim.vx * dt;
  sim.y += sim.vy * dt;
  sim.z += sim.vz * dt;
  const vfNew = sim.vx * Math.cos(sim.heading) - sim.vz * Math.sin(sim.heading);
  sim.wheelAngle += (vfNew / WHEEL_R) * dt;
  sim.t += dt;

  refreshDiagnostics();
  if (sim.submergedVolume > 0.2) sim.wetness = Math.min(1, sim.wetness + dt * 0.9);
  else sim.wetness = Math.max(0, sim.wetness - dt * 0.03);
  updateWetLook();
  applyTransform();
  if (sim.autopilot && sim.x >= 60 && Math.abs(vf) < 0.15) autopilotDone = true;
}

function step(dt: number): void {
  acc += dt;
  while (acc >= H_STEP - 1e-12) {
    acc -= H_STEP;
    fixedStep(H_STEP);
  }
  if (acc < 0) acc = 0;
}

function state() {
  refreshDiagnostics();
  applyTransform();
  return {
    t: sim.t, x: sim.x, y: sim.y, z: sim.z,
    heading: sim.heading, pitch: sim.pitch, roll: sim.roll,
    vx: sim.vx, vy: sim.vy, vz: sim.vz, mass: sim.mass,
    submergedVolume: sim.submergedVolume, afloat: sim.afloat, wheelAngle: sim.wheelAngle
  };
}

// ---------- Camera ----------
const camTarget = new THREE.Vector3();
function updateCamera(dt: number, snap: boolean): void {
  const qH = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), sim.heading);
  const off = new THREE.Vector3(2.8, 4.8, 11.5).applyQuaternion(qH);
  const desired = new THREE.Vector3(sim.x, sim.y, sim.z).add(off);
  const floor = Math.max(groundHeight(desired.x, desired.z), waveHeight(desired.x, desired.z, sim.t, sim.waves)) + 0.8;
  if (desired.y < floor) desired.y = floor;
  const look = new THREE.Vector3(sim.x, sim.y + 0.9, sim.z);
  if (snap || dt <= 0) {
    camera.position.copy(desired);
    camTarget.copy(look);
  } else {
    const k = 1 - Math.exp(-dt * 3.2);
    camera.position.lerp(desired, k);
    camTarget.lerp(look, k);
  }
  camera.lookAt(camTarget);
}

// HUD
const hud = document.createElement('div');
hud.style.cssText = 'position:fixed;left:14px;bottom:12px;color:#f2f5f0;font:13px/1.3 monospace;text-shadow:0 1px 3px #000;pointer-events:none;';
document.body.appendChild(hud);
function updateHud(): void {
  const sp = Math.hypot(sim.vx, sim.vz) * 3.6;
  const draught = Math.max(0, sim.y + HULL_Y1);
  hud.textContent = `${sp.toFixed(1)} km/h  draught ${draught.toFixed(2)} m  ${sim.afloat ? 'afloat' : 'on tracks'}`;
}

// ---------- Input ----------
window.addEventListener('keydown', (ev) => {
  const k = ev.key.toLowerCase();
  if (k === 'r') { reset(); return; }
  if (k === 'w' || k === 's' || k === 'a' || k === 'd') {
    sim.autopilot = false;
    if (k === 'w') sim.throttle = 1;
    if (k === 's') sim.throttle = -1;
    if (k === 'a') sim.steer = -1;
    if (k === 'd') sim.steer = 1;
  }
});
window.addEventListener('keyup', (ev) => {
  const k = ev.key.toLowerCase();
  if (k === 'w' || k === 's') sim.throttle = 0;
  if (k === 'a' || k === 'd') sim.steer = 0;
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- Loop ----------
let lastTime = 0;
let firstFrame = true;
let doneTimer = 0;
renderer.setAnimationLoop((timeMs: number) => {
  const dt = lastTime === 0 ? 1 / 60 : Math.min(0.1, (timeMs - lastTime) / 1000);
  lastTime = timeMs;
  if (!paused) step(dt);
  if (!paused && sim.autopilot && sim.x >= 59.8 && Math.hypot(sim.vx, sim.vz) < 0.12) {
    doneTimer += dt;
    if (doneTimer > 4) { doneTimer = 0; reset({ waves: sim.waves }); }
  } else {
    doneTimer = 0;
  }
  updateWaterMesh();
  updateWakeFx();
  updateCamera(dt, false);
  sun.target.position.set(sim.x, sim.y, sim.z);
  sun.position.copy(sunDir).multiplyScalar(80).add(sun.target.position);
  updateHud();
  renderer.render(scene, camera);
  if (firstFrame) { firstFrame = false; (window as any).__ready = true; }
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__game = {
  get paused() { return paused; },
  set paused(v: boolean) { paused = !!v; },
  vehicle,
  reset, control, step, state, groundHeight
};

reset();

```