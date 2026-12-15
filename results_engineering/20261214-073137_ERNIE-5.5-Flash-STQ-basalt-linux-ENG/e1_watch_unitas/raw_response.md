```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ============================================================
   UNITAS 6497-1 — hand wound, 17 jewels, 18000 vph
   1 unit = 1 mm, plate in x-z plane, all axes +y
   ============================================================ */

const TAU = Math.PI * 2;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

/* ---------------- procedural finishes (no network) --------- */
function cGeneve(w = 1024, h = 1024, base = '#b9a271'): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d')!;
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  const band = 96;
  for (let i = -h; i < w + h; i += band) {
    const gr = g.createLinearGradient(i, 0, i + band, h * 0.35);
    gr.addColorStop(0, 'rgba(255,255,255,0.16)');
    gr.addColorStop(0.45, 'rgba(255,255,255,0.02)');
    gr.addColorStop(0.55, 'rgba(0,0,0,0.10)');
    gr.addColorStop(1, 'rgba(0,0,0,0.02)');
    g.fillStyle = gr;
    g.beginPath(); g.moveTo(i, 0); g.lineTo(i + band, 0);
    g.lineTo(i + band + h * 0.35, h); g.lineTo(i + h * 0.35, h); g.closePath(); g.fill();
  }
  for (let i = 0; i < 2600; i++) {
    g.fillStyle = `rgba(0,0,0,${Math.random() * 0.05})`;
    g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 1);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
function perlage(w = 1024, h = 1024, base = '#c3ab7c'): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d')!;
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  const r = 26;
  for (let y = -r; y < h + r; y += r * 0.78) {
    for (let x = -r; x < w + r; x += r * 0.86) {
      const ox = x + ((Math.round(y / (r * 0.78)) % 2) * r * 0.43);
      const gr = g.createRadialGradient(ox - r * 0.3, y - r * 0.3, 1, ox, y, r);
      gr.addColorStop(0, 'rgba(255,255,255,0.20)');
      gr.addColorStop(0.6, 'rgba(255,255,255,0.05)');
      gr.addColorStop(1, 'rgba(0,0,0,0.13)');
      g.fillStyle = gr; g.beginPath(); g.arc(ox, y, r, 0, TAU); g.fill();
      g.strokeStyle = 'rgba(0,0,0,0.10)'; g.lineWidth = 1.2;
      g.beginPath(); g.arc(ox, y, r * 0.94, 0, TAU); g.stroke();
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
function brushed(w = 512, h = 512, base = '#c9ced6'): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d')!;
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 5000; i++) {
    g.strokeStyle = `rgba(${Math.random() > 0.5 ? '255,255,255' : '0,0,0'},${Math.random() * 0.06})`;
    g.beginPath(); const y = Math.random() * h;
    g.moveTo(0, y); g.lineTo(w, y + (Math.random() - 0.5) * 3); g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
function engraveTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 256;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 1024, 256);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = '600 92px Georgia, serif';
  g.fillStyle = 'rgba(20,16,10,0.92)';
  g.fillText('UNITAS 6497  17 JEWELS  SWISS MADE', 512, 132);
  g.font = '600 60px Georgia, serif';
  g.fillStyle = 'rgba(255,255,255,0.22)';
  g.fillText('UNITAS 6497  17 JEWELS  SWISS MADE', 512, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

/* ---------------- materials -------------------------------- */
const texGeneve = cGeneve();
const texPerlage = perlage();
const texBrush = brushed();
const texEngrave = engraveTexture();

const matBrass = new THREE.MeshPhysicalMaterial({
  color: 0xd8b978, metalness: 1, roughness: 0.30, map: texGeneve,
  clearcoat: 0.35, clearcoatRoughness: 0.25, envMapIntensity: 1.15
});
const matPlate = new THREE.MeshPhysicalMaterial({
  color: 0xd9bd86, metalness: 1, roughness: 0.34, map: texPerlage,
  clearcoat: 0.25, clearcoatRoughness: 0.3, envMapIntensity: 1.05
});
const matSteel = new THREE.MeshPhysicalMaterial({
  color: 0xd6dbe2, metalness: 1, roughness: 0.16, map: texBrush,
  clearcoat: 0.6, clearcoatRoughness: 0.12, envMapIntensity: 1.3
});
const matSteelDark = new THREE.MeshPhysicalMaterial({
  color: 0x9aa2ad, metalness: 1, roughness: 0.28, envMapIntensity: 1.0
});
const matBlue = new THREE.MeshPhysicalMaterial({
  color: 0x2148b8, metalness: 1, roughness: 0.13,
  clearcoat: 0.8, clearcoatRoughness: 0.08, envMapIntensity: 1.4
});
const matRuby = new THREE.MeshPhysicalMaterial({
  color: 0xb00d22, metalness: 0, roughness: 0.06, transmission: 0.55,
  thickness: 0.8, ior: 1.76, clearcoat: 1, clearcoatRoughness: 0.03,
  attenuationColor: new THREE.Color(0x8c0a18), attenuationDistance: 1.4,
  envMapIntensity: 1.5
});
const matChaton = new THREE.MeshPhysicalMaterial({
  color: 0xe0b64a, metalness: 1, roughness: 0.12, envMapIntensity: 1.4
});
const matHair = new THREE.MeshPhysicalMaterial({
  color: 0x2b4fbf, metalness: 1, roughness: 0.10,
  clearcoat: 0.9, clearcoatRoughness: 0.05, envMapIntensity: 1.5
});
const matBridge = new THREE.MeshPhysicalMaterial({
  color: 0xcdb184, metalness: 1, roughness: 0.26, map: texGeneve,
  clearcoat: 0.5, clearcoatRoughness: 0.18, envMapIntensity: 1.2
});
const matBlack = new THREE.MeshPhysicalMaterial({ color: 0x14161a, metalness: 0.4, roughness: 0.55 });
const matLabel = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false });

/* ---------------- renderer / scene ------------------------- */
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080a);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(32, window.innerWidth / window.innerHeight, 0.5, 400);
camera.position.set(26, 44, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2.2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 12;
controls.maxDistance = 130;
controls.maxPolarAngle = Math.PI * 0.495;

/* ---------------- lights ----------------------------------- */
const key = new THREE.DirectionalLight(0xfff2dd, 3.4);
key.position.set(24, 40, 18);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -40; key.shadow.camera.right = 40;
key.shadow.camera.top = 40; key.shadow.camera.bottom = -40;
key.shadow.camera.near = 1; key.shadow.camera.far = 120;
key.shadow.bias = -0.0008; key.shadow.radius = 3;
scene.add(key);

const fill = new THREE.DirectionalLight(0xcfe0ff, 1.15);
fill.position.set(-30, 22, -14); scene.add(fill);

const rim = new THREE.DirectionalLight(0xffe6c0, 2.2);
rim.position.set(-6, 12, -34); scene.add(rim);

const under = new THREE.PointLight(0x88aaff, 22, 90, 2);
under.position.set(0, -14, 0); scene.add(under);

/* ---------------- composer (subtle bloom) ------------------ */
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.22, 0.6, 0.92);
composer.addPass(bloom);
composer.addPass(new OutputPass());

/* ---------------- geometry helpers ------------------------- */
function extrudeFlat(shape: THREE.Shape, depth: number, bevel = 0.06): THREE.ExtrudeGeometry {
  const g = new THREE.ExtrudeGeometry(shape, {
    depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel,
    bevelSegments: 2, curveSegments: 20, steps: 1
  });
  g.rotateX(-Math.PI / 2);       // shape XY -> world XZ, extrusion along +y
  return g;
}
function toothedShape(teeth: number, radius: number, toothDepth: number): THREE.Shape {
  const s = new THREE.Shape();
  const step = TAU / teeth;
  for (let i = 0; i < teeth; i++) {
    const a0 = i * step;
    const pts: [number, number][] = [
      [a0 + step * 0.02, radius - toothDepth],
      [a0 + step * 0.20, radius],
      [a0 + step * 0.52, radius],
      [a0 + step * 0.70, radius - toothDepth],
      [a0 + step * 0.98, radius - toothDepth]
    ];
    pts.forEach(([a, r], j) => {
      const x = Math.cos(a) * r, y = Math.sin(a) * r;
      if (i === 0 && j === 0) s.moveTo(x, y); else s.lineTo(x, y);
    });
  }
  s.closePath();
  return s;
}
function ringShape(rOuter: number, rInner: number): THREE.Shape {
  const s = new THREE.Shape(); s.absarc(0, 0, rOuter, 0, TAU, false);
  const h = new THREE.Path(); h.absarc(0, 0, rInner, 0, TAU, true); s.holes.push(h);
  return s;
}
function spokeShape(rOuter: number, rInner: number, spokes: number, hubR: number): THREE.Shape {
  const s = new THREE.Shape(); s.absarc(0, 0, rOuter, 0, TAU, false);
  const w = 0.16;
  for (let i = 0; i < spokes; i++) {
    const a = (i / spokes) * TAU;
    const p = new THREE.Path();
    const pts: [number, number][] = [
      [Math.cos(a - w) * hubR, Math.sin(a - w) * hubR],
      [Math.cos(a - w * 1.5) * rInner, Math.sin(a - w * 1.5) * rInner],
      [Math.cos(a + w * 1.5) * rInner, Math.sin(a + w * 1.5) * rInner],
      [Math.cos(a + w) * hubR, Math.sin(a + w) * hubR]
    ];
    pts.forEach(([x, y], j) => (j === 0 ? p.moveTo(x, y) : p.lineTo(x, y)));
    p.closePath(); s.holes.push(p);
  }
  const h = new THREE.Path(); h.absarc(0, 0, hubR, 0, TAU, true); s.holes.push(h);
  return s;
}
function spiralShape(turns: number, r0: number, r1: number, width: number): THREE.Shape {
  const pts: THREE.Vector2[] = [];
  const N = Math.floor(turns * 90);
  for (let i = 0; i <= N; i++) {
    const f = i / N, a = f * turns * TAU, r = r0 + (r1 - r0) * f;
    pts.push(new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r));
  }
  const left: THREE.Vector2[] = [], right: THREE.Vector2[] = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
    const d = new THREE.Vector2().subVectors(b, a).normalize();
    const n = new THREE.Vector2(-d.y, d.x).multiplyScalar(width * 0.5);
    left.push(pts[i].clone().add(n)); right.push(pts[i].clone().sub(n));
  }
  const s = new THREE.Shape(left.concat(right.reverse()));
  s.closePath(); return s;
}
function tubePath(pts: THREE.Vector3[], radius: number, mat: THREE.Material, name: string): THREE.Mesh {
  const curve = new THREE.CatmullRomCurve3(pts);
  const m = new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(24, pts.length * 3), radius, 6, false), mat);
  m.name = name; return m;
}

/* ---------------- registry -------------------------------- */
const parts: THREE.Object3D[] = [];
const spin: { obj: THREE.Object3D; axis: 'y' | 'z'; sign: number; key: keyof State }[] = [];
const explodeGroups: { obj: THREE.Object3D; base: THREE.Vector3; dir: THREE.Vector3 }[] = [];
const labels: { el: HTMLDivElement; anchor: THREE.Object3D; base: THREE.Vector3 }[] = [];

function reg<T extends THREE.Object3D>(o: T, name: string): T {
  o.name = name; parts.push(o); return o;
}
function add<T extends THREE.Object3D>(parent: THREE.Object3D, o: T): T { parent.add(o); return o; }

/* ---------------- layout ----------------------------------- */
const MOD = 0.1;
const barrel = { teeth: 72, pinion: 12, radius: MOD * 72 / 2, pinionRadius: MOD * 12 / 2 };
const center = { teeth: 80, pinion: 12, radius: MOD * 80 / 2, pinionRadius: MOD * 12 / 2 };
const third = { teeth: 75, pinion: 10, radius: MOD * 75 / 2, pinionRadius: MOD * 10 / 2 };
const fourth = { teeth: 80, pinion: 10, radius: MOD * 80 / 2, pinionRadius: MOD * 10 / 2 };
const escape = { teeth: 15, pinion: 8, radius: MOD * 15 / 2, pinionRadius: MOD * 8 / 2 };

const P = {
  barrel: V(-13, 0, -5),
  center: V(0, 0, 0),
  third: V(0, 0, 4.75),
  fourth: V(0, 0, 8.75),
  escape: V(0, 0, 9.55),
  pallet: V(4.4, 0, 9.55),
  balance: V(9.6, 0, 9.55),
  crown: V(17.5, 0, 0)
};

/* ---------------- build: main plate ------------------------ */
const root = new THREE.Group(); scene.add(root);

const plateShape = new THREE.Shape();
plateShape.absarc(0, 0, 17.4, 0, TAU, false);
const plate = reg(new THREE.Mesh(extrudeFlat(plateShape, 1.15, 0.1), matPlate), 'main_plate');
plate.position.y = -1.15; add(root, plate);

// perlage is on the map; add a few real jewel chatons later
const barrelBridgeShape = new THREE.Shape();
barrelBridgeShape.absarc(0, 0, 8.2, 0, TAU, false);
const barrelBridge = reg(new THREE.Mesh(extrudeFlat(barrelBridgeShape, 0.7, 0.12), matBridge), 'barrel_bridge');
barrelBridge.position.set(P.barrel.x, 2.35, P.barrel.z); add(root, barrelBridge);

const trainBridgeShape = new THREE.Shape();
trainBridgeShape.absarc(0, 0, 6.0, 0, TAU, false);
const trainBridge = reg(new THREE.Mesh(extrudeFlat(trainBridgeShape, 0.7, 0.12), matBridge), 'train_bridge');
trainBridge.position.set(P.fourth.x, 2.35, P.fourth.z - 1.2); add(root, trainBridge);

const balanceCockShape = new THREE.Shape();
balanceCockShape.absarc(0, 0, 4.6, 0, TAU, false);
const balanceCock = reg(new THREE.Mesh(extrudeFlat(balanceCockShape, 0.75, 0.14), matBridge), 'balance_cock');
balanceCock.position.set(P.balance.x, 2.5, P.balance.z); add(root, balanceCock);

const palletBridgeShape = new THREE.Shape();
palletBridgeShape.absarc(0, 0, 2.2, 0, TAU, false);
const palletBridge = reg(new THREE.Mesh(extrudeFlat(palletBridgeShape, 0.6, 0.1), matBridge), 'pallet_bridge');
palletBridge.position.set(P.pallet.x, 2.2, P.pallet.z); add(root, palletBridge);

// engraved text on the barrel bridge
const eng = new THREE.Mesh(new THREE.PlaneGeometry(11, 2.75), new THREE.MeshBasicMaterial({
  map: texEngrave, transparent: true, depthWrite: false, opacity: 0.95
}));
eng.rotation.x = -Math.PI / 2; eng.position.set(P.barrel.x, 3.16, P.barrel.z + 0.4);
eng.name = 'engraving'; add(root, eng);

/* ---------------- wheels ----------------------------------- */
type Wheel = { g: THREE.Group; data: { teeth: number; pinion: number; radius: number; pinionRadius: number } };
const wheels: Record<string, Wheel> = {};

function buildWheel(
  key: string, data: { teeth: number; pinion: number; radius: number; pinionRadius: number },
  pos: THREE.Vector3, spokes: number, thick: number, spinKey: keyof State, sign: number,
  matWheel: THREE.Material = matSteel
): Wheel {
  const g = new THREE.Group(); g.position.copy(pos); add(root, g);
  g.userData = { teeth: data.teeth, pinion: data.pinion, radius: data.radius, pinionRadius: data.pinionRadius };

  const wheelShape = toothedShape(data.teeth, data.radius, 0.11);
  const wheel = reg(new THREE.Mesh(extrudeFlat(wheelShape, thick, 0.03), matWheel), `${key}_wheel`);
  add(g, wheel);

  // crossings (spokes) as a separate openwork disc under the teeth
  const cross = reg(new THREE.Mesh(extrudeFlat(spokeShape(data.radius * 0.80, data.radius * 0.30, spokes, data.radius * 0.22), thick * 0.7, 0.02), matWheel), `${key}_crossings`);
  cross.position.y = thick * 0.15; add(g, cross);

  const pin = reg(new THREE.Mesh(extrudeFlat(toothedShape(data.pinion, data.pinionRadius, 0.07), thick * 1.5, 0.02), matSteel), `${key}_pinion`);
  pin.position.y = -thick * 0.55; add(g, pin);

  const arbor = reg(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 4.4, 12), matSteel), `${key}_arbor`);
  arbor.position.y = 1.2; add(g, arbor);

  spin.push({ obj: g, axis: 'y', sign, key: spinKey });
  return { g, data };
}

wheels.barrel = buildWheel('barrel', barrel, P.barrel, 6, 0.9, 'barrel', -1, matBrass);
wheels.center = buildWheel('center', center, P.center, 6, 0.8, 'center', 1);
wheels.third = buildWheel('third', third, P.third, 5, 0.7, 'third', -1);
wheels.fourth = buildWheel('fourth', fourth, P.fourth, 5, 0.7, 'fourth', 1);
wheels.escape = buildWheel('escape', escape, P.escape, 5, 0.5, 'escape', 1, matSteel);

/* ---------------- mainspring + barrel drum ----------------- */
const drumShape = ringShape(3.55, 3.30);
const drum = reg(new THREE.Mesh(extrudeFlat(drumShape, 1.5, 0.04), matSteelDark), 'mainspring_barrel');
drum.position.set(P.barrel.x, 0.15, P.barrel.z); add(root, drum);

const mainspring = reg(new THREE.Mesh(extrudeFlat(spiralShape(6.2, 0.85, 3.15, 0.10), 0.85, 0.015), matBlue), 'mainspring');
mainspring.position.set(P.barrel.x, 0.30, P.barrel.z); add(root, mainspring);

const arbor = reg(new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 3.4, 16), matSteel), 'arbor');
arbor.position.set(P.barrel.x, 1.0, P.barrel.z); add(root, arbor);

const ratchet = reg(new THREE.Mesh(extrudeFlat(toothedShape(30, 2.35, 0.13), 0.45, 0.03), matSteel), 'ratchet_wheel');
ratchet.position.set(P.barrel.x, 2.55, P.barrel.z); add(root, ratchet);

const click = reg(new THREE.Mesh(extrudeFlat((() => {
  const s = new THREE.Shape();
  s.moveTo(0, 0); s.lineTo(2.1, 0.42); s.lineTo(2.0, 0.95); s.lineTo(0.15, 0.62); s.closePath(); return s;
})(), 0.35, 0.03), matSteel), 'click');
click.position.set(P.barrel.x + 2.2, 2.6, P.barrel.z + 1.0); add(root, click);

/* ---------------- motion works (12:1) ---------------------- */
const cannon = reg(new THREE.Mesh(extrudeFlat(toothedShape(12, 0.6, 0.06), 1.2, 0.02), matSteel), 'cannon_pinion');
cannon.position.set(0, 2.1, 0); add(root, cannon);
spin.push({ obj: cannon, axis: 'y', sign: 1, key: 'minute' });

const minuteWheel = reg(new THREE.Mesh(extrudeFlat(toothedShape(30, 1.5, 0.09), 0.4, 0.02), matBrass), 'minute_wheel');
minuteWheel.position.set(2.1, 2.35, 0); add(root, minuteWheel);
spin.push({ obj: minuteWheel, axis: 'y', sign: -1, key: 'minute' });

const hourWheel = reg(new THREE.Mesh(extrudeFlat(toothedShape(36, 1.8, 0.09), 0.4, 0.02), matBrass), 'hour_wheel');
hourWheel.position.set(0, 2.5, 0); add(root, hourWheel);
spin.push({ obj: hourWheel, axis: 'y', sign: 1, key: 'hour' });

/* ---------------- escapement ------------------------------- */
const forkShape = new THREE.Shape();
forkShape.moveTo(-1.5, -0.22); forkShape.lineTo(0.2, -0.16);
forkShape.lineTo(1.0, -0.95); forkShape.lineTo(1.55, -0.80);
forkShape.lineTo(0.75, 0.05); forkShape.lineTo(1.0, 0.95);
forkShape.lineTo(1.55, 0.80); forkShape.lineTo(0.2, 0.16);
forkShape.lineTo(-1.5, 0.22); forkShape.closePath();
const fork = reg(new THREE.Mesh(extrudeFlat(forkShape, 0.32, 0.03), matSteel), 'pallet_fork');
fork.position.set(P.pallet.x, 1.6, P.pallet.z); add(root, fork);
spin.push({ obj: fork, axis: 'y', sign: 1, key: 'pallet' });

const palletJewelL = reg(new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.3, 0.26), matRuby), 'pallet_jewel_entry');
palletJewelL.position.set(-1.35, 0.1, 0); add(fork, palletJewelL);
const palletJewelR = reg(new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.3, 0.26), matRuby), 'pallet_jewel_exit');
palletJewelR.position.set(-1.35, 0.1, 0.001); add(fork, palletJewelR);

const rollerShape = new THREE.Shape(); rollerShape.absarc(0, 0, 0.85, 0, TAU, false);
const roller = reg(new THREE.Mesh(extrudeFlat(rollerShape, 0.25, 0.02), matSteel), 'roller_table');
roller.position.set(P.balance.x, 1.4, P.balance.z); add(root, roller);
spin.push({ obj: roller, axis: 'y', sign: 1, key: 'balance' });

const impulsePin = reg(new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.5, 8), matRuby), 'impulse_pin');
impulsePin.position.set(0.62, 0.1, 0); add(roller, impulsePin);

/* ---------------- balance ---------------------------------- */
const balance = new THREE.Group(); balance.position.set(P.balance.x, 0, P.balance.z); add(root, balance);
spin.push({ obj: balance, axis: 'y', sign: 1, key: 'balance' });

const rimShape = ringShape(4.3, 3.55);
const balanceRim = reg(new THREE.Mesh(extrudeFlat(rimShape, 0.85, 0.06), matBrass), 'balance_wheel');
balanceRim.position.y = 1.05; add(balance, balanceRim);

const balanceCross = reg(new THREE.Mesh(extrudeFlat(spokeShape(3.6, 0.9, 3, 0.55), 0.5, 0.03), matSteel), 'balance_arms');
balanceCross.position.y = 1.2; add(balance, balanceCross);

for (let i = 0; i < 16; i++) {
  const a = (i / 16) * TAU;
  const scr = reg(new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.5, 8), matSteel), `balance_screw_${i + 1}`);
  scr.position.set(Math.cos(a) * 3.95, 1.5, Math.sin(a) * 3.95); add(balance, scr);
}
const balanceStaff = reg(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 4.2, 10), matSteel), 'balance_staff');
balanceStaff.position.y = 1.4; add(balance, balanceStaff);

const hairspring = reg(new THREE.Mesh(extrudeFlat(spiralShape(11.5, 0.55, 3.4, 0.055), 0.16, 0.008), matHair), 'hairspring');
hairspring.position.y = 2.05; add(balance, hairspring);

const stud = reg(new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.55, 0.55), matSteel), 'stud');
stud.position.set(P.balance.x + 3.2, 2.6, P.balance.z - 2.4); add(root, stud);

/* ---------------- crown / stem / setting lever ------------- */
const crownShape = toothedShape(18, 2.3, 0.35);
const crown = reg(new THREE.Mesh(extrudeFlat(crownShape, 2.0, 0.12), matSteel), 'crown');
crown.rotation.z = Math.PI / 2; crown.position.set(P.crown.x, 1.6, 0); add(root, crown);

const stem = reg(new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 8.5, 12), matSteel), 'stem');
stem.rotation.z = Math.PI / 2; stem.position.set(13.0, 1.6, 0); add(root, stem);

const settingLever = reg(new THREE.Mesh(extrudeFlat((() => {
  const s = new THREE.Shape(); s.moveTo(0, -0.3); s.lineTo(3.4, -0.55);
  s.lineTo(3.6, 0.3); s.lineTo(0.2, 0.35); s.closePath(); return s;
})(), 0.3, 0.03), matSteel), 'setting_lever');
settingLever.position.set(11.4, 1.2, 1.1); add(root, settingLever);

/* ---------------- jewels ----------------------------------- */
const jewelSpots: THREE.Vector3[] = [
  P.barrel.clone().setY(2.9), P.center.clone().setY(2.9), P.third.clone().setY(2.9),
  P.fourth.clone().setY(2.9), P.escape.clone().setY(2.9),
  P.pallet.clone().setY(2.6), P.balance.clone().setY(3.4),
  V(2.1, 2.9, 0), V(0, 3.0, 0),
  V(-8, 2.0, 8), V(8, 2.0, -8), V(-8, 2.0, -9),
  V(11, 2.0, 5), V(12.5, 2.0, -4), V(-12, 2.0, 4),
  V(4, 2.0, -11), V(-3, 2.0, 12)
];
for (let i = 0; i < 17; i++) {
  const g = new THREE.Group(); g.position.copy(jewelSpots[i]); add(root, g);
  const chat = reg(new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.22, 20), matChaton), `chaton_${i + 1}`);
  g.add(chat);
  const jw = reg(new THREE.Mesh(new THREE.CylinderGeometry(0.30, 0.30, 0.30, 18), matRuby), `jewel_${i + 1}`);
  jw.position.y = 0.14; g.add(jw);
}

/* ---------------- screws ----------------------------------- */
function screw(name: string, x: number, z: number, y = 2.9, r = 0.55): void {
  const g = new THREE.Group(); g.position.set(x, y, z); add(root, g);
  const head = reg(new THREE.Mesh(new THREE.CylinderGeometry(r, r * 0.92, 0.28, 18), matBlue), name);
  g.add(head);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(r * 1.7, 0.09, 0.13), matBlack);
  slot.position.y = 0.15; g.add(slot);
  const shank = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.45, r * 0.45, 1.1, 10), matSteelDark);
  shank.position.y = -0.6; g.add(shank);
}
const screwSpots: [number, number][] = [
  [P.barrel.x - 5.5, P.barrel.z - 5.5], [P.barrel.x + 5.5, P.barrel.z + 5.5],
  [P.fourth.x - 4.2, P.fourth.z - 4.2], [P.fourth.x + 4.2, P.fourth.z + 4.2],
  [P.balance.x - 3.2, P.balance.z + 3.2], [P.balance.x + 3.2, P.balance.z - 3.2],
  [P.pallet.x - 1.6, P.pallet.z + 1.6], [P.pallet.x + 1.6, P.pallet.z - 1.6],
  [-13, 9], [13, 9], [-13, -10], [13, -10], [0, 14.5], [0, -14.5]
];
screwSpots.forEach(([x, z], i) => screw(`screw_${i + 1}`, x, z, 3.05, 0.5));

/* ---------------- labels ----------------------------------- */
const labelHost = document.createElement('div');
labelHost.style.cssText = 'position:fixed;inset:0;pointer-events:none;overflow:hidden;';
document.body.appendChild(labelHost);

function label(text: string, anchor: THREE.Object3D, offset: THREE.Vector3): void {
  const el = document.createElement('div');
  el.textContent = text;
  el.style.cssText = 'position:absolute;transform:translate(-50%,-50%);font:11px/1.25 ui-monospace,monospace;color:#e8dcc0;background:rgba(8,9,12,0.62);border:1px solid rgba(200,180,130,0.28);border-radius:4px;padding:2px 6px;white-space:nowrap;letter-spacing:0.02em;';
  labelHost.appendChild(el);
  labels.push({ el, anchor, base: offset });
}
label('BARREL 72 / 12', wheels.barrel.g, V(0, 4.5, -5.5));
label('CENTER 80 / 12', wheels.center.g, V(-5.5, 4.5, 0));
label('THIRD 75 / 10', wheels.third.g, V(5.5, 4.5, 0));
label('FOURTH 80 / 10', wheels.fourth.g, V(6.0, 4.5, 0));
label('ESCAPE 15 / 8', wheels.escape.g, V(0, 4.0, 3.2));
label('PALLET FORK', fork, V(0, 3.2, 2.6));
label('BALANCE 2.5 Hz', balance, V(0, 5.2, 0));
label('HAIRSPRING', hairspring, V(0, 2.6, -3.4));
label('MOTION WORKS 12:1', cannon, V(3.4, 3.0, 1.6));
label('CROWN / STEM', crown, V(3.0, 3.0, 0));
label('MAINSPRING', mainspring, V(0, 3.0, 0));
label('BALANCE COCK', balanceCock, V(0, 3.4, -4.6));

/* ---------------- UI --------------------------------------- */
const ui = document.createElement('div');
ui.style.cssText = 'position:fixed;left:14px;bottom:14px;display:flex;gap:8px;align-items:center;font:12px ui-monospace,monospace;color:#d8cba8;';
document.body.appendChild(ui);
const btnPause = document.createElement('button');
btnPause.textContent = 'Pause';
btnPause.style.cssText = 'background:#171a20;color:#e6d9b8;border:1px solid #3a3f4a;border-radius:5px;padding:5px 10px;cursor:pointer;';
ui.appendChild(btnPause);
const btnExplode = document.createElement('button');
btnExplode.textContent = 'Explode (E)';
btnExplode.style.cssText = 'background:#171a20;color:#e6d9b8;border:1px solid #3a3f4a;border-radius:5px;padding:5px 10px;cursor:pointer;';
ui.appendChild(btnExplode);
const readout = document.createElement('span');
readout.style.cssText = 'opacity:0.75;';
ui.appendChild(readout);

/* ---------------- simulation ------------------------------- */
type State = {
  t: number; balance: number; pallet: number; escape: number; fourth: number;
  third: number; center: number; barrel: number; second: number; minute: number; hour: number;
};
let t = 0;
let paused = false;
let explodeTarget = 0;
let explodeCurrent = 0;

function state(): State {
  const k = Math.floor(5 * t + 1e-9);
  const tau = k / 5;
  const fourthA = TAU * tau / 60;
  const centerA = TAU * tau / 3600;
  return {
    t,
    balance: 1.2 * Math.PI * Math.sin(TAU * 2.5 * t),
    pallet: 0.2 * (k % 2 === 0 ? 1 : -1),
    escape: -k * TAU / 30,
    fourth: fourthA,
    third: -fourthA * fourth.pinion / third.teeth,
    center: centerA,
    barrel: -centerA * center.pinion / barrel.teeth,
    second: fourthA,
    minute: centerA,
    hour: centerA / 12
  };
}
function reset(): void {
  t = 0;
  spin.forEach(s => { s.obj.rotation[s.axis] = 0; });
  const s = state();
  spin.forEach(sp => { sp.obj.rotation[sp.axis] = s[sp.key] * sp.sign; });
}
function step(dt: number): void { t += Math.max(0, dt); }

/* ---------------- explode view ----------------------------- */
function registerExplode(obj: THREE.Object3D, dir: THREE.Vector3): void {
  explodeGroups.push({ obj, base: obj.position.clone(), dir: dir.clone().normalize() });
}
// each wheel group explodes radially in x-z plus a lift in y
Object.entries(wheels).forEach(([k, w]) => {
  const d = w.g.position.clone().setY(0);
  if (d.lengthSq() < 0.0001) d.set(0, 0, k === 'center' ? 1 : -1);
  registerExplode(w.g, d.multiplyScalar(1.0).setY(2.4 + Math.random() * 0.6));
});
registerExplode(drum, V(-1, 1.1, -0.4));
registerExplode(mainspring, V(-1, 2.0, -0.4));
registerExplode(arbor, V(-1, 2.8, -0.4));
registerExplode(ratchet, V(-1, 3.4, -0.4));
registerExplode(click, V(-1.4, 3.0, 0.6));
registerExplode(fork, V(0.9, 2.6, 0.6));
registerExplode(balance, V(1.2, 2.2, 0.5));
registerExplode(hairspring, V(1.2, 3.6, 0.5));
registerExplode(stud, V(1.4, 3.2, -0.8));
registerExplode(balanceCock, V(1.2, 4.2, 0.5));
registerExplode(palletBridge, V(0.9, 3.6, 0.6));
registerExplode(barrelBridge, V(-1, 4.2, -0.4));
registerExplode(trainBridge, V(0.4, 4.2, 0.4));
registerExplode(cannon, V(0, 3.4, 0));
registerExplode(minuteWheel, V(0.8, 3.2, 0));
registerExplode(hourWheel, V(0, 4.0, 0));
registerExplode(crown, V(1.6, 1.2, 0));
registerExplode(stem, V(1.4, 1.0, 0));
registerExplode(settingLever, V(1.2, 1.6, 0.4));
registerExplode(roller, V(1.2, 1.8, 0.5));

function applyExplode(f: number): void {
  explodeCurrent = f;
  for (const e of explodeGroups) e.obj.position.copy(e.base).addScaledVector(e.dir, f * 26);
  // jewels and screws travel with a generic radial push
  parts.forEach(p => {
    if (p.name.startsWith('jewel_') || p.name.startsWith('chaton_') || p.name.startsWith('screw_') || p.name.startsWith('balance_screw_')) {
      if (!p.userData.basePos) p.userData.basePos = p.position.clone();
      const b = p.userData.basePos as THREE.Vector3;
      const d = b.clone().setY(0);
      if (d.lengthSq() < 1e-4) d.set(0.3, 0, 0.3);
      d.normalize().setY(1.6);
      p.position.copy(b).addScaledVector(d, f * 22);
    }
  });
  plate.position.y = -1.15 - f * 10;
}
function toggleExplode(): void { explodeTarget = explodeTarget > 0.5 ? 0 : 1; }

btnPause.addEventListener('click', () => {
  paused = !paused; btnPause.textContent = paused ? 'Run' : 'Pause';
});
btnExplode.addEventListener('click', toggleExplode);
window.addEventListener('keydown', (e) => {
  if (e.key === 'e' || e.key === 'E') toggleExplode();
  if (e.key === ' ') { paused = !paused; btnPause.textContent = paused ? 'Run' : 'Pause'; e.preventDefault(); }
});

/* ---------------- resize ----------------------------------- */
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

/* ---------------- animation -------------------------------- */
reset();
applyExplode(0);

const clock = new THREE.Clock();
let firstFrame = true;
const tmp = new THREE.Vector3();

renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 1 / 30);
  if (!paused) step(delta);

  // explode animation
  if (Math.abs(explodeCurrent - explodeTarget) > 0.0005) {
    const dir = Math.sign(explodeTarget - explodeCurrent);
    applyExplode(THREE.MathUtils.clamp(explodeCurrent + dir * delta * 1.6, 0, 1));
  }

  const s = state();
  for (const sp of spin) sp.obj.rotation[sp.axis] = s[sp.key] * sp.sign;

  // hairspring breathing: scale the spiral with the balance amplitude
  const breath = 1 + 0.055 * Math.sin(TAU * 2.5 * s.t);
  hairspring.scale.set(breath, 1, breath);

  controls.update();
  composer.render();

  // labels
  const w = window.innerWidth, h = window.innerHeight;
  for (const L of labels) {
    L.anchor.getWorldPosition(tmp);
    tmp.add(L.base);
    tmp.project(camera);
    const vis = tmp.z < 1;
    L.el.style.display = vis ? 'block' : 'none';
    if (vis) {
      L.el.style.left = `${(tmp.x * 0.5 + 0.5) * w}px`;
      L.el.style.top = `${(-tmp.y * 0.5 + 0.5) * h}px`;
    }
  }
  readout.textContent = `t=${s.t.toFixed(2)}s  beat=${Math.floor(5 * s.t)}  ${paused ? 'PAUSED' : 'RUNNING'}`;

  if (firstFrame) { firstFrame = false; (window as any).__ready = true; }
});

/* ---------------- test hooks ------------------------------- */
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = {
  parts,
  reset,
  step,
  state,
  explode: (f: number) => { explodeTarget = 0; applyExplode(THREE.MathUtils.clamp(f, 0, 1)); },
  setPaused: (v: boolean) => { paused = !!v; btnPause.textContent = paused ? 'Run' : 'Pause'; },
  isPaused: () => paused,
  get time() { return t; }
};
```