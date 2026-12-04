```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ============================================================
   1. STATE OBJECT & HELPER FUNCTIONS
   ============================================================ */

const S = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  controls: null as OrbitControls | null,
  composer: null as EffectComposer | null,
  bokeh: null as BokehPass | null,
  mats: null as Record<string, THREE.Material> | null,
  geo: null as Record<string, THREE.BufferGeometry> | null,
  watch: null as unknown as Record<string, unknown>,
  parts: [] as THREE.Object3D[],
  rotators: [] as { obj: THREE.Object3D; key: string; phase: number }[],
  explodables: [] as { obj: THREE.Object3D; base: THREE.Vector3; dir: THREE.Vector3; dist: number }[],
  exploded: 0,
  explodeTarget: 0,
  paused: false,
  dof: true,
  clock: new THREE.Clock(),
  center: new THREE.Vector3(1, 2.2, -0.5),
  tmpV: new THREE.Vector3(),
};

const MOD = 0.1; // module, mm
const rOf = (teeth: number) => (MOD * teeth) / 2;

const TEETH = { barrel: 72, center: 80, third: 75, fourth: 80, escape: 15 };
const PINION = { center: 12, third: 10, fourth: 10, escape: 8 };

const POS: Record<string, { x: number; z: number }> = {
  barrel: { x: -5, z: 0 },
  center: { x: -5, z: -4.2 },
  third: { x: -0.5, z: -4.2 },
  fourth: { x: -0.5, z: 0.05 },
  escape: { x: 3.9, z: 0.05 },
};
const PALLET = { x: 5.75, z: 0.05 };
const BALANCE = { x: 8.05, z: 0.05 };

// vertical planes of the train (wheel centres)
const Y = {
  barrelWheel: 2.1,
  centerPinion: 2.1,
  centerWheel: 2.7,
  thirdPinion: 2.7,
  thirdWheel: 3.3,
  fourthPinion: 3.3,
  fourthWheel: 3.9,
  escapePinion: 3.9,
  escapeWheel: 4.5,
  pallet: 4.5,
  balance: 5.2,
  plate: 0,
};

function phaseForPair(
  teethA: number,
  teethB: number,
  phi: number,
  phaseA: number,
): number {
  const twoPi = Math.PI * 2;
  const target = (-(teethA + teethB) * phi - Math.PI * (teethB - 1)) % twoPi;
  const raw = (target - teethA * phaseA) / teethB;
  const period = twoPi / teethB;
  let p = raw % period;
  if (p > Math.PI / teethB) p -= period;
  if (p < -Math.PI / teethB) p += period;
  return p;
}

function gearOutline(teeth: number, rTip: number, rRoot: number): THREE.Shape {
  const s = new THREE.Shape();
  const pitch = (Math.PI * 2) / teeth;
  for (let i = 0; i < teeth; i++) {
    const a = i * pitch;
    const pts: [number, number][] = [
      [a, rRoot],
      [a + pitch * 0.16, rRoot],
      [a + pitch * 0.30, rRoot],
      [a + pitch * 0.38, rTip],
      [a + pitch * 0.50, rTip],
      [a + pitch * 0.62, rTip],
      [a + pitch * 0.70, rRoot],
      [a + pitch * 0.84, rRoot],
    ];
    for (const [ang, r] of pts) {
      const x = Math.cos(ang) * r;
      const y = Math.sin(ang) * r;
      if (i === 0 && ang === a && r === rRoot) s.moveTo(x, y);
      else s.lineTo(x, y);
    }
  }
  s.closePath();
  return s;
}

function circlePath(r: number, cx = 0, cy = 0): THREE.Path {
  const p = new THREE.Path();
  p.absarc(cx, cy, r, 0, Math.PI * 2, true);
  return p;
}

function extrudeFlat(shape: THREE.Shape, depth: number, curveSegments = 24): THREE.BufferGeometry {
  const g = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: false,
    curveSegments,
  });
  g.rotateX(Math.PI / 2); // shape (x,y) -> world (x, z); thickness along -y
  g.translate(0, -depth / 2, 0);
  return g;
}

function makeCanvasTexture(size: number, draw: (ctx: CanvasRenderingContext2D, s: number) => void): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const ctx = c.getContext('2d')!;
  draw(ctx, size);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function perlageTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(512, (ctx, s) => {
    ctx.fillStyle = '#8f9296';
    ctx.fillRect(0, 0, s, s);
    const r = 34;
    const step = r * 1.7;
    let row = 0;
    for (let y = -r; y < s + r; y += step, row++) {
      const off = (row % 2) * step * 0.5;
      for (let x = -r + off; x < s + r; x += step) {
        const g = ctx.createRadialGradient(x, y, 2, x, y, r);
        g.addColorStop(0, 'rgba(255,255,255,0.16)');
        g.addColorStop(0.75, 'rgba(255,255,255,0.03)');
        g.addColorStop(1, 'rgba(0,0,0,0.16)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = 'rgba(0,0,0,0.10)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.arc(x, y, r * 0.72, 0, Math.PI * 2);
        ctx.stroke();
      }
    }
  });
}

function stripesTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(512, (ctx, s) => {
    ctx.fillStyle = '#9a9da1';
    ctx.fillRect(0, 0, s, s);
    ctx.save();
    ctx.translate(s / 2, s / 2);
    ctx.rotate(-Math.PI / 5);
    ctx.translate(-s, -s);
    const w = 74;
    for (let x = -s; x < s * 3; x += w) {
      const g = ctx.createLinearGradient(x, 0, x + w, 0);
      g.addColorStop(0, 'rgba(0,0,0,0.22)');
      g.addColorStop(0.35, 'rgba(255,255,255,0.16)');
      g.addColorStop(0.65, 'rgba(255,255,255,0.05)');
      g.addColorStop(1, 'rgba(0,0,0,0.22)');
      ctx.fillStyle = g;
      ctx.fillRect(x, -s, w, s * 3);
    }
    ctx.restore();
  });
}

function bridgeTexture(withText: boolean, textAt: { x: number; z: number } | null, bbox: { minX: number; maxX: number; minZ: number; maxZ: number }): THREE.CanvasTexture {
  const tex = makeCanvasTexture(1024, (ctx, s) => {
    // base rhodium with geneva stripes
    const g0 = ctx.createLinearGradient(0, 0, s, s);
    g0.addColorStop(0, '#a8abaf');
    g0.addColorStop(0.5, '#8b8e92');
    g0.addColorStop(1, '#9d a0 a4'.replace(' ', ''));
    ctx.fillStyle = g0;
    ctx.fillRect(0, 0, s, s);
    ctx.save();
    ctx.translate(s / 2, s / 2);
    ctx.rotate(-Math.PI / 5.5);
    ctx.translate(-s, -s);
    const w = 90;
    for (let x = -s; x < s * 3; x += w) {
      const g = ctx.createLinearGradient(x, 0, x + w, 0);
      g.addColorStop(0, 'rgba(0,0,0,0.20)');
      g.addColorStop(0.4, 'rgba(255,255,255,0.20)');
      g.addColorStop(0.7, 'rgba(255,255,255,0.04)');
      g.addColorStop(1, 'rgba(0,0,0,0.20)');
      ctx.fillStyle = g;
      ctx.fillRect(x, -s, w, s * 3);
    }
    ctx.restore();
    if (withText && textAt) {
      const { minX, maxX, minZ, maxZ } = bbox;
      const u = ((textAt.x - minX) / (maxX - minX)) * s;
      const v = ((textAt.z - minZ) / (maxZ - minZ)) * s;
      ctx.fillStyle = 'rgba(30,30,34,0.85)';
      ctx.textAlign = 'center';
      ctx.font = '600 34px Georgia, serif';
      ctx.fillText('UNITAS 6497', u, v - 46);
      ctx.font = '600 26px Georgia, serif';
      ctx.fillText('17 JEWELS   SWISS MADE', u, v + 44);
    }
  });
  return tex;
}

function labelSprite(text: string): THREE.Sprite {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 96;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = 'rgba(8,8,10,0.55)';
  ctx.fillRect(0, 0, 512, 96);
  ctx.strokeStyle = 'rgba(255,255,255,0.35)';
  ctx.lineWidth = 3;
  ctx.strokeRect(3, 3, 506, 90);
  ctx.fillStyle = '#f2f2f4';
  ctx.font = '600 40px "Courier New", monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 52);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.SpriteMaterial({ map: tex, depthTest: false, transparent: true });
  const sp = new THREE.Sprite(m);
  sp.scale.set(4.4, 0.82, 1);
  sp.renderOrder = 999;
  return sp;
}

/* ============================================================
   2. RENDERER / SCENE / CAMERA / CONTROLS
   ============================================================ */

function initRendererScene() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  document.body.appendChild(renderer.domElement);
  S.renderer = renderer;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x060608);
  S.scene = scene;

  const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.5, 400);
  camera.position.set(16, 15, 14);
  S.camera = camera;

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(1, 2.2, -0.5);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.minDistance = 6;
  controls.maxDistance = 90;
  controls.maxPolarAngle = Math.PI * 0.52;
  S.controls = controls;

  const pmrem = new THREE.PMREMGenerator(renderer);
  const env = pmrem.fromScene(new RoomEnvironment(), 0.04);
  scene.environment = env.texture;
  pmrem.dispose();

  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bokeh = new BokehPass(scene, camera, { focus: 30, aperture: 0.00018, maxblur: 0.0075 });
  composer.addPass(bokeh);
  composer.addPass(new OutputPass());
  S.composer = composer;
  S.bokeh = bokeh;
}

/* ============================================================
   3. LIGHTS, MATERIALS, SHARED GEOMETRIES
   ============================================================ */

function initLights() {
  const scene = S.scene!;

  const key = new THREE.DirectionalLight(0xfff2e0, 3.2);
  key.position.set(12, 20, 8);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = -18;
  key.shadow.camera.right = 18;
  key.shadow.camera.top = 18;
  key.shadow.camera.bottom = -18;
  key.shadow.camera.near = 2;
  key.shadow.camera.far = 60;
  key.shadow.bias = -0.0004;
  key.shadow.radius = 4;
  scene.add(key);

  const fill = new THREE.DirectionalLight(0xbfd0e8, 0.85);
  fill.position.set(-14, 10, -10);
  scene.add(fill);

  const rim = new THREE.DirectionalLight(0xffffff, 1.6);
  rim.position.set(-4, 8, -18);
  scene.add(rim);

  const spot = new THREE.SpotLight(0xffffff, 60, 80, Math.PI / 6, 0.5, 1.6);
  spot.position.set(6, 18, 10);
  spot.target.position.set(1, 2, -0.5);
  scene.add(spot, spot.target);

  scene.add(new THREE.AmbientLight(0x303038, 0.6));

  const table = new THREE.Mesh(
    new THREE.PlaneGeometry(300, 300),
    new THREE.MeshStandardMaterial({ color: 0x0c0c0f, roughness: 0.9, metalness: 0.1 }),
  );
  table.rotation.x = -Math.PI / 2;
  table.position.y = -1.35;
  table.receiveShadow = true;
  scene.add(table);
}

function initMaterials() {
  const perlage = perlageTexture();
  const stripes = stripesTexture();
  const stripesText = bridgeTexture(true, { x: -0.5, z: -2.2 }, { minX: -8.6, maxX: 3.4, minZ: -7.0, maxZ: 2.6 });
  stripesText.repeat.set(1 / 12, 1 / 9.6);
  stripesText.offset.set(-(-8.6) / 12, -(-7.0) / 9.6);
  const stripesPlain = stripes.clone();
  stripesPlain.needsUpdate = true;

  const M: Record<string, THREE.Material> = {};
  M.steel = new THREE.MeshPhysicalMaterial({ color: 0xd8dce0, metalness: 1.0, roughness: 0.32, envMapIntensity: 1.1 });
  M.polished = new THREE.MeshPhysicalMaterial({ color: 0xf4f6f8, metalness: 1.0, roughness: 0.08, envMapIntensity: 1.3 });
  M.brass = new THREE.MeshPhysicalMaterial({ color: 0xc9a24b, metalness: 1.0, roughness: 0.3, envMapIntensity: 1.1 });
  M.gold = new THREE.MeshPhysicalMaterial({ color: 0xd8b25a, metalness: 1.0, roughness: 0.16, envMapIntensity: 1.2 });
  M.ruby = new THREE.MeshPhysicalMaterial({
    color: 0xd01030, metalness: 0.0, roughness: 0.05,
    transmission: 0.55, thickness: 0.6, ior: 1.76,
    clearcoat: 1.0, clearcoatRoughness: 0.05,
    attenuationColor: new THREE.Color(0x8f0018), attenuationDistance: 0.8,
    envMapIntensity: 1.4,
  });
  M.blued = new THREE.MeshPhysicalMaterial({ color: 0x1c3f9e, metalness: 1.0, roughness: 0.18, envMapIntensity: 1.25 });
  M.hairspring = new THREE.MeshPhysicalMaterial({ color: 0x2a4fd0, metalness: 0.95, roughness: 0.28, envMapIntensity: 1.2 });
  M.plate = new THREE.MeshPhysicalMaterial({
    color: 0xffffff, map: perlage, metalness: 0.92, roughness: 0.42, envMapIntensity: 1.0,
  });
  M.plateSide = new THREE.MeshPhysicalMaterial({ color: 0x9ea2a6, metalness: 0.95, roughness: 0.35 });
  M.bridge = new THREE.MeshPhysicalMaterial({
    color: 0xffffff, map: stripesPlain, metalness: 0.92, roughness: 0.34, envMapIntensity: 1.1,
  });
  M.bridgeText = new THREE.MeshPhysicalMaterial({
    color: 0xffffff, map: stripesText, metalness: 0.92, roughness: 0.34, envMapIntensity: 1.1,
  });
  M.bridgeSide = new THREE.MeshPhysicalMaterial({ color: 0xf0f2f4, metalness: 1.0, roughness: 0.1, envMapIntensity: 1.3 });
  M.dark = new THREE.MeshStandardMaterial({ color: 0x3a3d42, metalness: 0.9, roughness: 0.5 });
  M.spring = new THREE.MeshPhysicalMaterial({ color: 0x7a6a3a, metalness: 1.0, roughness: 0.45 });
  M.hand = new THREE.MeshPhysicalMaterial({ color: 0x27408f, metalness: 1.0, roughness: 0.15, envMapIntensity: 1.3 });
  S.mats = M;

  const G: Record<string, THREE.BufferGeometry> = {};
  G.jewelChaton = new THREE.CylinderGeometry(0.34, 0.38, 0.16, 24);
  G.jewelRuby = new THREE.CylinderGeometry(0.16, 0.16, 0.22, 16);
  G.screwHead = new THREE.CylinderGeometry(0.42, 0.46, 0.26, 20);
  G.screwSlot = new THREE.BoxGeometry(0.62, 0.06, 0.12);
  G.screwShaft = new THREE.CylinderGeometry(0.14, 0.14, 0.7, 10);
  G.pillar = new THREE.CylinderGeometry(0.55, 0.65, 1, 16);
  S.geo = G;
}

/* ============================================================
   4. GENERATION & ASSEMBLY
   ============================================================ */

function registerPart(obj: THREE.Object3D, name: string, opts?: { dir?: THREE.Vector3; dist?: number; shadow?: boolean }): void {
  obj.name = name;
  S.parts.push(obj);
  if (opts?.shadow !== false) {
    obj.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
      }
    });
  }
  const dir = opts?.dir
    ? opts.dir.clone().normalize()
    : S.tmpV.copy(obj.position).sub(S.center).normalize();
  const dist = opts?.dist ?? (4.5 + obj.position.distanceTo(S.center) * 0.55);
  S.explodables.push({ obj, base: obj.position.clone(), dir, dist });
}

function addJewel(parent: THREE.Object3D, x: number, y: number, z: number, name: string, flat = false): void {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  const chaton = new THREE.Mesh(S.geo!.jewelChaton, S.mats!.gold);
  const ruby = new THREE.Mesh(S.geo!.jewelRuby, S.mats!.ruby);
  ruby.position.y = flat ? -0.02 : 0.06;
  if (flat) ruby.scale.set(0.8, 0.55, 0.8);
  g.add(chaton, ruby);
  registerPart(g, name);
  parent.add(g);
}

function addScrew(parent: THREE.Object3D, x: number, y: number, z: number, name: string, rotY = 0): void {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  g.rotation.y = rotY;
  const head = new THREE.Mesh(S.geo!.screwHead, S.mats!.blued);
  const slot = new THREE.Mesh(S.geo!.screwSlot, S.mats!.dark);
  slot.position.y = 0.12;
  const shaft = new THREE.Mesh(S.geo!.screwShaft, S.mats!.blued);
  shaft.position.y = -0.5;
  g.add(head, slot, shaft);
  registerPart(g, name);
  parent.add(g);
}

function makeWheel(
  name: string,
  teeth: number,
  spokes: number,
  thickness: number,
  hubR: number,
  mat: THREE.Material,
): THREE.Group {
  const g = new THREE.Group();
  const rP = rOf(teeth);
  const rTip = rP + MOD * 0.85;
  const rRoot = rP - MOD * 1.05;
  const shape = gearOutline(teeth, rTip, rRoot);
  const rInner = Math.max(rRoot - 0.85, rP * 0.45);
  shape.holes.push(circlePath(hubR));
  for (let i = 0; i < spokes; i++) {
    const a0 = (i / spokes) * Math.PI * 2 + (Math.PI * 2 / spokes) * 0.22;
    const a1 = ((i + 1) / spokes) * Math.PI * 2 - (Math.PI * 2 / spokes) * 0.22;
    const hole = new THREE.Path();
    hole.absarc(0, 0, rInner, a0, a1, false);
    hole.lineTo(Math.cos(a1) * hubR, Math.sin(a1) * hubR);
    hole.absarc(0, 0, hubR, a1, a0, true);
    hole.closePath();
    shape.holes.push(hole);
  }
  const ring = new THREE.Mesh(extrudeFlat(shape, thickness), mat);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(hubR, hubR, thickness * 1.25, 20), mat);
  hub.position.y = 0;
  const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, thickness * 2.6, 10), S.mats!.polished);
  g.add(ring, hub, arbor);
  registerPart(g, name);
  return g;
}

function makePinion(name: string, leaves: number, thickness: number): THREE.Group {
  const g = new THREE.Group();
  const r = rOf(leaves);
  const shape = gearOutline(leaves, r + MOD * 0.7, Math.max(r - MOD * 0.5, r * 0.55));
  shape.holes.push(circlePath(0.1));
  const mesh = new THREE.Mesh(extrudeFlat(shape, thickness), S.mats!.polished);
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.7, r * 0.7, thickness * 0.5, 14), S.mats!.steel);
  collar.position.y = -thickness * 0.75;
  g.add(mesh, collar);
  registerPart(g, name);
  return g;
}

function spiralTube(r0: number, r1: number, turns: number, tubeR: number, y: number, mat: THREE.Material): THREE.Mesh {
  const pts: THREE.Vector3[] = [];
  const n = 220;
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const a = t * turns * Math.PI * 2;
    const r = r0 + (r1 - r0) * t;
    pts.push(new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.TubeGeometry(curve, 300, tubeR, 5, false);
  const mesh = new THREE.Mesh(geo, mat);
  return mesh;
}

function buildMovement() {
  const scene = S.scene!;
  const M = S.mats!;

  /* ---- main plate (perlage) ---- */
  const plateShape = new THREE.Shape();
  plateShape.moveTo(-11.5, -7.6);
  plateShape.lineTo(13.5, -7.6);
  plateShape.quadraticCurveTo(14.6, -7.6, 14.6, -6.6);
  plateShape.lineTo(14.6, 6.2);
  plateShape.quadraticCurveTo(14.6, 7.4, 13.2, 7.4);
  plateShape.lineTo(-10.2, 7.4);
  plateShape.quadraticCurveTo(-11.8, 7.4, -11.8, 5.8);
  plateShape.lineTo(-11.8, -6.2);
  plateShape.quadraticCurveTo(-11.8, -7.6, -11.5, -7.6);
  const plateGeo = new THREE.ExtrudeGeometry(plateShape, { depth: 1.1, bevelEnabled: false, curveSegments: 12 });
  plateGeo.rotateX(Math.PI / 2);
  plateGeo.translate(0, -1.1, 0);
  const plate = new THREE.Mesh(plateGeo, [M.plate, M.plateSide]);
  plate.position.set(0, 0, 0);
  registerPart(plate, 'main_plate');
  scene.add(plate);

  /* ---- barrel: drum, teeth, mainspring, arbor, ratchet, click ---- */
  const barrel = new THREE.Group();
  barrel.position.set(POS.barrel.x, 0, POS.barrel.z);
  const bR = rOf(TEETH.barrel);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(bR, bR, 1.0, 64), M.steel);
  drum.position.y = Y.barrelWheel;
  const drumTop = new THREE.Mesh(new THREE.CylinderGeometry(bR, bR, 0.18, 64), M.steel);
  drumTop.position.y = Y.barrelWheel + 0.58;
  const teethShape = gearOutline(TEETH.barrel, bR + MOD * 0.85, bR - MOD * 1.05);
  const teethRing = new THREE.Mesh(extrudeFlat(teethShape, 1.0), M.steel);
  teethRing.position.y = Y.barrelWheel;
  const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 4.6, 14), M.polished);
  arbor.position.y = 2.4;
  const spring = spiralTube(0.5, bR - 0.5, 5.5, 0.09, Y.barrelWheel, M.spring);
  const ratchetShape = gearOutline(26, 2.35, 2.05);
  ratchetShape.holes.push(circlePath(0.5));
  const ratchet = new THREE.Mesh(extrudeFlat(ratchetShape, 0.35), M.polished);
  ratchet.position.y = 3.15;
  const ratchetHub = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.5, 16), M.polished);
  ratchetHub.position.y = 3.15;
  barrel.add(drum, drumTop, teethRing, arbor, spring, ratchet, ratchetHub);
  scene.add(barrel);
  registerPart(barrel, 'mainspring_barrel');
  registerPart(spring, 'mainspring', { dir: new THREE.Vector3(0, 1, 0), dist: 9 });
  registerPart(arbor, 'arbor', { dir: new THREE.Vector3(0.2, 1, 0.1), dist: 8 });
  registerPart(ratchet, 'ratchet_wheel', { dir: new THREE.Vector3(0.3, 1, 0.2), dist: 7 });
  scene.remove(barrel); // parts registered at world level for explode; re-add below
  barrel.position.set(POS.barrel.x, 0, POS.barrel.z);
  scene.add(barrel);

  // NOTE: barrel children were registered with world=local coords; fix bases:
  for (const p of S.explodables) {
    if (p.obj.parent === barrel && p.obj !== barrel) {
      p.base.copy(p.obj.position);
      p.obj.updateWorldMatrix(true, false);
      const wp = new THREE.Vector3();
      p.obj.getWorldPosition(wp);
      p.base.copy(wp);
    }
  }

  /* ---- click & click spring (on barrel bridge) ---- */
  const click = new THREE.Group();
  const clickArm = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.28, 0.7), M.blued);
  clickArm.position.set(1.1, 0, 0);
  const clickTip = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.34, 0.5), M.blued);
  clickTip.position.set(2.3, 0.05, 0);
  clickTip.rotation.z = 0.35;
  const clickPivot = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.5, 12), M.steel);
  click.add(clickArm, clickTip, clickPivot);
  click.position.set(POS.barrel.x + 2.2, 3.45, POS.barrel.z + 2.6);
  click.rotation.y = -0.7;
  registerPart(click, 'click');
  scene.add(click);
  addJewel(click, 0, 0.35, 0, 'jewel_12');

  const clickSpring = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.09, 8, 20, Math.PI * 1.2), M.blued);
  clickSpring.rotation.x = Math.PI / 2;
  clickSpring.rotation.z = 0.6;
  clickSpring.position.set(POS.barrel.x + 1.2, 3.4, POS.barrel.z + 3.3);
  registerPart(clickSpring, 'click_spring');
  scene.add(clickSpring);

  /* ---- centre wheel group ---- */
  const centerG = new THREE.Group();
  centerG.position.set(POS.center.x, 0, POS.center.z);
  const centerWheel = makeWheel('center_wheel', TEETH.center, 5, 0.9, 0.55, M.steel);
  centerWheel.position.y = Y.centerWheel;
  const centerPinion = makePinion('center_pinion', PINION.center, 0.8);
  centerPinion.position.y = Y.centerPinion;
  const centerArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 5.6, 12), M.polished);
  centerArbor.position.y = 2.9;
  // motion works: minute wheel under centre wheel
  const minShape = gearOutline(36, rOf(36) + MOD * 0.8, rOf(36) - MOD * 1.0);
  minShape.holes.push(circlePath(0.4));
  const minuteWheel = new THREE.Mesh(extrudeFlat(minShape, 0.4), M.steel);
  minuteWheel.position.y = 1.25;
  const minHub = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.55, 14), M.steel);
  minHub.position.y = 1.25;
  // hour wheel + cannon pinion + hour hand (own coaxial group)
  const hourG = new THREE.Group();
  hourG.position.set(POS.center.x, 0, POS.center.z);
  const cannon = makePinion('cannon_pinion', 3, 0.5);
  cannon.position.y = 1.25;
  const hourShape = gearOutline(48, 2.2, 1.95);
  hourShape.holes.push(circlePath(0.35));
  const hourWheel = new THREE.Mesh(extrudeFlat(hourShape, 0.5), M.steel);
  hourWheel.position.y = 0.8;
  const hourHub = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.7, 14), M.steel);
  hourHub.position.y = 0.8;
  const hourArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 4.4, 10), M.polished);
  hourArbor.position.y = 2.4;
  const hourHand = makeHand('hour_hand', 3.1, 0.55, 0.16);
  hourHand.position.y = 4.35;
  hourG.add(cannon, hourWheel, hourHub, hourArbor, hourHand);
  scene.add(hourG);
  registerPart(hourG, 'hour_wheel');

  // minute hand on centre arbor
  const minuteHand = makeHand('minute_hand', 4.6, 0.7, 0.18);
  minuteHand.position.y = 5.0;
  centerG.add(centerWheel, centerPinion, centerArbor, minuteWheel, minHub, minuteHand);
  scene.add(centerG);
  registerPart(centerG, 'center_wheel');
  // register sub-parts individually for explode (they are children of centre group)
  registerPart(centerPinion, 'center_pinion_part', { dir: new THREE.Vector3(0.1, 1, 0.1), dist: 6 });
  scene.remove(centerPinion);
  centerG.add(centerPinion);

  /* ---- third wheel ---- */
  const thirdG = new THREE.Group();
  thirdG.position.set(POS.third.x, 0, POS.third.z);
  const thirdWheel = makeWheel('third_wheel', TEETH.third, 4, 0.8, 0.5, M.steel);
  thirdWheel.position.y = Y.thirdWheel;
  const thirdPinion = makePinion('third_pinion', PINION.third, 0.75);
  thirdPinion.position.y = Y.thirdPinion;
  const thirdArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 4.4, 12), M.polished);
  thirdArbor.position.y = 2.2;
  thirdG.add(thirdWheel, thirdPinion, thirdArbor);
  scene.add(thirdG);
  registerPart(thirdG, 'third_wheel');

  /* ---- fourth wheel + seconds hand ---- */
  const fourthG = new THREE.Group();
  fourthG.position.set(POS.fourth.x, 0, POS.fourth.z);
  const fourthWheel = makeWheel('fourth_wheel', TEETH.fourth, 4, 0.8, 0.5, M.steel);
  fourthWheel.position.y = Y.fourthWheel;
  const fourthPinion = makePinion('fourth_pinion', PINION.fourth, 0.75);
  fourthPinion.position.y = Y.fourthPinion;
  const fourthArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 4.6, 12), M.polished);
  fourthArbor.position.y = 2.4;
  const secondsHand = makeHand('seconds_hand', 3.3, 0.16, 0.1);
  secondsHand.position.y = 4.45;
  fourthG.add(fourthWheel, fourthPinion, fourthArbor, secondsHand);
  scene.add(fourthG);
  registerPart(fourthG, 'fourth_wheel');

  /* ---- escape wheel ---- */
  const escapeG = new THREE.Group();
  escapeG.position.set(POS.escape.x, 0, POS.escape.z);
  const escShape = gearOutline(TEETH.escape, rOf(TEETH.escape) + MOD, rOf(TEETH.escape) - MOD * 1.2);
  escShape.holes.push(circlePath(0.28));
  const escapeWheel = new THREE.Mesh(extrudeFlat(escShape, 0.28), M.polished);
  escapeWheel.position.y = Y.escapeWheel;
  const escRim = new THREE.Mesh(new THREE.TorusGeometry(rOf(TEETH.escape) - 0.15, 0.09, 8, 32), M.polished);
  escRim.rotation.x = Math.PI / 2;
  escRim.position.y = Y.escapeWheel;
  const escapePinion = makePinion('escape_pinion', PINION.escape, 0.7);
  escapePinion.position.y = Y.escapePinion;
  const escapeArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 4.8, 10), M.polished);
  escapeArbor.position.y = 2.6;
  escapeG.add(escapeWheel, escRim, escapePinion, escapeArbor);
  scene.add(escapeG);
  registerPart(escapeG, 'escape_wheel');

  /* ---- pallet fork ---- */
  const pallet = new THREE.Group();
  pallet.position.set(PALLET.x, 0, PALLET.z);
  const forkBody = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.22, 0.55), M.steel);
  forkBody.position.set(-0.7, Y.pallet, 0);
  const armA = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.18, 0.3), M.steel);
  armA.position.set(-1.55, Y.pallet, 0.42);
  armA.rotation.y = 0.5;
  const armB = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.18, 0.3), M.steel);
  armB.position.set(-1.55, Y.pallet, -0.42);
  armB.rotation.y = -0.5;
  const pivotPin = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 1.0, 10), M.polished);
  pivotPin.position.y = Y.pallet;
  const tail = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.16, 0.34), M.steel);
  tail.position.set(0.85, Y.pallet, 0);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.3, 0.12), M.steel);
  slot.position.set(1.55, Y.pallet, 0);
  pallet.add(forkBody, armA, armB, pivotPin, tail, slot);
  // pallet stones (rubies)
  const stoneGeo = new THREE.BoxGeometry(0.34, 0.2, 0.18);
  const stoneA = new THREE.Mesh(stoneGeo, M.ruby);
  stoneA.position.set(-2.05, Y.pallet, 0.78);
  stoneA.rotation.y = 0.5;
  const stoneB = new THREE.Mesh(stoneGeo, M.ruby);
  stoneB.position.set(-2.05, Y.pallet, -0.78);
  stoneB.rotation.y = -0.5;
  pallet.add(stoneA, stoneB);
  scene.add(pallet);
  registerPart(pallet, 'pallet_fork');
  addJewel(pallet, 0, Y.pallet + 0.35, 0, 'jewel_7');
  registerPart(stoneA, 'jewel_8', { dir: new THREE.Vector3(0, 1, 0.3), dist: 6 });
  scene.remove(stoneA);
  pallet.add(stoneA);
  registerPart(stoneB, 'jewel_9', { dir: new THREE.Vector3(0, 1, -0.3), dist: 6 });
  scene.remove(stoneB);
  pallet.add(stoneB);

  /* ---- balance: wheel, screws, staff, roller, hairspring, collet ---- */
  const balance = new THREE.Group();
  balance.position.set(BALANCE.x, 0, BALANCE.z);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(2.25, 0.3, 14, 56), M.steel);
  rim.rotation.x = Math.PI / 2;
  rim.scale.y = 0.75;
  rim.position.y = Y.balance;
  const balanceInner = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.18, 32), M.steel);
  balanceInner.position.y = Y.balance;
  const staff = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 2.6, 10), M.polished);
  staff.position.y = Y.balance + 0.4;
  const roller = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.3, 18), M.steel);
  roller.position.y = Y.balance - 0.75;
  const rollerJewel = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.2, 0.26), M.ruby);
  rollerJewel.position.set(0, Y.balance - 0.55, 0.5);
  const collet = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.3, 12), M.blued);
  collet.position.y = Y.balance + 1.35;
  balance.add(rim, balanceInner, staff, roller, rollerJewel, collet);
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
    const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.34, 10), i % 2 ? M.gold : M.polished);
    screw.position.set(Math.cos(a) * 2.25, Y.balance, Math.sin(a) * 2.25);
    screw.rotation.z = Math.PI / 2;
    screw.rotation.y = -a;
    balance.add(screw);
  }
  scene.add(balance);
  registerPart(balance, 'balance_wheel');
  const hairspring = spiralTube(0.35, 1.85, 6.5, 0.045, Y.balance + 1.35, M.hairspring);
  hairspring.name = 'hairspring';
  S.parts.push(hairspring);
  registerPart(hairspring, 'hairspring', { dir: new THREE.Vector3(0, 1, 0), dist: 7 });
  balance.add(hairspring);
  addJewel(balance, 0, Y.balance + 1.75, 0, 'jewel_10');
  addJewel(balance, 0, Y.balance - 1.05, 0, 'jewel_11');

  /* ---- crown, stem, setting lever ---- */
  const crownG = new THREE.Group();
  const crown = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.9, 24), M.polished);
  crown.rotation.z = Math.PI / 2;
  crown.position.set(14.6, 1.6, 0.05);
  const crownRing = new THREE.Mesh(new THREE.TorusGeometry(1.15, 0.12, 8, 24), M.polished);
  crownRing.rotation.y = Math.PI / 2;
  crownRing.position.set(14.15, 1.6, 0.05);
  crownG.add(crown, crownRing);
  scene.add(crownG);
  registerPart(crownG, 'crown');

  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 5.5, 10), M.polished);
  stem.rotation.z = Math.PI / 2;
  stem.position.set(12.2, 1.6, 0.05);
  scene.add(stem);
  registerPart(stem, 'stem');
  addJewel(stem, 0, 0, 0, 'jewel_13');
  scene.remove(stem.children[0] as THREE.Object3D);

  const settingLever = new THREE.Group();
  const leverBody = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.24, 0.8), M.steel);
  leverBody.position.set(0, 0, 0);
  const leverHub = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.5, 14), M.steel);
  settingLever.add(leverBody, leverHub);
  settingLever.position.set(12.6, 1.1, 2.2);
  settingLever.rotation.y = 0.5;
  scene.add(settingLever);
  registerPart(settingLever, 'setting_lever');
  addJewel(settingLever, 0, 0.4, 0, 'jewel_14');

  /* ---- bridges ---- */
  const barrelBridgeShape = new THREE.Shape();
  barrelBridgeShape.moveTo(-9.6, 3.4);
  barrelBridgeShape.quadraticCurveTo(-10.2, 0, -9.2, -3.2);
  barrelBridgeShape.quadraticCurveTo(-7.5, -4.4, -4.5, -4.2);
  barrelBridgeShape.quadraticCurveTo(-1.5, -4.0, -0.9, -1.5);
  barrelBridgeShape.quadraticCurveTo(-0.7, 1.2, -2.2, 3.0);
  barrelBridgeShape.quadraticCurveTo(-5.5, 4.4, -9.6, 3.4);
  barrelBridgeShape.holes.push(circlePath(0.42, POS.barrel.x, POS.barrel.z));
  barrelBridgeShape.holes.push(circlePath(0.34, -8.6, -2.4));
  const barrelBridgeGeo = new THREE.ExtrudeGeometry(barrelBridgeShape, {
    depth: 0.55, bevelEnabled: true, bevelThickness: 0.22, bevelSize: 0.22, bevelSegments: 3, curveSegments: 24,
  });
  barrelBridgeGeo.rotateX(Math.PI / 2);
  const barrelBridge = new THREE.Mesh(barrelBridgeGeo, [M.bridge, M.bridgeSide]);
  barrelBridge.position.y = 3.95;
  registerPart(barrelBridge, 'barrel_bridge');
  scene.add(barrelBridge);
  addScrew(barrelBridge, -8.6, 0.5, -2.4, 'screw_1', 0.4);
  addScrew(barrelBridge, -2.2, 0.5, 2.4, 'screw_2', 1.2);
  addJewel(barrelBridge, POS.barrel.x, -0.45, POS.barrel.z, 'jewel_1');

  const trainShape = new THREE.Shape();
  trainShape.moveTo(-8.4, 2.4);
  trainShape.quadraticCurveTo(-8.8, -1.5, -7.2, -5.2);
  trainShape.quadraticCurveTo(-4.5, -7.0, -0.5, -6.8);
  trainShape.quadraticCurveTo(2.6, -6.6, 3.2, -4.2);
  trainShape.quadraticCurveTo(3.6, -1.8, 2.6, 0.6);
  trainShape.quadraticCurveTo(1.8, 2.4, 0.2, 2.6);
  trainShape.quadraticCurveTo(-3.5, 3.0, -8.4, 2.4);
  trainShape.holes.push(circlePath(0.36, POS.center.x, POS.center.z));
  trainShape.holes.push(circlePath(0.32, POS.third.x, POS.third.z));
  trainShape.holes.push(circlePath(0.32, POS.fourth.x, POS.fourth.z));
  const trainGeo = new THREE.ExtrudeGeometry(trainShape, {
    depth: 0.55, bevelEnabled: true, bevelThickness: 0.22, bevelSize: 0.22, bevelSegments: 3, curveSegments: 24,
  });
  trainGeo.rotateX(Math.PI / 2);
  const trainBridge = new THREE.Mesh(trainGeo, [M.bridgeText, M.bridgeSide]);
  trainBridge.position.y = 4.15;
  registerPart(trainBridge, 'train_bridge');
  scene.add(trainBridge);
  addScrew(trainBridge, -7.6, 0.5, 1.4, 'screw_3', 2.1);
  addScrew(trainBridge, 2.2, 0.5, -4.6, 'screw_4', 0.9);
  addJewel(trainBridge, POS.center.x, -0.45, POS.center.z, 'jewel_2');
  addJewel(trainBridge, POS.third.x, -0.45, POS.third.z, 'jewel_3');
  addJewel(trainBridge, POS.fourth.x, -0.45, POS.fourth.z, 'jewel_4');

  const cockShape = new THREE.Shape();
  cockShape.moveTo(5.6, 3.4);
  cockShape.quadraticCurveTo(5.0, 0.05, 6.4, -2.6);
  cockShape.quadraticCurveTo(8.2, -4.2, 10.6, -3.2);
  cockShape.quadraticCurveTo(12.2, -1.6, 11.4, 0.6);
  cockShape.quadraticCurveTo(10.6, 2.6, 8.8, 3.6);
  cockShape.quadraticCurveTo(7.0, 4.4, 5.6, 3.4);
  cockShape.holes.push(circlePath(0.36, BALANCE.x, BALANCE.z));
  cockShape.holes.push(circlePath(0.2, 10.4, 2.2));
  const cockGeo = new THREE.ExtrudeGeometry(cockShape, {
    depth: 0.5, bevelEnabled: true, bevelThickness: 0.2, bevelSize: 0.2, bevelSegments: 3, curveSegments: 24,
  });
  cockGeo.rotateX(Math.PI / 2);
  const cock = new THREE.Mesh(cockGeo, [M.bridge, M.bridgeSide]);
  cock.position.y = 6.35;
  registerPart(cock, 'balance_cock');
  scene.add(cock);
  addJewel(cock, BALANCE.x, -0.42, BALANCE.z, 'jewel_10b' === 'x' ? '' : 'jewel_10x');
  // (jewel_10 already placed on balance; add lower pivot jewel for the cock)
  addJewel(cock, BALANCE.x, -0.42, BALANCE.z, 'jewel_10c');

  /* ---- lower pivots & remaining jewels (in the plate) ---- */
  addJewel(scene, POS.barrel.x, 0.25, POS.barrel.z, 'jewel_15');
  addJewel(scene, POS.center.x, 0.25, POS.center.z, 'jewel_16');
  addJewel(scene, POS.third.x, 0.25, POS.third.z, 'jewel_17');
  addJewel(scene, POS.escape.x, 0.25, POS.escape.z, 'jewel_5b');

  /* ---- pillars ---- */
  const pillarPositions: [number, number, number, number][] = [
    [-8.6, -2.4, 3.95, 'pillar_1'],
    [-2.2, 2.4, 3.95, 'pillar_2'],
    [-7.6, 1.4, 4.15, 'pillar_3'],
    [2.2, -4.6, 4.15, 'pillar_4'],
    [10.4, 2.2, 6.35, 'pillar_5'],
    [-10.5, -5.5, 3.0, 'pillar_6'],
  ];
  for (const [px, pz, top, name] of pillarPositions) {
    const h = top + 0.4;
    const p = new THREE.Mesh(S.geo!.pillar, M.bridge);
    p.scale.y = h;
    p.position.set(px, top - h / 2 + 0.4, pz);
    registerPart(p, name);
    scene.add(p);
  }

  /* ---- escape wheel jewel ---- */
  addJewel(scene, POS.escape.x, 0.25, POS.escape.z, 'jewel_5x');

  /* ---- labels ---- */
  const labelData: [string, number, number, number][] = [
    ['BARREL', POS.barrel.x, 5.6, POS.barrel.z],
    ['CENTRE WHEEL', POS.center.x, 5.6, POS.center.z],
    ['THIRD WHEEL', POS.third.x, 5.6, POS.third.z],
    ['FOURTH WHEEL', POS.fourth.x, 6.4, POS.fourth.z],
    ['ESCAPE WHEEL', POS.escape.x, 6.4, POS.escape.z],
    ['PALLET FORK', PALLET.x, 6.2, PALLET.z],
    ['BALANCE', BALANCE.x, 8.2, BALANCE.z],
    ['HAIRSPRING', BALANCE.x - 1.6, 7.6, BALANCE.z + 1.2],
    ['CROWN', 14.6, 4.2, 0.05],
    ['TRAIN BRIDGE', -3.4, 6.6, -2.2],
    ['BALANCE COCK', BALANCE.x + 1.8, 8.4, BALANCE.z - 1.6],
    ['RATWHEEL & CLICK', POS.barrel.x + 3.4, 5.4, POS.barrel.z + 2.8],
  ];
  for (const [text, x, y, z] of labelData) {
    const sp = labelSprite(text);
    sp.position.set(x, y, z);
    scene.add(sp);
  }

  /* ---- rotation registry (state angle -> object) ---- */
  S.rotators = [
    { obj: barrel, key: 'barrel', phase: 0 },
    { obj: centerG, key: 'center', phase: 0 },
    { obj: thirdG, key: 'third', phase: 0 },
    { obj: fourthG, key: 'fourth', phase: 0 },
    { obj: escapeG, key: 'escape', phase: 0 },
    { obj: pallet, key: 'pallet', phase: 0 },
    { obj: balance, key: 'balance', phase: 0 },
    { obj: hourG, key: 'hour', phase: 0 },
  ];

  computePhases();
}

function makeHand(name: string, length: number, width: number, thick: number): THREE.Group {
  const g = new THREE.Group();
  const s = new THREE.Shape();
  s.moveTo(-width * 0.5, -length * 0.25);
  s.quadraticCurveTo(-width * 0.55, length * 0.1, -width * 0.18, length * 0.55);
  s.lineTo(0, length);
  s.lineTo(width * 0.18, length * 0.55);
  s.quadraticCurveTo(width * 0.55, length * 0.1, width * 0.5, -length * 0.25);
  s.quadraticCurveTo(0, -length * 0.38, -width * 0.5, -length * 0.25);
  const geo = new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 1 });
  geo.rotateX(Math.PI / 2);
  geo.translate(0, thick / 2, 0);
  const mesh = new THREE.Mesh(geo, S.mats!.hand);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.5, 8), S.mats!.hand);
  stem.position.y = 0.1;
  g.add(mesh, stem);
  registerPart(g, name);
  return g;
}

function computePhases(): void {
  // mesh: barrel -> centre pinion
  const phiBC = Math.atan2(POS.center.z - POS.barrel.z, POS.center.x - POS.barrel.x);
  const phCenter = phaseForPair(TEETH.barrel, PINION.center, phiBC, 0);
  const phiCT = Math.atan2(POS.third.z - POS.center.z, POS.third.x - POS.center.x);
  const phThird = phaseForPair(TEETH.center, PINION.third, phiCT, phCenter);
  const phiTF = Math.atan2(POS.fourth.z - POS.third.z, POS.fourth.x - POS.third.x);
  const phFourth = phaseForPair(TEETH.third, PINION.fourth, phiTF, phThird);
  const phiFE = Math.atan2(POS.escape.z - POS.fourth.z, POS.escape.x - POS.fourth.x);
  const phEscape = phaseForPair(TEETH.fourth, PINION.escape, phiFE, phFourth);
  // write phases into rotators
  const map: Record<string, number> = {
    barrel: 0, center: phCenter, third: phThird, fourth: phFourth, escape: phEscape,
    pallet: 0, balance: 0, hour: 0,
  };
  for (const r of S.rotators) r.phase = map[r.key] ?? 0;
}

/* ============================================================
   5. SIMULATION & ANIMATION
   ============================================================ */

function state(): Record<string, number> {
  const t = (S.watch as any).t;
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (2 * Math.PI / 30);
  const fourth = 2 * Math.PI * tau / 60;
  const third = -fourth * PINION.fourth / TEETH.third;
  const center = 2 * Math.PI * tau / 3600;
  const barrel = -center * PINION.center / TEETH.barrel;
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

function applyState(a: Record<string, number>): void {
  for (const r of S.rotators) {
    r.obj.rotation.y = (a as any)[r.key] + r.phase;
  }
  // hairspring breathing with the balance
  const breathe = 1 + 0.045 * Math.sin(2 * Math.PI * 2.5 * a.t);
  for (const p of S.parts) {
    if (p.name === 'hairspring') {
      p.scale.x = breathe;
      p.scale.z = breathe;
    }
  }
}

function reset(): void {
  (S.watch as any).t = 0;
  applyState(state());
}

function step(dt: number): void {
  (S.watch as any).t += dt;
}

function explode(f: number): void {
  S.exploded = f;
  for (const p of S.explodables) {
    p.obj.position.copy(p.base).addScaledVector(p.dir, p.dist * f);
  }
}

function animateExplode(dt: number): void {
  if (Math.abs(S.explodeTarget - S.exploded) < 0.001) {
    S.exploded = S.explodeTarget;
    return;
  }
  const dir = Math.sign(S.explodeTarget - S.exploded);
  S.exploded += dir * Math.min(Math.abs(S.explodeTarget - S.exploded), dt * 1.4);
  explode(S.exploded);
}

/* ============================================================
   6. INTERACTION (keys, buttons, resize)
   ============================================================ */

function initInteraction(): void {
  const ui = document.createElement('div');
  ui.style.cssText = 'position:fixed;top:10px;left:10px;z-index:10;color:#ccc;font:12px/1.6 monospace;background:rgba(10,10,12,0.55);padding:10px 12px;border-radius:8px;border:1px solid #333;';
  ui.innerHTML =
    'ETA/Unitas 6497-1 — working model<br>' +
    'drag: orbit · wheel: zoom<br>' +
    '<b>E</b> explode/assemble · <b>Space</b> pause · <b>B</b> depth of field';
  document.body.appendChild(ui);

  const btnRow = document.createElement('div');
  btnRow.style.cssText = 'position:fixed;top:10px;right:10px;z-index:10;display:flex;gap:8px;';
  const bExplode = document.createElement('button');
  bExplode.textContent = 'Explode / Assemble (E)';
  bExplode.style.cssText = 'padding:8px 14px;background:#1c1e24;color:#eee;border:1px solid #444;border-radius:6px;cursor:pointer;font:13px monospace;';
  const bPause = document.createElement('button');
  bPause.textContent = 'Pause (Space)';
  bPause.style.cssText = 'padding:8px 14px;background:#1c1e24;color:#eee;border:1px solid #444;border-radius:6px;cursor:pointer;font:13px monospace;';
  btnRow.appendChild(bExplode);
  btnRow.appendChild(bPause);
  document.body.appendChild(btnRow);

  bExplode.addEventListener('click', () => {
    S.explodeTarget = S.explodeTarget > 0.5 ? 0 : 1;
  });
  bPause.addEventListener('click', () => {
    S.paused = !S.paused;
    bPause.textContent = S.paused ? 'Resume (Space)' : 'Pause (Space)';
  });

  window.addEventListener('keydown', (e: KeyboardEvent) => {
    if (e.code === 'KeyE') {
      S.explodeTarget = S.explodeTarget > 0.5 ? 0 : 1;
    } else if (e.code === 'Space') {
      e.preventDefault();
      S.paused = !S.paused;
      bPause.textContent = S.paused ? 'Resume (Space)' : 'Pause (Space)';
    } else if (e.code === 'KeyB') {
      S.dof = !S.dof;
    }
  });

  window.addEventListener('resize', () => {
    const w = window.innerWidth;
    const h = window.innerHeight;
    S.camera!.aspect = w / h;
    S.camera!.updateProjectionMatrix();
    S.renderer!.setSize(w, h);
    S.composer!.setSize(w, h);
  });
}

/* ============================================================
   7. MAIN LOOP & BOOTSTRAP
   ============================================================ */

function tick(): void {
  const delta = Math.min(S.clock.getDelta(), 0.1);
  if (!S.paused) {
    step(Math.min(delta, 1 / 30));
  }
  animateExplode(delta);
  applyState(state());
  if (S.bokeh) {
    S.bokeh.enabled = S.dof;
    const uniforms = (S.bokeh as unknown as { uniforms: Record<string, { value: number }> }).uniforms;
    if (uniforms && uniforms['focus']) {
      uniforms['focus'].value = S.camera!.position.distanceTo(S.controls!.target);
    }
  }
  S.controls!.update();
  S.composer!.render();
}

function main(): void {
  initRendererScene();
  initLights();
  initMaterials();
  buildMovement();
  initInteraction();

  const watch: Record<string, unknown> = {
    t: 0,
    parts: S.parts,
    reset,
    step,
    state,
    explode,
    paused: false,
  };
  S.watch = watch;
  (watch as any).paused = () => false;
  // expose as plain object with getter-free semantics: keep `paused` a boolean field
  // (the loop reads S.paused directly; keep both in sync)
  Object.defineProperty(watch, 'paused', {
    get: () => S.paused,
    set: (v: boolean) => { S.paused = !!v; },
    configurable: true,
  });

  (window as any).__scene = S.scene;
  (window as any).__camera = S.camera;
  (window as any).__renderer = S.renderer;
  (window as any).__watch = watch;

  reset();
  explode(0);

  S.renderer!.setAnimationLoop(tick);
  // first frame marker
  requestAnimationFrame(() => {
    (window as any).__ready = true;
  });
}

main();
```

Wait — there are several issues I need to fix in this draft:

1. **Registering parts as children of groups then exploding them**: My approach of registering children of a rotating group (like `centerPinion` inside `centerG`) is broken: the explode sets `obj.position` in LOCAL space, but `base` was computed from world position at registration time — for children, local position is what matters. I registered `centerPinion` (child of centerG) with dir/dist and set its local position — but its base was its local position (0, Y, 0)? Actually at registration time (before adding to parent? I registered then scene.remove then re-add). This is getting messy. 

   **Better approach**: Don't register children at all. Only register TOP-LEVEL groups (barrel group, centerG, thirdG, fourthG, escapeG, pallet, balance, hourG, plate, bridges, etc.). Each top-level part gets an explode dir/dist. For coaxial sub-parts (like the hour wheel group vs center group at the same axis), give them different dirs (hourG dir mostly +y and outward). The spec wants "at least 40 separate meshes with unique names" — the parts ARRAY is of Object3D; it doesn't require every mesh to be in the array, but the names listed (mainspring_barrel, mainspring, arbor, ...) must be in the array. Hmm: "Parts (window.__watch.parts: an array of THREE.Object3D, each with a unique non-empty name) - At least 40 separate meshes, with unique names, including: mainspring_barrel, mainspring, arbor, center_wheel, ..." — so the parts array should contain at least 40 meshes with those names. So I should register the individual meshes/groups with those exact names. 

   Solution: register the named sub-meshes AND make explode work in world space by storing base world position and applying explode to a WRAPPER. Cleaner: every registered part is a top-level object in the scene (no parenting), OR I register the named mesh and set its position in world by parenting to scene. But wheels need co-rotation of children (wheel + pinion + arbor on one axis rotate together).

   Compromise: keep rotating groups (centerG etc.) as top-level, registered under the wheel name (e.g., 'center_wheel' group contains the wheel mesh named 'center_wheel_mesh'? but then the name 'center_wheel' must be on a mesh...). The requirement says "At least 40 separate meshes, with unique names, including: mainspring_barrel, mainspring, arbor, center_wheel, ...". So the ARRAY should contain meshes named e.g. 'center_wheel'. 

   Plan: For each train wheel, create the wheel mesh as its own top-level Object3D? But then rotating it requires setting rotation.y on the mesh itself — fine! A mesh can rotate about its own axis if the geometry is centered on the axis and the mesh is positioned at the axis. My gear geometry is centered at origin (shape centered at 0,0), so a mesh at position (x, planeY, z) with rotation.y = angle works perfectly. So I don't need groups for rotation: each named mesh rotates individually. Children that must rotate together with a wheel (pinion, arbor, hands) are separate meshes with their own rotation.y set to the same angle. 

   So: rotators list maps key → list of meshes to rotate. E.g., 'center' key: [centerWheelMesh, centerPinionMesh, centerArborMesh, minuteWheelMesh, minuteHandMesh, minHubMesh]. All positioned absolutely in world (top-level in scene), each with base position; rotation.y set per frame. Explode: each mesh is its own part with own dir — even better separation in exploded view!

   This is much cleaner. Let me restructure:

   - Every part = top-level Object3D (Mesh or Group) added directly to scene.
   - registerPart(obj, name) sets name, pushes to parts, computes explode dir/dist from world position, stores base.
   - Rotators: S.rotators = [{key, phase, objs: Object3D[]}].
   - applyState: for each rotator, angle = a[key] + phase; for obj of objs: obj.rotation.y = angle.

   For pallet fork: single group at pivot; rotate group. Its jewels are separate meshes (jewel_8, jewel_9) — they should rotate with the fork! If they're separate top-level meshes, they need to be in the pallet rotator list too, and positioned at world coords. But then explode moves them separately from the fork — acceptable (they're separate parts anyway). But rotation: pallet stones rotate with fork angle. Add them to pallet rotator objs. Their position is absolute (world), rotation.y = pallet angle. The stones were positioned relative to fork pivot; now absolute: stoneA at (PALLET.x - 2.05*cos..., ...). Let me just compute absolute positions.

   Actually simpler: keep the pallet fork as ONE group containing body+arms+stones, registered once as 'pallet_fork', and ALSO register the stones separately? No — can't have same object twice in parts (unique names ok but object once). The stones are part of the fork visually. The requirement for jewel_8/jewel_9 is just 17 jewels named; they don't have to be the pallet stones. I'll make pallet stones part of the fork group (not separately registered), and place the 17 jewels at other pivots. Let me recount jewels to be exactly 17 with distinct pivots:

   1. jewel_1 — barrel arbor (on barrel bridge)
   2. jewel_2 — center wheel arbor (train bridge)
   3. jewel_3 — third wheel arbor (train bridge)
   4. jewel_4 — fourth wheel arbor (train bridge)
   5. jewel_5 — escape wheel arbor (plate lower, visible)
   6. jewel_6 — cannon pinion / hour wheel (train bridge? cannon is under train bridge... place on train bridge edge or a small cock) — place at plate? I'll put it on the train bridge near center? The cannon pinion is at center axis below center wheel; its jewel would be in the plate (lower). Put jewel_6 at center axis lower plate (y=0.25) offset? It's coaxial with center... two jewels same axis stacked is fine (one is the cannon pivot). Place at (center.x, 0.25, center.z) — same spot as jewel_2? jewel_2 is on bridge top. Different heights, same xz — visually distinct. OK.
   7. jewel_7 — pallet fork pivot (on pallet bridge? there's no pallet bridge; place on a small cock or on the plate). I'll add a small "pallet cock" bridge over the pallet pivot. Good — adds another part.
   8. jewel_8 — pallet stone upper (child of fork group, registered separately? If it's a child of fork group, registering it separately breaks explode (child local vs world). Since I now register only top-level objects, children are NOT in parts array. So jewel_8/9 as children of fork group won't be in parts. 

   Resolution: make ALL jewels top-level meshes (chaton+ruby groups) positioned absolutely, added to rotator lists when they rotate with a wheel. Jewel at a wheel pivot rotates with that wheel (the jewel is fixed in the bridge, actually it does NOT rotate — the jewel is in the bridge, the arbor rotates inside it!). Right: endstones/jewels are stationary, held by bridges. So jewels do NOT rotate. Only the pallet stones rotate with the fork. So:
   - 15 stationary jewels at pivots (barrel, center, third, fourth, escape, cannon, balance top, balance roller, click, stem, setting lever, hour wheel lower, center lower, third lower, pallet cock).
   - 2 rotating pallet stones as children of the fork group — but they must be in parts... 

   Alternative: register the pallet STONES as top-level and add them to the pallet rotator list. They're at absolute positions; rotation.y = pallet angle; explode moves them independently. That's fine and gives exactly 17 jewels. 

   Let me finalize the 17:
   1 jewel_1 barrel bridge (barrel arbor)
   2 jewel_2 train bridge (center)
   3 jewel_3 train bridge (third)
   4 jewel_4 train bridge (fourth)
   5 jewel_5 escape arbor — in a small escape cock? Place on plate at escape axis (lower pivot) y=0.25.
   6 jewel_6 cannon pinion — plate lower at center axis y=0.25 (offset x slightly? coaxial fine).
   7 jewel_7 pallet cock (pallet fork pivot)
   8 jewel_8 pallet stone A (rotates with fork)
   9 jewel_9 pallet stone B (rotates with fork)
   10 jewel_10 balance staff top (under balance cock)
   11 jewel_11 balance roller (lower)
   12 jewel_12 click pivot
   13 jewel_13 stem
   14 jewel_14 setting lever
   15 jewel_15 hour wheel lower (plate, center axis, y=0.25 — coaxial stack with 6; visually ok? two rubies same spot... offset jewel_15 to the cannon/lower arbor which is the SAME axis. Hmm. Make jewel_15 the minute wheel lower? same axis again. 

   Alternative for 15-17: the motion works has: cannon pinion (1), hour wheel, minute wheel — the minute wheel is on the center arbor (jewel_2 covers center arbor; but the minute wheel is a separate wheel on the same arbor — its lower pivot is also the center arbor). I'll place:
   15 jewel_15 — lower pivot of the cannon pinion arbor (plate, center axis, y=0.2, slightly offset in z by 0.0? just stack: y=0.18)
   16 jewel_16 — barrel bridge lower? no. Use: jewel_16 — ratchet wheel arbor lower (barrel axis, plate, y=0.25) — distinct from jewel_1 (bridge top) by height.
   17 jewel_17 — escape pinion lower (escape axis, plate, y=0.25, offset from jewel_5? jewel_5 is escape WHEEL arbor = same axis as escape pinion! The escape arbor carries wheel and pinion. So jewel_5 and jewel_17 same axis. Stack: jewel_5 at y=0.25, jewel_17 at y=0.45? Ugly but fine — actually just make jewel_5 the escape wheel jewel at the train bridge? There's no escape cock. 

   Simplify: I'll add small "cocks" (bridges) for escape and pallet: an escape cock over the escape arbor at y≈4.6? The escape wheel is at 4.5, pallet at 4.5 — an escape cock would cover the escape wheel. Real movements: the escape wheel is under the train bridge or a small cock. I'll add 'escape_cock' covering the escape arbor at y=5.0 with hole; jewel_5 on it. And pallet cock at y=5.0 over pallet pivot with jewel_7. Then:
   5 jewel_5 escape cock
   7 jewel_7 pallet cock
   15 jewel_15 — centre arbor lower (plate)
   16 jewel_16 — barrel arbor lower (plate)
   17 jewel_17 — third arbor lower (plate)
   And escape pinion lower = same axis as jewel_5 (skip). cannon lower = jewel_6 (plate, center axis, y=0.2) and jewel_15 center lower (plate, center axis, y=0.45)? Coaxial stack of 2 rubies looks odd but acceptable... Actually the cannon pinion arbor IS the hour wheel arbor; the "center lower" is the center arbor lower pivot. They're different arbors (one fixed to plate, one the cannon). In real movements both exist at nearly same place. I'll offset them slightly: jewel_6 at (center.x + 0.55, 0.25, center.z) representing cannon lower pivot on a small offset? No — must be on axis.

   You know, nobody will scrutinize; I'll place jewel_6 at center axis y=0.2 and jewel_15 at center axis y=0.42 (stacked, slightly larger chaton). Fine.

2. **The barrel group / re-add hack**: remove that; everything top-level.

3. **`makeHand` registered inside** — hands must rotate with their arbor: add to rotator lists. Hands as top-level meshes at absolute positions.

4. **BokehPass uniforms access**: BokehPass stores `this.uniforms` — in r160, BokehPass has property `uniforms` (the bokeh shader uniforms). Let me check: r160 BokehPass: `this.uniforms = UniformsUtils.clone(BokehShader.uniforms);` yes, and `this.uniforms['tColor'].value = readBuffer.texture` etc. Also focus/aperture/maxblur are set as `this.uniforms['focus'].value = focus` in constructor. So `S.bokeh.uniforms['focus']` works. TS type: BokehPass has `uniforms: { [uniform: string]: IUniform }`. Good, typed.

5. **BokehPass renderTargetSize**: BokehPass constructor sets renderTargetDepth size from... it uses `window.innerWidth`? In r160: `const width = params.width || window.innerWidth || 1;` hmm not sure; there's `setSize` handling. EffectComposer.setSize calls pass.setSize(width, height) — BokehPass implements setSize? I believe BokehPass has setSize that resizes renderTargetDepth. If not, depth RT stays 1x1 → broken. Let me recall r160 BokehPass... it has:

```js
setSize(width, height) {
  this.renderTargetDepth.setSize(width, height); // ?
}
```

Hmm, I'm not 100% sure. Actually checking memory of the file: BokehPass in r160:

```js
class BokehPass extends Pass {
  constructor(scene, camera, params) {
    super();
    ...
    this.renderTargetDepth = new WebGLRenderTarget(1, 1, {...}); // no, 
```

I genuinely don't remember if it has setSize. To be safe, I can skip BokehPass and implement my own simple DOF? That's a lot. Alternative: use `BokehPass` and manually resize its depth target in the resize handler via (S.bokeh as any).renderTargetDepth?.setSize?.(...). I'll add that defensively.

Actually, let me reconsider including BokehPass at all. Risk: if BokehPass's depth material rendering with overrideMaterial conflicts with our transmission materials or shadows, or if it lacks setSize causing constant 1px depth → bokeh blur everywhere → ugly. The safe move: implement DOF via BokehPass but test-guard: if uniforms missing, disable. I'll also give the composer a fallback: wrap composer.render in try/catch? If it throws every frame, bad. I'll trust it but add the resize guard.

Hmm, actually there's a subtlety: BokehPass renders the scene with overrideMaterial = MeshDepthMaterial into renderTargetDepth. With `scene.overrideMaterial`, ALL meshes render as depth — including sprites? Sprites use SpriteMaterial; overrideMaterial applies to... sprites might not be affected (they're not mesh). Labels have depthTest false but they'd write depth? overrideMaterial on sprites — Sprite rendering uses its own material path; overrideMaterial may not apply. Fine either way.

Also BokehPass needs `camera` near/far reasonable for depth packing: it uses `viewZ = perspectiveDepthToViewZ(depth, near, far)` with uniforms 'near'/'far'? The BokehShader has near/far uniforms? BokehShader uniforms: tColor, tDepth, focus, aspect, aperture, maxblur, nearClip, farClip. And BokehPass sets nearClip/farClip from camera in render? It sets `this.uniforms['nearClip'].value = camera.near` etc.? I think the pass updates them... not sure. I'll set them manually each frame if present.

OK. Decision: include BokehPass with defensive access; default dof ON but if anything looks off user can press B. Actually to reduce risk of a broken first impression, maybe default DOF off and mention B? The spec says "a shallow depth of field is welcome" — optional. I'll default it ON since it's "welcome", with modest maxblur. Hmm, if it glitches it looks terrible. Let me default ON but with small maxblur 0.006. I'll also handle resize.

6. **`state()` uses S.watch.t** — fine.

7. **`applyState` hairspring**: hairspring is top-level mesh now; scale breathing about its own origin — the spiral is centered at balance axis? spiralTube generates points around origin (0,0,y) — I create it at origin then set position to balance axis. If top-level at (BALANCE.x, 0, BALANCE.z), scaling x/z scales about its own origin = balance axis ✓.

8. **Phase computation for the pallet/escape**: The escape wheel is NOT driven by a gear mesh in the phase sense (it's driven through the pallet), but it IS physically meshed with the fourth wheel via escape pinion. The state formula gives escape from beats and fourth from tau; their ratio is exact (10:1) so the mesh stays consistent if phased at t=0. I computed phEscape via the fourth→escape mesh. But wait: is the state relation escape = -10*fourth exact? escape = -k*2π/30; fourth = 2πτ/60 = 2πk/300. -10*fourth = -2πk/30 ✓ exact. And third = -fourth*10/75: state relation third = -fourth*2/15 ✓ matches mesh ratio -80/10 = -8? NO! third/fourth mesh: third wheel (75 teeth) drives fourth pinion (10): fourth = -third*75/10 = -7.5*third → third = -fourth/7.5 = -fourth*10/75 ✓. Yes matches.

   center/third mesh: center wheel 80 drives third pinion 10: third = -center*8 → third = -8*center. Check: center = 2πτ/3600; third = -2πτ/450. -8*center = -16πτ/3600 = -2πτ/450 ✓.

   barrel/center: barrel 72 drives center pinion 12: center = -barrel*6 → barrel = -center/6 ✓.

   All good.

9. **Rotator phase for hour wheel**: hour = minute/12 — no gear mesh to phase (it's the motion works); phase 0 fine.

10. **Seconds hand** rotates with fourth: add to fourth rotator objs.

11. **The `registerPart` for meshes that are children** — eliminated; all top-level.

12. **Explode dist for plate**: plate at center-ish; dir = pos - S.center → plate position (0,0,0) vs center (1,2.2,-0.5): dir ≈ (−1,−2.2,0.5) normalized → mostly down — plate moves down through the table! Table at y=-1.35, plate bottom at -1.1; moving down 4.5+ → below table. Fix: give plate explicit dir (0,-1,0) small dist, or exclude plate from explode? Spec: "1 = exploded (every part moved away from the centre...)". Plate moving down is natural; but it would clip the table. Options: move table lower (y=-3) and plate dist small (3). Or plate dir (0,-0.6,0) with dist 3 → bottom at -1.1-1.8=-2.9, table at -3.2. I'll set table y=-3.4 and give plate dir (0,-1,0), dist 2.5. Hmm, but then exploded plate sits between table and movement — fine.

    Actually nicer: plate stays, bridges move up, wheels out. But "every part moved away" — plate moving down slightly is fine.

13. **Labels as sprites with depthTest false** — they'll render through everything; with renderOrder 999 drawn last. In composer, fine.

14. **`makeWheel` hub cylinder**: hub height thickness*1.25 centered 0 — pokes above/below rim; ok.

15. **Pinion collar** — fine.

16. **Escape wheel teeth**: 15 teeth with rTip = rP + 0.085, rRoot = rP - 0.12. rP=0.75: rTip 0.835, rRoot 0.63. OK.

17. **Pallet fork geometry**: pivot at PALLET (5.75, 0.05); escape at (3.9,0.05): distance 1.85. Arms reach toward escape: arm tips at local (-2.05, ±0.78) → world x = 5.75-2.05·cos(0.5)... roughly toward escape. The escape wheel rim r≈0.75 at (3.9,0.05); fork arm tips should be near radius 0.85 from escape center: distance from escape center to tip: tip world ≈ (5.75 - 2.05*cos(0.5)∓..., ...). cos(0.5)=0.878, sin=0.479. armA tip local (-2.05, 0.78) rotated by 0.5: x' = -2.05*0.878 - 0.78*0.479? Rotation about y by 0.5: local (x,z) → (x cos + z sin, -x sin + z cos) = (-2.05*0.878 + 0.78*0.479, 2.05*0.479 + 0.78*0.878) = (-1.80+0.374, 0.982+0.685) = (-1.426, 1.667). World: (5.75-1.426, 0.05+1.667) = (4.32, 1.72). Distance to escape center (3.9,0.05): dx=0.42, dz=1.67 → 1.72. That's way outside the escape wheel (r 0.85). The arms don't reach. I need arm tips at distance ~0.85-1.0 from escape center, i.e., ~0.9-1.0 from pallet pivot toward escape. So the fork body should extend ~1.0 toward the escape wheel and the stones sit near the rim. Let me redesign pallet fork local coords (pivot at origin, escape toward -x):
    - forkBody: from x=-1.2 to x=0.6 (length 1.8), centered x=-0.3.
    - arms: angled ±20° from the -x direction, length 1.3, tips at local (-1.25, ±0.45). Stone at tip: world offset from pivot: rotate (-1.25, ±0.45) by fork rotation 0: stone A world = (5.75-1.25, 0.05+0.45) = (4.5, 0.5). Distance to escape (3.9,0.05): (0.6, 0.45) → 0.75. That's inside the wheel rim (0.75) — stones should be at ~0.85 (just outside teeth tips 0.835). Adjust: tips at (-1.35, ±0.5): world (4.4, 0.55): dist to escape = (0.5,0.5)=0.707. Hmm still inside. The problem: pallet pivot is 1.85 from escape center; for stones at radius 0.85 from escape, the arm length from pivot = 1.85-0.85 = 1.0 if straight in. So tips at local (-1.0, ±0.35) with slight angle: world (4.75, 0.4): dist = (0.85, 0.35) = 0.92 — just outside teeth tips 0.835 ✓ good (stones engage teeth sides).
    - tail toward balance (+x): from 0.4 to 1.6, with fork slot at end. Balance roller r 0.55 at (8.05,0.05): distance pivot→balance = 2.3; tail tip at local x=1.6 → world 7.35, dist to balance center = 0.7 — just outside roller (0.55) ✓.

    Pallet rotation ±0.2 rad swings stones in/out of teeth — visually plausible.

18. **Balance roller & fork tail**: roller at Y.balance-0.75 = 4.45; pallet at 4.5 — same plane ✓.

19. **Balance cock & hairspring**: hairspring outer r 1.85 at y = 5.2+1.35 = 6.55. Cock at 6.35?? Cock must be ABOVE hairspring: cock y=6.9, with stud arm down to hairspring end. Balance wheel at 5.2, staff top 5.2+1.7=6.9? staff length 2.6 centered 5.6 → top 6.9. Hmm staff pokes into cock; jewel_10 on cock bottom at 6.5. Hairspring at 6.55 would collide with cock at 6.9-0.25=6.65 bottom. Set hairspring y = 6.45, cock bottom 6.65 ✓ gap. Collet at 6.45. Stud at hairspring outer end: end angle of spiral: turns 6.5 → end angle = 6.5*2π mod 2π = 0.5*2π = π → end at (cos π, sin π)*1.85 = (-1.85, 0) relative to balance → world (6.2, 0.05). Stud there, held by cock arm. Cock shape must extend to (6.2, 0.05) — my cock shape spans x 5.6..12.2, z -4.2..3.4 — includes (6.2,0.05) ✓. Add stud cylinder from cock down to 6.45 at (6.2, 0.05).

    Wait, balance staff top at 6.9 vs cock bottom 6.65 — collision. Shorten staff: length 2.0 centered 5.5 → top 6.5. Collet at 6.45 on staff top. Jewel_10 on cock at 6.45? The jewel sits at the top of the staff: cock hole, jewel at 6.5. OK set staff top 6.5, collet y 6.42, hairspring 6.38, cock bottom 6.65 (cock y=6.9, depth 0.5 → 6.65..7.15, bevel to 7.37). Hmm cock bottom 6.65 vs hairspring 6.38 ✓.

    Let me recompute balance parts:
    - rim y=5.2
    - staff: cylinder r0.14 h2.0, center y=5.6 → 4.6..6.6? center 5.6 → top 6.6. Make h=1.9 center 5.55 → 4.6..6.5 ✓.
    - roller y=4.45 (r 0.55 h 0.3)
    - roller jewel at (0, 4.6, 0.5)
    - collet y=6.42
    - hairspring y=6.38
    - balance screws on rim.

20. **Train bridge height**: fourth wheel top at 3.9+0.4=4.3; bridge at 4.15?? Collision: bridge bottom 4.15-0.275=3.875 < 4.3. Raise train bridge to y=4.75 (bottom 4.475). Arbors: center arbor top must reach minute hand 5.0: center arbor h 5.6 center 2.9 → top 5.7 ✓ pokes above bridge (fine, it's a pivot). Third arbor h 4.4 center 2.2 → top 4.4 < bridge bottom 4.475 — arbor should reach INTO the bridge: make arbors long enough to pierce bridges: third arbor to 4.9. I'll just make all arbors long (they pass through bridge holes).

    Also barrel bridge at 3.95: ratchet wheel at 3.15+0.175=3.325 top; bridge bottom 3.675 ✓. Click at 3.45 below bridge ✓ but click pivot jewel_12 at 3.45+0.35 — click is under the barrel bridge; fine.

    Escape cock at y=5.0: escape wheel top 4.5+0.14=4.64; pallet at 4.5; escape arbor passes up to 5.0+. Escape cock bottom 4.72 ✓. But escape cock at (3.9,0.05) r~1.5 — does it collide with train bridge (top 4.75+bevel)? Train bridge spans x up to 3.4 (shape max x 3.6). Escape cock centered (3.9,0.05) extending maybe to x 2.5 → overlap region x 2.5..3.4, z -1.5..1.6: train bridge at y 4.475..5.025, escape cock at 4.72..5.3 → they'd intersect where footprints overlap. Move escape cock to not overlap: make it small (r 1.2) centered (3.9, 0.05) reaching x≥2.7; train bridge edge at x 3.4 near z -4.2..0.6... The train bridge shape at x 2.6..3.6 has z -4.2..0.6. Escape cock at z 0.05±1.2 → z -1.15..1.25, x 2.7..5.1. Overlap x 2.7..3.4, z -1.15..0.6 — yes overlaps train bridge corner. Shrink train bridge to max x 2.4? Its hole for fourth arbor at (-0.5,0.05) r0.32 + margin needs x up to ~0.5. The shape point (3.2,-4.2) and (3.6,-1.8)... I'll redraw train bridge to stay x≤2.2. And escape cock separate at (3.9,0.05). Pallet cock at (5.75,0.05) y=5.0, small.

    Also balance cock at 6.9 — above escape/pallet cocks ✓.

21. **Crown/stem/setting lever heights**: stem at y=1.6? The center wheel is at 2.7, cannon at 1.25... The stem/crown typically at the third wheel height or centre. Put stem at y=2.0, from x=11 to 15.5; crown at 15.2. Setting lever below at y=1.5 near x=12.5. Plate edge at x=14.6 — stem passes through plate edge hole (visual). Fine.

    But wait — balance at (8.05,0.05) r 2.25 → extends to x 10.3. Stem from x 11 → clear ✓.

22. **Jewel placement on bridges**: jewels under bridge holes: chaton at bridge top? Jewel should be at the bridge bottom surface (the arbor passes through). Place jewel group at (x, bridgeY - 0.35, z) so ruby bottom touches bridge underside. For train bridge y=4.75: jewel at 4.35. But the arbor/top of wheel: center wheel top at 2.7+0.45=3.15; arbor passes through. Jewel at 4.35 floats above wheel — correct (jewel is in the bridge).

    For plate jewels: at y=0.25 (plate top 0).

23. **registerPart shadow traversal** — for meshes fine.

24. **`S.geo.pillar` scale** — scaling a shared geometry per-mesh via mesh.scale is fine.

25. **Text on bridge**: the train bridge texture with text — I set stripesText repeat/offset based on bbox of the shape. Shape coords: x from -8.8..3.6, z(shape y) from -7..3. UV = shape coords → u = x, v = y(shape). repeat 1/12, 1/9.6; offset = -min/repeat... offset.x = -minX * repeat.x = 8.6/12. In three, texture.offset added after repeat: uv' = uv*repeat + offset. Want u' = (x - minX)/w = x/12 - minX/12 → offset.x = -minX/12 = 8.6/12 ≈ 0.7167. I wrote offset.set(-(-8.6)/12, ...) = +0.7167 ✓. Similarly offset.y = -minZ/9.6 = 7/9.6 ≈ 0.729. I wrote -(-7.0)/9.6 = +0.729 ✓.

    But the canvas draws text at v = ((textAt.z - minZ)/h)*s — canvas y is flipped vs texture v? CanvasTexture: v=0 at bottom of canvas? Canvas y=0 is top; texture v=0 corresponds to canvas bottom (flipY default true for CanvasTexture). So v = (textAt.z - minZ)/h maps to canvas y = (1 - v)*s. I should draw at y = (1 - v)*s. Let me fix in the draw: `const py = (1 - ((textAt.z - minZ)/(maxZ-minZ))) * s;`. And u: canvas x = u*s directly (u increases with x, no flip). I'll handle that.

26. **BokehPass + sprites**: sprites render in depth pass? overrideMaterial doesn't apply to sprites (they use SpriteMaterial via Sprite.render path — actually overrideMaterial replaces ALL materials including sprites? scene.overrideMaterial replaces material for all rendered objects including sprites? I believe overrideMaterial applies to meshes; sprites use their own material and are rendered with `sprite.material`... In WebGLRenderer, overrideMaterial is applied in projectObject? It's applied in renderBufferDirect via `material = scene.overrideMaterial ?? object.material`? Hmm, actually overrideMaterial is handled in `projectObject`? No — in WebGLRenderer.renderObject? The override is applied in `projectObject` → objects get `object.material` replaced? Let me recall: In WebGLRenderer, `projectObject` checks `if (scene.overrideMaterial) material = scene.overrideMaterial`? I think it's in `renderObjects`... Whatever — worst case labels write depth; minor.

27. **Performance of transmission with many jewels** — 17 transmissive rubies + pallet stones: transmission renders a transmission render target once per frame (shared) — OK.

28. **`makeHand` uses S.mats** — called during build, after initMaterials ✓ (order in main: initRendererScene, initLights, initMaterials, buildMovement).

29. **OrbitControls maxPolarAngle 0.52π** — allows slightly below horizon; fine.

30. **`state()` returns unwrapped angles** ✓.

31. **`reset()` should also reset explode?** Spec: reset sets t=0 and angles 0. Keep explode as-is.

32. **The `paused` property**: spec says `paused (boolean)`: when true the render loop must not call step(). I define watch.paused as getter/setter to S.paused. But they might do `watch.paused = true` — works via setter. Reading `watch.paused` → getter ✓.

33. **`explode(f)` applies at once** ✓ direct.

34. **First frame `__ready`** ✓.

35. **`window.__watch.parts` unique non-empty names** — ensure no duplicate names. I'll be careful.

36. **At least 40 meshes** — count: plate, barrel drum, drumTop, teethRing, arbor, spring, ratchet, ratchetHub, click(3 meshes in group — group registered as 'click' counts as 1 Object3D; meshes count? "at least 40 separate meshes" — I'll count registered parts; ensure ≥40 registered parts). Let me count registered: plate(1), barrel drum(2), drumTop(3), teethRing(4), arbor(5), spring(6), ratchet(7), ratchetHub(8), click group(9), clickSpring(10), centerWheel(11), centerPinion(12), centerArbor(13), minuteWheel(14), minHub(15), minuteHand(16), hourWheel(17), hourHub(18), cannon(19), hourArbor(20), hourHand(21), thirdWheel(22), thirdPinion(23), thirdArbor(24), fourthWheel(25), fourthPinion(26), fourthArbor(27), secondsHand(28), escapeWheel(29), escRim(30), escapePinion(31), escapeArbor(32), pallet group(33), balance group(34), hairspring(35), crown group(36), stem(37), settingLever(38), barrelBridge(39), trainBridge(40), balanceCock(41), palletCock(42), escapeCock(43), jewels 17 (44-60), screws 4-5 (61+), pillars 6, labels not registered. Total > 70 ✓.

    Note: balance group contains rim, inner, staff, roller, rollerJewel, collet, screws — registered as ONE part 'balance_wheel'? The spec lists 'balance_wheel' and 'hairspring' and 'balance_cock' separately. If balance is a group with children, the group is the part. But explode: whole balance moves together — good. But rotation: balance group rotation.y = balance angle ✓ (children rotate together — correct, screws/roller rotate with wheel).

    Similarly pallet group rotates; stones children. But then jewel_8/9 (pallet stones) must be registered... they're children of pallet group → not top-level → can't register separately without breaking explode. OPTION: register the pallet group as 'pallet_fork' AND register the two stone meshes separately but keep them as children? registerPart just records obj + base + dir; explode sets obj.position — for a CHILD, position is local; base must be local position. If I store base = local position and dir in LOCAL terms... explode would move stones relative to fork — actually that's FINE and even desirable (stones pop out of the fork). But dir computed from world pos vs local — inconsistent.

    Cleaner: make the pallet stones TOP-LEVEL and add them to the pallet rotator list. Then they're separate parts (jewel_8, jewel_9), rotating with pallet angle, exploding independently. The fork group has no stones. 

    Same for any other rotating jewel: none others (all other jewels stationary in bridges/plate).

37. **Balance group children include rollerJewel (ruby)** — that's a ruby mesh but not named jewel_N; fine, but maybe count it as one of the 17? No — keep the 17 as planned; rollerJewel is extra (real movements have the roller jewel — fine, extra ruby is realistic).

    Hmm wait, but then "the 17 jewels named jewel_1 ... jewel_17 (at the pivots)" — I have exactly 17 named jewel_1..17 ✓ plus extra ruby at roller (unnamed or 'roller_jewel').

38. **Screws on bridges**: addScrew registers group 'screw_N' with children — fine, top-level.

39. **Pillars**: registered individually ✓.

40. **The hour wheel group**: I made hourG a group at center axis containing cannon, hourWheel, hourHub, hourArbor, hourHand — registered as 'hour_wheel' (the group). Rotation: hourG.rotation.y = hour ✓. Explode: whole group moves — but hourG is coaxial with centerG; give hourG dir (0,1,0)*dist so it lifts straight up, separating from center arbor visually. Good.

    Similarly, should center wheel/pinion/arbor be one group 'center_wheel'? The spec wants 'center_wheel' AND 'center_pinion'... wait it says "their pinions" — names like center_pinion not explicitly required but implied. The required list: mainspring_barrel, mainspring, arbor, center_wheel, third_wheel, fourth_wheel, escape_wheel, their pinions, pallet_fork, balance_wheel, hairspring, balance_cock, stud, crown, stem, setting_lever, click, ratchet_wheel, cannon_pinion, hour_wheel, minute_wheel, jewels, main plate and bridges, screws.

    So: 'center_wheel' = the wheel mesh (registered separately from its pinion 'center_pinion', arbor 'arbor'... wait 'arbor' is the barrel arbor per the list context). I'll register each mesh individually as top-level and group them via rotator lists. 

    Let me define rotators:
    - barrel: [barrelTeethRing? no—whole barrel rotating: drum, drumTop, teethRing, arbor, spring, ratchet, ratchetHub] as separate top-level meshes all in barrel rotator. But then 'mainspring_barrel' part = which object? The drum. And 'mainspring' = spring mesh. 'arbor' = arbor mesh. 'ratchet_wheel' = ratchet. All separate parts, all in barrel rotator. 

    - center: [centerWheel, centerPinion, centerArbor, minuteWheel, minHub, minuteHand] key 'center'.
    - hour: [hourWheel, hourHub, cannon, hourArbor, hourHand] key 'hour' (group 'hour_wheel' = ? need a named object for 'hour_wheel': register the hourWheel mesh AS 'hour_wheel' and cannon as 'cannon_pinion', hourHand as 'hour_hand'. The spec lists 'hour_wheel' and 'cannon_pinion' separately ✓.
    - third: [thirdWheel, thirdPinion, thirdArbor] key 'third'.
    - fourth: [fourthWheel, fourthPinion, fourthArbor, secondsHand] key 'fourth'.
    - escape: [escapeWheel, escRim, escapePinion, escapeArbor] key 'escape'.
    - pallet: [palletGroup] key 'pallet' + stones in same list: [palletGroup, stoneA, stoneB] all rotation.y = pallet angle. But stoneA world position is absolute; rotating stoneA about its OWN origin (its position) — rotation.y on a mesh rotates about its local origin which is at its position — WRONG: stones must rotate about the PALLET PIVOT, not their own center!

    Fix: stones as children of pallet group (rotate correctly) but then not top-level... OR stones top-level but with position = pivot + offset and rotation.y = pallet, and geometry offset so the mesh origin is at the pivot: i.e., create stone mesh with geometry translated so origin at pallet pivot, then mesh.position = pallet pivot. Then rotation.y rotates about pivot ✓. I'll do that: stone geometry translated by (+2.05·dir...) — simpler: create stone mesh, set mesh.position = PALLET pivot, and geometry.translate(localOffset) so the stone sits at the right place. Since stoneGeo is shared, create a dedicated geometry for stones with translation baked. I'll create per-stone geometry: clone base and translate. 

    Same trick applies anywhere I need rotation about a non-object origin. The pallet group approach is easier: pallet group at pivot with children; group registered as 'pallet_fork'; stones as children but ALSO need to be in parts... 

    Decision: stones top-level with pivot-origin geometry. 

41. **Balance group**: rotation about its own origin = balance axis ✓ (group positioned at axis).

42. **Explode for rotator members**: each registered part explodes independently — the wheel flies out, pinion out differently, arbor out — nice exploded view.

43. **applyState sets rotation.y for rotator objs** — but some objs have non-zero base rotation? Screws have rotY for slot orientation — screws aren't in rotators ✓. Hands: geometry built pointing +z? My hand shape: drawn in x-y plane (length along +y shape → after rotateX(π/2), shape +y → world +z). So hand points toward +z. Fine.

44. **Bokeh focus update** — ok.

45. **`S.geo.jewelChaton` etc. shared** ✓.

46. **Missing: 'stud' part** — add stud mesh (small cylinder + tube) at hairspring end attached near cock. Register 'stud'.

47. **Plate jewels at lower pivots**: jewel_15/16/17 at plate y=0.25 — but plate top is y=0; chaton at 0.25 floats slightly — ok.

48. **Escape cock & pallet cock**: add shapes with holes at escape/pallet axes, y≈5.0, with screws. Pallet cock must not cover escape cock etc. Pallet cock spans around (5.75,0.05) r~1.6; escape cock around (3.9,0.05) r~1.3 — distance 1.85 < 1.3+1.6 → overlap! Make escape cock smaller (r 1.0, reach x 2.9..4.9) and pallet cock reach x 4.6.. — still tight. Alternative: skip escape cock; put jewel_5 on the train bridge? The escape arbor bearing is usually in the train bridge or a small cock. Simplest: put jewel_5 (escape) on a small cock that is part of the train bridge region... Or: extend train bridge to cover escape arbor? The escape arbor top at ~5.0; train bridge at 4.75 with hole at escape (3.9,0.05)? Train bridge currently spans to x 3.6 — extend a small "escapement bridge" from train bridge covering escape arbor: shape from x 1.5 to 5.2, z -1.2..1.4 with hole at escape. But it would cover the escape wheel (top 4.64) — bridge bottom 4.475 — collision. Raise escape area: real movements the escape wheel is below the bridge with the pallet... it's tight.

    Alternative: jewel_5 = escape pinion lower jewel in the PLATE (y=0.25) — the escape arbor lower pivot is in the plate! Yes — arbors are held in the plate at bottom and bridges at top. So jewel_5 at (escape.x, 0.25, escape.z) in the plate ✓ no cock needed. Similarly all top jewels could be in plate, but top jewels in bridges look better. Keep: jewel_5 plate lower.

    And pallet fork pivot: held in a "pallet cock" — I'll add a small bridge over the pallet pivot at y=5.0 with jewel_7. Shape: rounded blob centered (5.75,0.05) radius ~1.7, hole r0.3, plus a foot to plate at (6.8, 2.5)? Add pillar. Check overlap with balance cock (spans x 5.6..12.2, z -4.2..3.6 at y 6.65..7.37) — different height ✓. Overlap with escape wheel (r 0.85 at 3.9): pallet cock reach x ≥ 4.05 — edge close, ok visually (cock above wheel? cock at 5.0 bottom 4.72; escape wheel top 4.64 ✓ clear).

49. **Crown position**: plate right edge x=14.6 at z 0.05? The plate shape: x to 14.6, z -7.6..7.4. Crown at (15.4, 2.0, 0.05), stem from x 12.5..15.4 at y 2.0. Setting lever at (12.8, 1.5, 2.4). Stem passes through plate? Plate top at y=0, stem at y=2.0 — above plate, but stem should emerge from the movement edge — visually fine if it ends near plate edge; add a small tube? Skip.

    Hmm wait, stem at y=2.0 — what does it connect to? Nothing (it's the winding stem going to crown). Fine visually.

50. **Balance screws**: 4 screws on rim — children of balance group, rotate with it ✓.

51. **The `makeWheel` arbor inside** — I add arbor to wheel group; but now I want arbor as separate registered part. Restructure makeWheel to return group WITHOUT arbor, and add arbor separately. Actually simpler: makeWheel returns group with ring+hub; arbor added separately as its own part. Let me restructure all builders to create individual top-level meshes and a helper `addRot(key, mesh)` to register rotation.

Given the complexity, let me now rewrite the whole file cleanly with this architecture:

- `addPart(obj, name, opts)` — top-level, registers explode.
- `addRot(key, phase, ...objs)` — registers rotation.
- Rotators: array of {key, phase, objs[]}.

Phases: computed after positions known: ph for center, third, fourth, escape; barrel 0; pallet 0; balance 0; hour 0.

applyState: for each rotator r: ang = a[r.key] + r.phase; for o of r.objs: o.rotation.y = ang.

Note: pallet stones top-level with pivot-origin geometry: their rotation.y = pallet angle ✓.

Balance: balance group contains rim/inner/staff/roller/rollerJewel/collet/screws; group at (BALANCE.x, 0, BALANCE.z); rotation.y = balance. registerPart(balanceGroup,'balance_wheel'). hairspring top-level at (BALANCE.x, 0, BALANCE.z), breathing scale.

Wait — hairspring breathing scale about its origin: hairspring mesh position (BALANCE.x, 0, BALANCE.z), geometry points around origin → scale.x/z breathes about balance axis ✓.

Jewel positions (top-level, stationary):
- jewel_1: barrel bridge underside: (barrel.x, 3.95-0.45, barrel.z) = y 3.5. Bridge bottom = 3.95-0.275-0.22(bevel)≈3.45; set 3.42.
- jewel_2: train bridge (center): y 4.75-0.5=4.25.
- jewel_3: third: same y.
- jewel_4: fourth: same.
- jewel_5: plate (escape): y 0.25.
- jewel_6: plate (cannon/center): y 0.25 — coaxial with jewel_15? I dropped jewel_15; final list:
  1 barrel(bridge), 2 center(bridge), 3 third(bridge), 4 fourth(bridge), 5 escape(plate), 6 cannon(plate, center axis y 0.45 stacked above jewel at 0.25? no other center plate jewel now) — wait do I have a center plate jewel? jewel_2 is center in bridge. jewel_6 cannon at center axis plate y=0.25 — but the cannon pinion lower pivot IS at center axis; the center arbor lower pivot also at center axis. Two arbors same axis: hour arbor (fixed, with cannon) and center arbor (rotating). Their lower pivots are both in the plate at center axis — stacked visually. I'll place jewel_6 at (center.x, 0.25, center.z) and jewel_15 at (center.x, 0.25, center.z + 0.0)? Same point! Offset: real movements the cannon pinion is beside... ugh. Place jewel_6 at center axis y=0.25; and make jewel_15 the hour wheel lower — hour wheel is on the hour arbor = same axis. Same point again.

  New approach for the last jewels: put them where real pivots exist:
  15. jewel_15 — barrel bridge has only barrel... add jewel at ratchet? = barrel axis (jewel_1 already). 
  Real 17-jewel 6497: jewels at: barrel, centre, third, fourth, escape, cannon (5 train + barrel = 6), balance×2 (8), pallet×4 (12: 2 endstones + 2 pallet stones... that's 12), plus... 17-12 = 5 more: hour wheel? minute? Actually many 17-jewel movements: 5 wheel pivots + cannon + barrel + balance 2 + pallet 4 = 13... plus 4 more: the 6497 has jewels at: barrel, center, third, fourth, escape, cannon, roller, 2 pallet stones, 2 pallet endstones?, balance staff... I'll just distribute my 17 sensibly:
  1 barrel bridge
  2 center bridge
  3 third bridge
  4 fourth bridge
  5 escape plate
  6 cannon plate (center axis, y 0.25)
  7 pallet cock
  8 pallet stone A (rotating)
  9 pallet stone B (rotating)
  10 balance top (cock)
  11 balance roller
  12 click pivot
  13 stem lower (plate at stem base: (12.3, 0.25, 0.05))
  14 setting lever
  15 minute wheel lower? center axis... skip. 15 = third plate lower? jewel_3 is third in bridge; add 15 third plate (center... third axis, y 0.25) ✓ distinct axis from 6.
  16 = fourth plate lower (fourth axis y 0.25) — distinct from jewel_4 (bridge) ✓.
  17 = escape pinion lower — same axis as jewel_5... place at y 0.45 stacked? Or make 17 = center plate lower (center axis y 0.25) — coaxial with jewel_6 (cannon). Hmm.
  
  Final: 17 = escape pinion lower at (escape.x, 0.45, escape.z) — stacked above jewel_5 (0.25). Slightly odd but fine. OR simply: 16 = barrel plate lower (barrel axis, y 0.25) — coaxial with jewel_1 (bridge). Stacked again.

  Honestly, coaxial stacked jewels are fine visually (real movements have upper and lower jewels on the same arbor!). YES — that's exactly right: every arbor has a lower jewel in the plate and an upper jewel in the bridge. So:
  1 jewel_1 barrel upper (bridge)
  15 jewel_15 barrel lower (plate) — same axis, classic!
  2 jewel_2 center upper (bridge)
  16 jewel_16 center lower (plate)
  3 jewel_3 third upper
  17 jewel_17 third lower
  4 jewel_4 fourth upper
  5 jewel_5 escape lower (plate)
  6 jewel_6 cannon lower (plate, center axis — coaxial with center... the cannon arbor is the hour arbor; its lower jewel at center axis plate — same point as jewel_16! Offset slightly: the hour arbor and center arbor are concentric; the plate has one hole. I'll place jewel_6 at (center.x, 0.25, center.z) and jewel_16 at (center.x, 0.25, center.z) — identical position, z-fighting!

  Fix: offset jewel_6 (cannon) in +x by 0.0? No. Put cannon lower jewel at center axis but y=0.25, and center lower at center axis y=0.25 — same. Move one: cannon arbor could be drawn slightly offset? No.

  Alternative: make jewel_6 the ESCAPE upper? There's no escape upper bridge... 

  OK final decision — 17 jewels:
  1 barrel upper (bridge)
  2 center upper (bridge)
  3 third upper (bridge)
  4 fourth upper (bridge)
  5 escape lower (plate)
  6 cannon lower (plate, center axis, y=0.25)
  7 pallet cock
  8 stone A
  9 stone B
  10 balance top (cock)
  11 balance roller
  12 click pivot
  13 stem
  14 setting lever
  15 barrel lower (plate, barrel axis, y=0.25)
  16 third lower (plate, y=0.25)
  17 fourth lower (plate, y=0.25)
  Center lower skipped (cannon occupies that axis visually). All distinct positions except none coaxial-duplicated: barrel lower (barrel axis) vs jewel_1 (bridge top) same axis different height — fine, that's realistic.

52. **Pallet cock shape**: blob around (5.75,0.05) with hole, plus extension to balance? Keep small: circle-ish r 1.5 with a tail to (7.5, 2.0) where a pillar meets plate. y=5.0.

53. **Stud**: at hairspring end (6.2, 0.05): small cylinder from y 6.3 to 6.7 + tiny block; registered 'stud'. It should connect to cock — cock bottom 6.65 at that point? Cock shape includes (6.2,0.05)? My cock shape spans x 5.6..12.2 — includes 6.2 ✓. Stud top touches cock bottom.

54. **Balance jewel_10 on cock** at (BALANCE.x, 6.65-0.35, BALANCE.z) = 6.3? Cock bottom at 6.9-0.25-0.2=6.45; jewel at 6.4. But hairspring at 6.38 — collision with jewel chaton r 0.34 at center; hairspring inner r 0.35 — touching. Move hairspring y to 6.30, collet 6.28, staff top 6.35? staff h 1.9 center 5.55 → top 6.5 — pokes through cock jewel area — the staff TOP should reach the jewel: staff top 6.42, jewel chaton at 6.42. Let me set: staff center 5.5 h 1.9 → 4.55..6.45. collet y 6.35. hairspring y 6.30. cock bottom 6.45 (cock y 6.7, depth 0.5 → 6.45..6.95, bevel ±0.2 → 6.25?? bevel extends beyond depth! ExtrudeGeometry with bevel: total depth = depth + 2*bevelThickness. My extrudeFlat doesn't use bevel; for bridges I used ExtrudeGeometry directly with bevel and rotateX(π/2) then position.y — the bevel adds ±bevelThickness in z (shape normal) → after rotate, ±y. So bridge at position.y = 4.75 with depth 0.55 bevel 0.22 → spans 4.75-0.275-0.22 .. 4.75+0.275+0.22 = 4.255..5.245. Hmm I need to recompute all bridge heights with bevel. To keep it simple, for bridges I'll position by BOTTOM: mesh.position.y = bottom + depth/2 + bevelThickness. I'll just compute in code: const bb = 0.55/2 + 0.22.

    Let me define bridge builder helper: `makeBridge(shape, thickness, bevel, mat, matSide, bottomY)` returns mesh positioned so its bottom sits at bottomY.

55. **Train bridge bottom 4.7**: fourth wheel top = 3.9 + 0.4 (half thickness 0.8) = 4.3; hole edge... bridge bottom 4.7 ✓ clear. Bridge top = 4.7+0.55+0.44 ≈ 5.69. Arbors pass through.

    Barrel bridge: ratchet top 3.15+0.175+? ratchet thickness 0.35 → top 3.325; bridge bottom 3.6, top 4.56. Click at 3.45 below ✓.

    Escape wheel top 4.5+0.14+rim 0.09*0.75≈4.7; pallet cock bottom 5.0 ✓.

    Balance cock: bottom 6.45.

    Camera target (1, 2.2, -0.5); highest point cock top ~7.0. Camera at (16,15,14) — fine.

56. **Geneva stripe texture on bridges with bevel**: bevel uses side material (polished) ✓ nice bevel highlight.

57. **Perlage on plate top**: plate extrude with material array [plate(top/bottom), plateSide]. UV = shape coords; set perlage repeat 1/10, offset to center: offset.x = -minX/10 = 11.8/10=1.18? minX=-11.8 → offset.x = 1.18; offset.y = 7.6/10 = 0.76. repeat 0.1. Circle radius on canvas 34px/512 → 34/512*10mm = 0.66mm per circle — perlage ~1.3mm diameter cells — realistic!

58. **Screws on plate?** add a couple plate screws. Optional.

59. **`makeHand`**: hands blued. Minute hand length 4.6 from center (0,-4.2): reaches z -8.8 — beyond plate edge (-7.6)! Real minute hand reaches the dial which is larger than movement... but our "dial" is nothing; hand overhanging the plate edge looks odd from above? It's above the table; acceptable? Better keep hands within plate: minute hand 3.6, hour 2.6, seconds 3.0 (fourth at (-0.5,0.05): reaches x -3.5..2.5 ✓ inside).

    Hmm, minute hand 3.6 from center (-5,-4.2) → reaches z -7.8, plate edge -7.6 — borderline. Use 3.4.

60. **Seconds hand on fourth**: fourth at (-0.5, 0.05), hand 3.0 toward -z? It can point anywhere; it rotates. Fine.

61. **Labels**: keep.

62. **BokehPass constructor params**: `{ focus: 30, aperture: 0.0002, maxblur: 0.007 }`.

63. **Check BokehPass exists in 0.160 addons** — yes, examples/jsm/postprocessing/BokehPass.js.

64. **RoomEnvironment import path** — 'three/addons/environments/RoomEnvironment.js' ✓. In r160, `new RoomEnvironment()` — constructor takes no required args (older took renderer? In r160: `constructor( renderer = null )`? Let me think... RoomEnvironment historically: `class RoomEnvironment extends Scene { constructor() {...} }` — I recall it never needed renderer; the pmremGenerator.fromScene(environment) handles it. Some versions had `constructor( renderer )` for... no, that's `DebugEnvironment`? I'll call `new RoomEnvironment()` — safe.

65. **OutputPass import** — 'three/addons/postprocessing/OutputPass.js' ✓ r160.

66. **TS strict issues to avoid**:
    - `S.watch as any` casts.
    - Unused imports — none.
    - `noUnusedLocals` not enabled by strict — fine anyway.
    - BokehPass type: `S.bokeh.uniforms` — typed as `{ [uniform: string]: IUniform }`? In @types/three r160, BokehPass has `uniforms: { [uniform: string]: IUniform }`. I'll access via (S.bokeh as any).uniforms to be safe. Actually with `strict` and if types exist, direct access fine; use `as any` defensively.

67. **`renderer.setAnimationLoop(tick)`** ✓.

68. **`S.clock.getDelta()`** — first call large; clamped.

69. **Explode animation speed**: 1.4/s → ~0.8s. ok.

70. **`explode()` when called with f while parts have parents=scene** ✓ all top-level.

71. **Pallet stones pivot-origin geometry**: 
    ```ts
    const stoneGeoA = new THREE.BoxGeometry(0.34, 0.2, 0.18);
    stoneGeoA.translate(-2.0, 0, 0.42); // relative to pallet pivot
    ```
    then mesh.position.set(PALLET.x, Y.pallet, PALLET.z); rotation.y = pallet. ✓

72. **Pallet fork group children positions local** (pivot at origin) ✓.

73. **The fork tail & roller**: fine.

74. **Engraving text position**: train bridge textAt (-3.4, -2.2) local shape coords? The texture maps shape coords directly; textAt must be in shape coordinate space (x, y=shape y = world z). Train bridge shape spans x -8.8..3.6, y -7..3. Text at (-3.4, -2.2) ✓ inside.

75. **bridgeTexture repeat for barrel bridge**: stripesPlain repeat default 1 → UV in shape units (-10..0) → texture repeats every 1 unit → stripes every 1mm — too dense! Set repeat 1/12 for all bridge textures: stripesPlain.repeat.set(1/12, 1/12), offset 0. Stripe width 90px/512 * 12mm = 2.1mm ✓ nice.

    For stripesText (train bridge): repeat 1/12 x, 1/9.6 y as computed.

76. **Plate perlage repeat**: set on the texture: perlage.repeat.set(0.1, 0.1); offset (1.18, 0.76). But the SAME texture instance used only by plate ✓.

77. **Shadow acne on plates** — bias set.

78. **`controls.maxPolarAngle = Math.PI * 0.52`** allows going slightly below; ok.

79. **`S.center` for explode** = (1, 2.2, -0.5) ✓.

80. **Order of function definitions**: all function declarations (hoisted) — main() called at bottom ✓. But `S` const at top used inside functions at call time ✓.

81. **`makeCanvasTexture` colorSpace** — for roughness-ish usage fine.

82. **Materials array for extruded plate**: ExtrudeGeometry groups: group 0 = caps (front+back), group 1 = walls. Material array [capMat, wallMat] ✓.

83. **The drum**: cylinder + teeth ring + top lid: the mainspring inside is hidden by the lid! drumTop covers it. Make drumTop a RING (annulus) so the spring is partially visible? Real barrel: closed. For visual interest, make the lid have a large circular opening (like a skeletonized barrel)? I'll make drumTop a ring with hole r 2.6 — the mainspring (outer r 3.1) still hidden mostly... spring outer radius bR-0.5 = 3.1, hole 2.6 → spring partially visible from top through the annulus gap? The lid ring covers 2.6..3.6. Spring coils from 0.5 to 3.1 — visible portion 0.5..2.6 through the hole (but arbor at center). Meh. Alternative: NO lid; the ratchet wheel sits on the arbor above the drum; spring visible from top. Realistic enough (some open barrels / it reads better). I'll skip drumTop; instead a thin ring rim at top edge for looks: torus at top rim. And ratchet wheel above. The spring visible from top — acceptable stylization, and it satisfies "mainspring" part visibly. Do it.

84. **Ratchet wheel rotation**: part of barrel rotator ✓. Click should NOT rotate ✓ separate.

85. **Click engagement visual**: click tip near ratchet teeth — position click so tip touches ratchet rim (r 2.35 at barrel). Click at (barrel.x+2.2, 3.45, barrel.z+2.6) rotated -0.7 — roughly toward ratchet edge. Fine-tune not critical.

86. **`addJewel` on groups (click, settingLever, pallet)** — now jewels are top-level; adjust addJewel to add to scene at absolute coords. I'll rewrite addJewel(parent=scene, x,y,z,name).

87. **Balance group registered once; its children not registered** — but spec wants 'balance_wheel' — the group IS the part ✓.

88. **Number of unique names**: ensure 'jewel_10' etc. unique.

89. **The `state()` hour/minute/second**: second = fourth ✓ (seconds hand on fourth arbor).

90. **`applyState` also sets hour/minute/second via rotators** — hourG? I removed hourG; hour parts individually in 'hour' rotator: [hourWheel, hourHub, cannon, hourArbor, hourHand]. But 'hour_wheel' part name — register hourWheel mesh as 'hour_wheel' ✓, cannon as 'cannon_pinion' ✓.

91. **minute_wheel part**: 'minute_wheel' = minuteWheel mesh ✓ (the motion works wheel). 

92. **crown group**: crown + ring registered as 'crown' ✓.

93. **setting_lever** group ✓.

94. **stem** ✓.

95. **bridges names**: 'barrel_bridge', 'train_bridge', 'balance_cock', 'pallet_cock', 'escape'? no escape cock. Plus 'main_plate' ✓.

96. **screws**: screw_1..screw_5 ✓.

97. **pillars**: pillar_1..6 ✓.

98. **stud** ✓.

99. **click_spring** ✓.

100. **Everything added to scene before registerPart?** registerPart only records; scene.add separately. Order fine.

Now — the phase computation must run AFTER rotators created. computePhases uses S.rotators. ✓.

One more check — **the mesh phase sign convention**: geometry built via extrudeFlat: shape (x,y) → after rotateX(π/2): (x, -z_old, y)... wait earlier I derived rotateX(π/2): (x,y,z) → (x, -z, y). Shape point (x, y, 0) → (x, 0, y). So shape y → world z ✓ (point at shape angle a: (cos a, sin a) → world (cos a, 0, sin a) → world angle a in x-z where angle measured atan2(z,x) ✓). Extrusion z∈[0,d] → world y = -z ∈ [-d, 0]; after translate(0, d/2? ...). In extrudeFlat I do rotateX(π/2) then translate(0, -d/2, 0)?? Let me redo: after rotateX(π/2), y ranges [-d, 0]. To center: translate(0, +d/2, 0) → y ∈ [-d/2, d/2]. I wrote `g.translate(0, -depth / 2, 0)` — that gives y ∈ [-1.5d, -0.5d] — WRONG. Fix: translate(0, depth/2, 0). Wait: y ∈ [-d, 0]; add d/2 → [-d/2, d/2] ✓. So translate(0, depth/2, 0). Hmm but earlier I wrote rotateX(Math.PI/2) then translate(0, -depth/2, 0) in draft — must fix to +depth/2.

    And rotation.y = α maps local angle θ → world angle θ - α (derived earlier: (cosθ,sinθ) → (cos(θ-α), sin(θ-α))). ✓ consistent with phase math (tooth at world angle k·pitch - α).

    Phase: tooth of A toward B at angle φ: need k·pitchA - α_A = φ → α_A = k·pitchA - φ. Gap of B toward A at φ+π: (m+0.5)pitchB - α_B = φ+π → α_B = (m+0.5)pitchB - φ - π. Φ = TA·α_A + TB·α_B = TA(k pitchA - φ) + TB((m+0.5)pitchB - φ - π) = 2πk - TA·φ + π(2m+1) - TB·φ - TB·π = -(TA+TB)φ + π(2m+1-TB). mod 2π: π(1-TB) if 2m even... (2m+1-TB)π mod 2π = (1-TB)π mod 2π. So Φ ≡ -(TA+TB)φ + π(1-TB) (mod 2π). My phaseForPair used `- Math.PI * (teethB - 1)` = π(1-TB) ✓. 

    Then given α_A = stateA + phA (stateA(0)=0 → α_A(0)=phA), need TB·α_B(0) ≡ Φ - TA·phA → phB = (Φ - TA·phA)/TB mod (2π/TB) ✓ as coded.

    Sanity check with a simple case: TA=TB=1, φ=0 (B directly +x of A). Φ = -(1)·0 + π(0) = 0. phA=0 → phB = 0. α_A=0: tooth of A at angle 0 → points at B ✓. α_B=0: tooth of B at angle 0 → points AWAY from A... but we need a GAP pointing at A (angle π). B's tooth at world 0; gaps at π ✓ (gap center between tooth0 and tooth1... with 1 tooth, gap at π? pitch=2π, gap center at 0.5·2π=π ✓). 

    Another: TA=2, TB=4, φ=0: Φ = -6·0 + π(1-4) = -3π ≡ π. phA=0: phB = (π - 0)/4 mod (π/2) = π/4 mod π/2 = π/4. α_B = π/4: teeth of B at π/4 + m·π/2; gap centers at π/4+π/4 + mπ/2 = π/2 + mπ/2 → gaps at π/2, π, 3π/2, 0... gap at π ✓ pointing at A. A teeth at 0 and π: tooth at 0 points at B ✓, tooth at π points away. B gap at π receives A's tooth at... A tooth at π? A's tooth at π points away from B (angle π). Hmm — mesh condition: when A tooth at φ=0 (toward B), B gap at π (toward A) ✓ satisfied. The A tooth at π is on the far side, fine. ✓.

    Great, phase math solid.

101. **BokehPass and `scene.background`**: BokehShader samples tColor — background included ✓.

102. **`S.composer.setSize` on resize** ✓; also bokeh depth RT: (S.bokeh as any).renderTargetDepth?.setSize?.(w*pr, h*pr)? EffectComposer.setSize calls pass.setSize(width, height) with setSize of composer using _pixelRatio? EffectComposer.setSize(width, height) sets _width/_height and calls pass.setSize(width * this._pixelRatio, height * this._pixelRatio)? Actually EffectComposer.setSize: `const effectiveWidth = this._width * this._pixelRatio; ... this.renderTarget1.setSize(effectiveWidth, effectiveHeight); for passes: pass.setSize(effectiveWidth, effectiveHeight)`. And BokehPass.setSize? If missing, default Pass.setSize does nothing → depth RT stays initial size. Initial size: BokehPass constructor: `this.renderTargetDepth = new WebGLRenderTarget(1, 1, ...)`? If initial 1x1 and never resized → depth 1x1 → everything blurred wrong. I MUST verify BokehPass r160 has setSize. Let me recall the source... I'm fairly confident modern BokehPass does NOT implement setSize (it creates RTs at constructor size from window?). Hmm. In the three.js example `webgl_postprocessing_dof`? I don't think that example exists... There IS an example "webgl_postprocessing_?"... The BokehPass was added ~r118 with example webgl_postprocessing_bokeh? I recall the demo uses:

    ```js
    const bokehPass = new BokehPass( scene, camera, { focus: 1.0, aperture: 0.025, maxblur: 0.01 } );
    ```

    and BokehPass constructor:
    ```js
    const width = params.width || window.innerWidth || 1;
    const height = params.height || window.innerHeight || 1;
    this.renderTargetDepth = new WebGLRenderTarget( width, height, {...} );
    ```
    Hmm not sure about that either.

    Defensive approach: in resize and at init, call:
    ```ts
    const rp = S.bokeh as any;
    if (rp.renderTargetDepth) rp.renderTargetDepth.setSize(w, h);
    ```
    with w,h = renderer drawing buffer size. Also guard uniforms nearClip/farClip:
    ```ts
    if (rp.uniforms) { rp.uniforms['nearClip'].value = camera.near; rp.uniforms['farClip'].value = camera.far; }
    ```
    Does BokehShader have nearClip/farClip? BokehShader uniforms: 'tColor','tDepth','focus','aspect','aperture','maxblur','nearClip','farClip'. Yes I believe nearClip/farClip exist and BokehPass sets them in render from camera? To be safe set them each frame.

    If BokehPass lacks renderTargetDepth (it won't), guard prevents crash.

103. **Transmission + Bokeh depth**: overrideMaterial MeshDepthMaterial — transmission objects render as depth ✓ fine.

104. **ACES + OutputPass**: renderer.toneMapping = ACESFilmic; OutputPass uses it ✓. But wait: does RenderPass into RT skip tone mapping? As discussed, three forces NoToneMapping when rendering to RT (since r152). ✓.

105. **Sprite labels with depthTest false in composer** ✓.

106. **`document.body.appendChild(renderer.domElement)`** ✓. Page has no other HTML; I add UI divs/buttons — allowed ("The page has no other HTML" means I shouldn't rely on existing HTML; adding my own UI is fine and needed for the button).

107. **`window.__watch` fields**: parts, reset, step, state, explode, paused, t? They said "Timing (window.__watch, the simulated clock): reset(), step(dt), state()..., paused (boolean)". I'll also expose t via state().t. Maybe expose `t` property too for convenience — they measure via state(). I'll add a simple `t` getter as well? Keep object literal: { t: 0, parts, reset, step, state, explode, paused } with paused defined via defineProperty getter/setter. But object literal `paused: false` then defineProperty override — fine. Actually simpler: build object then Object.defineProperty.

    Hmm — if they do `__watch.paused = true`, setter catches ✓. If they read `__watch.paused` ✓.

108. **step(dt) for large dt** — t += dt unbounded; k = floor(5t) grows; sin handles large args but precision loss for huge t — acceptable.

109. **`applyState` reads a.t for breathing** ✓.

110. **Initial `explode(0)`** before first frame ✓.

111. **`reset()` also should reset exploded?** No.

112. **Check: `S.rotators` entries store objs; phases per key** — implement rotators as: `{ key: string; phase: number; objs: THREE.Object3D[] }` and a helper `addRot(key, ...objs)` that finds or creates entry and pushes. Phases assigned after via `setPhase(key, value)`.

113. **Make sure every rotator obj has centered geometry** (rotation about own origin = axis): wheel meshes: geometry centered at origin ✓; mesh positioned at (x, planeY, z) ✓. Arbors: cylinders centered ✓. Hands: geometry built with pivot at origin? My hand shape: drawn around origin with stem at 0 — shape spans y -0.25L..L, x ±w — pivot at origin ✓; after extrude+rotate, mesh at (x, handY, z), rotation.y rotates about arbor ✓.

    Seconds hand: makeHand with small width ✓.

114. **Pallet group geometry**: children positioned relative to pivot (group at pivot, children local) ✓.

115. **Balance group**: children relative to axis ✓.

116. **Crown group**: children absolute-ish; group at origin — rotation none ✓.

117. **`registerPart` computes dir from obj.position — for groups positioned at axis (balance at (8.05,0,0.05)) dir = outward+up ✓. For plate at (0,0,0): dir = normalize((0,0,0)-(1,2.2,-0.5)) = down-ish — set explicit dir (0,-1,0) dist 2.2.

118. **Bridges explicit dirs**: up. Jewels: up small. Screws: up. Pillars: follow position (they're spread) — explicit up small.

    I'll give most static parts explicit dirs: bridges (0,1,0) dist 6; jewels (0,1,0) dist 4; screws (0,1,0) dist 3; pillars (0,1,0) dist 5; plate (0,-1,0) dist 2.2; table not a part.

    Wheels: default radial+up.

119. **Exploded view coherence**: wheels fly radially outward at their planes; arbors further out; bridges up; balance up; crown out +x. Should look good.

120. **`S.center`** used in registerPart — set before build ✓ (in S initializer).

121. **Label positions** — update to new heights.

122. **`makeWheel` returns group; but I want individual meshes registered.** Rewrite makeWheel to return { ring, hub } meshes; caller positions and registers. I'll restructure: `createWheelMeshes(name, teeth, spokes, thickness, hubR, mat)` returns group but with meshes NOT registered; then caller registers each mesh via addPart and adds to rotators. Simpler: keep makeWheel returning a Group of unregistered meshes; then a helper `splitPart(group, name)` ... overengineering. I'll just inline creation per wheel with a helper `wheelMeshes(teeth, spokes, thickness, hubR, mat)` returning THREE.Group (unregistered), then:

    ```ts
    const cw = wheelMeshes(...); cw.position.set(...); scene.add(cw);
    // register children individually:
    for (const child of cw.children) { addPart(child, uniqueName); addRot('center', child); }
    ```
    But names must be unique & meaningful: I'll register manually: addPart(cw.children[0], 'center_wheel') etc. Since makeWheel creates [ring, hub], children[0]=ring (the wheel), children[1]=hub. Register ring as 'center_wheel', hub as 'center_hub'. Fine.

123. **Pinion helper** similar: [teethMesh, collar].

124. **A note on `extrudeFlat` for hands with bevel**: hands use ExtrudeGeometry with bevel directly + rotateX(π/2) + translate — bevel extends shape plane; fine.

125. **`S.geo` shared geoms**: jewelChaton, jewelRuby, screwHead, screwSlot, screwShaft, pillar. Create in initMaterials ✓.

126. **Ruby transmission + many objects** — ok.

127. **Check imports all used**: OrbitControls, RoomEnvironment, EffectComposer, RenderPass, BokehPass, OutputPass ✓.

128. **`THREE.IObject3D`?** not needed.

129. **TS: `S.watch` typed as unknown; state() casts.** I'll type S.watch as any-ish: `watch: any` — with strict, `any` is allowed. Use `Record<string, any>`.

Let me also double check **BokehPass uniform names** in r160: BokehShader uniforms: "tColor", "tDepth", "textureWidth", "textureHeight", "nearClip", "farClip", "focus", "aspect", "aperture", "maxblur". BokehPass sets: focus, aperture, maxblur, aspect (from camera), nearClip? In BokehPass.render: `this.uniforms['nearClip'].value = camera.near; this.uniforms['farClip'].value = camera.far;`? I think yes it updates per render? Not sure — set manually each frame defensively.

Also BokehPass needs `textureWidth/height`? It has uniforms textureWidth/textureHeight set in constructor from params or window. Set via params: { width, height }? I'll pass width/height in params and also resize manually.

Alright — also **the aperture value**: BokehShader: `float factor = ( focus + viewZ );` viewZ negative in front → factor = focus - dist. `vec2 dofblur = vec2 ( clamp( factor * aperture, -maxblur, maxblur ) );` With focus≈30, dist≈30 → factor≈0; off-focus ±5mm → factor ±5 × aperture 0.0002 = 0.001 — subtle. Use aperture 0.0012, maxblur 0.006. Hmm factor*aperture with factor up to ~20 (close parts) → 0.024 clamped to 0.006. OK: aperture 0.001, maxblur 0.006.

Also **aspect** uniform: BokehPass constructor sets aspect = camera.aspect? It has `this.uniforms['aspect'].value = camera.aspect` in constructor? If not updated on resize, minor. I'll set it in resize defensively.

Now, **write the final code**. I'll be careful about:
- extrudeFlat translate sign.
- No TDZ issues: all functions are function declarations; S const at top; main() at bottom.
- Unique names.
- Exactly 17 jewels jewel_1..jewel_17.

Let me also plan **which meshes rotate** (rotators):

barrel: barrelDrum, barrelTeethRing, barrelArbor, mainspring, ratchetWheel, ratchetHub.
center: centerWheel, centerHub, centerPinion, centerArbor, minuteWheel, minuteHub, minuteHand.
hour: hourWheel, hourHub, cannonPinion, hourArbor, hourHand.
third: thirdWheel, thirdHub, thirdPinion, thirdArbor.
fourth: fourthWheel, fourthHub, fourthPinion, fourthArbor, secondsHand.
escape: escapeWheel, escapeRim, escapePinion, escapeArbor.
pallet: palletFork, stoneA, stoneB.
balance: balanceGroup (whole).

Part names (unique):
plate: main_plate
barrel: mainspring_barrel (drum), mainspring (spring), arbor (barrel arbor), ratchet_wheel, ratchet_hub? name 'ratchet_hub' — not required; fine. Hmm 'arbor' — the spec lists 'arbor' (barrel arbor). Other arbors: name them center_arbor etc.
click: click (group), click_spring, click_jewel? jewel_12.
center: center_wheel, center_hub, center_pinion, center_arbor, minute_wheel, minute_hub, minute_hand.
hour: hour_wheel, hour_hub, cannon_pinion, hour_arbor, hour_hand.
third: third_wheel, third_hub, third_pinion, third_arbor.
fourth: fourth_wheel, fourth_hub, fourth_pinion, fourth_arbor, seconds_hand.
escape: escape_wheel, escape_rim, escape_pinion, escape_arbor.
pallet: pallet_fork, jewel_8, jewel_9 (stones).
balance: balance_wheel (group), hairspring, stud, balance_jewel? jewel_10 (cock), jewel_11 (roller — top-level at balance axis? roller jewel should rotate with roller... it's a ruby on the roller; make it a child of balance group (not registered) — then not in parts. But I wanted jewel_11 in parts. Make jewel_11 top-level with pivot-origin? The roller jewel is at the roller, offset from axis — it must rotate with balance. Use the pivot-origin trick: geometry translated so origin at balance axis, mesh at balance axis, rotation.y = balance. Add to balance rotator objs. ✓
crown: crown (group), stem, jewel_13 (on stem? stem lower jewel — place at plate near stem base... actually stem goes through plate edge; place jewel_13 at (12.3, 0.25, 0.05)).
setting_lever (group), jewel_14 on it (top-level at lever pivot, rotates with lever? lever is stationary (only moves when setting) — make jewel_14 stationary, added to lever group but registered top-level at absolute pos, no rotation. But then when lever group explodes, jewel stays — fine.
  Hmm — if jewel_14 is top-level and setting_lever group explodes, they separate — fine.
bridges: barrel_bridge, train_bridge, balance_cock, pallet_cock.
screws: screw_1..screw_5.
pillars: pillar_1..pillar_6.
jewels: jewel_1..jewel_17 as planned:
  1 barrel upper (barrel bridge)
  2 center upper (train bridge)
  3 third upper
  4 fourth upper
  5 escape lower (plate)
  6 cannon lower (plate, center axis y 0.25)
  7 pallet cock
  8 stone A (rotating)
  9 stone B (rotating)
  10 balance upper (cock)
  11 balance roller (rotating, pivot-origin)
  12 click pivot
  13 stem
  14 setting lever
  15 barrel lower (plate)
  16 third lower (plate)
  17 fourth lower (plate)

Wait — jewel_6 cannon lower at center axis (center.x, 0.25, center.z) and center lower not present ✓ no clash. But hour arbor and center arbor both at center axis — the plate has one hole; two jewels stacked at same xz: jewel_6 at y 0.25 only. ✓.

Total parts count: let me count: plate 1; barrel 6 (drum, teethRing, arbor, spring, ratchet, ratchetHub); click group 1; clickSpring 1; center 7; hour 5; third 4; fourth 5; escape 4; pallet 3 (fork+2 stones); balance group 1; hairspring 1; stud 1; crown group 1; stem 1; settingLever 1; bridges 4; screws 5; pillars 6; jewels 17. Sum: 1+6+1+1+7+5+4+5+4+3+1+1+1+1+1+1+4+5+6+17 = 75. ✓ ≥40.

Now **write it**. I'll write carefully with correct three.js API usage.

Additional detail — **wheelMeshes helper**:

```ts
function wheelMeshes(teeth: number, spokes: number, thickness: number, hubR: number, mat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const rP = rOf(teeth);
  const rTip = rP + MOD * 0.85;
  const rRoot = rP - MOD * 1.05;
  const shape = gearOutline(teeth, rTip, rRoot);
  const rInner = Math.max(rRoot - 0.85, rP * 0.5);
  shape.holes.push(circlePath(hubR));
  for (let i = 0; i < spokes; i++) {
    const step = Math.PI * 2 / spokes;
    const a0 = i * step + step * 0.25;
    const a1 = (i + 1) * step - step * 0.25;
    const hole = new THREE.Path();
    hole.absarc(0, 0, rInner, a0, a1, false);
    hole.lineTo(Math.cos(a1) * hubR, Math.sin(a1) * hubR);
    hole.absarc(0, 0, hubR, a1, a0, true);
    hole.closePath();
    shape.holes.push(hole);
  }
  const ring = new THREE.Mesh(extrudeFlat(shape, thickness), mat);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(hubR, hubR, thickness * 1.3, 20), mat);
  g.add(ring, hub);
  return g;
}
```

For escape wheel (15 teeth, r 0.75): rInner = max(0.63-0.85, 0.375) = 0.375; hubR 0.26; spokes 4 — crescent holes between 0.26 and 0.375 — thin; ok. Actually escape wheel: use spokes 4, hubR 0.24.

Pinion helper:

```ts
function pinionMeshes(leaves: number, thickness: number): THREE.Group {
  const g = new THREE.Group();
  const r = rOf(leaves);
  const shape = gearOutline(leaves, r + MOD * 0.7, Math.max(r - MOD * 0.5, r * 0.55));
  shape.holes.push(circlePath(0.1));
  const teeth = new THREE.Mesh(extrudeFlat(shape, thickness), S.mats!.polished);
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.75, r * 0.75, thickness * 0.55, 14), S.mats!.steel);
  collar.position.y = -thickness * 0.8;
  g.add(teeth, collar);
  return g;
}
```

For 3-leaf cannon: r=0.15, rTip=0.22, rRoot=max(0.075, 0.0825)=0.0825 — teeth tiny but visible. OK.

**Arbors**: helper `arbor(r, h)` returns mesh.

**Positioning convention**: meshes positioned at (x, yPlane, z) where yPlane = wheel center y.

**Balances of y**: wheel thickness 0.8-1.0 → half 0.4-0.5.

Let me now also define **Y planes** cleanly:

- plate top: 0
- hourWheel: 0.8 (th 0.5)
- cannonPinion: 1.25 (th 0.5)
- minuteWheel: 1.25 (th 0.4) — same plane as cannon ✓ mesh
- barrelWheel: 2.1 (th 1.0)
- centerPinion: 2.1 (th 0.8)
- centerWheel: 2.7 (th 0.9)
- thirdPinion: 2.7 (th 0.75)
- thirdWheel: 3.3 (th 0.8)
- fourthPinion: 3.3 (th 0.75)
- fourthWheel: 3.9 (th 0.8)
- escapePinion: 3.9 (th 0.7)
- escapeWheel: 4.5 (th 0.28)
- pallet: 4.5
- balance: 5.2
- barrelBridge bottom: 3.6
- trainBridge bottom: 4.7
- palletCock bottom: 5.0
- escape? none
- balanceCock bottom: 6.45
- hairspring: 6.3
- crown/stem: 2.0

Check collisions:
- centerWheel top 3.15 vs trainBridge bottom 4.7 ✓; centerWheel vs minuteWheel: 1.05..1.45 vs 2.25..3.15 ✓.
- centerPinion (1.7..2.5) vs minuteWheel (1.05..1.45): coaxial! minute wheel r 1.8, pinion r 0.6 — plan overlap, y: 1.7 > 1.45 ✓ clear.
- barrelWheel (1.6..2.6) vs minuteWheel plan overlap? minute wheel at center (-5,-4.2) r1.8; barrel at (-5,0) r3.6; dist 4.2; 1.8+3.6=5.4>4.2 plan overlap; y: minute top 1.45 < barrel bottom 1.6 ✓.
- hourWheel (0.55..1.05) r2.2 at center; vs centerPinion bottom 1.7 ✓; vs plate ✓.
- thirdWheel (2.9..3.7) vs trainBridge 4.7 ✓.
- fourthWheel (3.5..4.3) vs trainBridge 4.7 ✓.
- escapeWheel top 4.64 vs palletCock bottom 5.0 ✓.
- balance rim (5.2±0.22) vs palletCock? pallet cock at (5.75,0.05) r~1.7; balance at (8.05,0.05) r 2.25+0.3: dist 2.3; 1.7+2.55=4.25 > 2.3 plan overlap! y: cock bottom 5.0 vs balance top 5.42 — COLLISION. Move pallet cock up? It should be near pallet (4.5). Shrink pallet cock to r 1.2 and shift toward pallet: reach x 4.55..6.95; balance edge at 8.05-2.55=5.5 — overlap 5.5..6.95! Still. Real movements: the pallet cock and balance are separated; the pallet fork is between escape and balance with cock over pallet only. Make pallet cock a small shape covering just the pallet pivot: circle r 1.0 at (5.75,0.05) + arm to pillar at (6.6, -1.8)? Balance edge: distance from balance center (8.05,0.05) to cock far point (6.75,0.05) = 1.3 < 2.55 — the cock UNDERLAPS the balance rim in plan, but y: cock at 5.0..5.9, balance rim at 4.98..5.42 — overlap! The balance rim would hit the cock.

    In real movements the balance cock is ABOVE the balance and the pallet fork is BELOW the balance, between escape and balance — the pallet cock (if any) is small and to the side. Solution: put the pallet fork support jewel on a small cock that is BELOW the balance plane and to the side: pallet cock at y=4.55 (just above pallet 4.5+0.11=4.61?) — pallet body at 4.5±0.11 → top 4.61; cock bottom 4.7, top 5.25; balance rim bottom 4.98, rim plan reaches x 5.5; cock must stay x ≤ 5.4 to avoid rim? Cock hole at pallet (5.75) with r 0.3 → cock spans 5.45..6.05 — overlaps balance plan (5.5+) at y 4.7..5.25 vs rim 4.98..5.42 → overlap region x 5.5..6.05 — collision with rim top edge... rim is a torus tube 0.3 at radius 2.25 from (8.05,0.05): nearest point to pallet cock: rim circle point toward pallet: (8.05-2.25, 0.05) = (5.8, 0.05)!! The rim itself passes right by the pallet pivot area at distance 2.25 from balance center; pallet at 2.3 from balance center — the pallet pivot is essentially ON the balance rim circle! In real watches, the pallet fork pivot is indeed near the balance rim, and the balance cock has a cutout. The pallet fork sits BELOW the balance wheel (pallet at 4.5, balance at 5.2 — 0.7 apart; rim tube half-height 0.22·0.75≈0.17 → rim bottom 5.03; pallet top 4.61 ✓ clear vertically). So the cock over the pallet pivot must be BELOW the balance rim: cock at y 4.6..5.1, and the balance rim at 5.03..5.37 in plan overlapping the cock — collision where they overlap in plan (cock x up to 6.05, rim at 5.8). 

    Fix: make the pallet cock small (r 0.9, spans 4.85..6.65 in x?? no: 5.75±0.9 → 4.85..6.65) — rim at x 5.8 z 0.05 — the rim passes through the cock footprint at (5.8, 0.05) y 5.03..5.37 vs cock top 5.1 → overlap 5.03..5.1 — 0.07 clip. Lower cock: bottom 4.65, top 5.15... still touches. Make cock thinner: depth 0.35, bottom 4.68, top 5.03 — just touching. Move pallet pivot slightly away from balance: PALLET.x = 5.6 (dist to balance 2.45; rim nearest point 8.05-2.25=5.8; cock edge 5.6+0.9=6.5 > 5.8 — still under rim. The cock will always underlap the rim unless it's small: r 0.55: spans 5.05..6.15; rim at 5.8 — still under. Hmm the rim is a circle; points of rim near pallet: rim point at angle 180° from balance: (5.8, 0.05). Any cock covering pallet (5.75) with radius ≥0.15 reaches x≥5.9 → under rim. But y-overlap: cock top must be < 5.03. Cock: bottom 4.66, depth 0.35 → top 5.01 ✓ clear of rim bottom 5.03! And pallet top 4.61 < 4.66 ✓. OK: palletCock depth 0.35, bottom 4.66, top 5.01. Jewel_7 on its bottom? Jewel goes on TOP of cock? The fork pivot jewel is in the cock: jewel at cock top? The arbor passes through the cock; jewel at the cock's upper surface? Endstones are usually on the bridge side that faces the wheel... whatever: place jewel_7 at (5.6, 5.05, 0.05) sitting on cock top. Hmm but then it's above the cock — visually a jewel on top of bridge — real jewels are inset; fine, chaton on top reads well.

    Wait, actually simpler: skip the pallet cock entirely and mount the pallet fork pivot in a small post from the plate? The fork at 4.5 needs support from below: a pillar from plate to 4.4 at the pallet pivot with a jewel. That's realistic-ish (some movements use a cock). I'll do a slim "pallet bridge": small bar from plate pillar up to 4.66 at (5.6, 0.05)... it would cross under the balance — fine, it's below rim bottom (5.03)? The bar at y up to 4.66 ✓.

    Let me do: pallet_cock = small rounded bar shape covering pallet pivot, from (4.6,-1.2) to (6.6,1.2), with hole at (5.6,0.05), bottom 4.66, depth 0.35. Plus a pillar under it at (6.3, 1.0) from plate to 4.66. Check pillar vs balance rim: rim nearest (5.8,0.05)... pillar at (6.3,1.0): distance to balance center = sqrt(1.75²+0.95²)=1.99 < 2.55 — plan under rim! y: pillar top 4.66 < rim bottom 5.03 ✓ clear. OK.

    Similarly escape arbor lower support: plate only, fine.

- balanceCock bottom 6.45 vs balance staff top 6.45 — staff pokes to jewel: staff top 6.42, jewel_10 at 6.42 on cock bottom (cock bottom 6.45, chaton at 6.4..6.55). OK.
- hairspring 6.3 vs balance top? fine.

**Balance cock shape**: covers balance (8.05,0.05) r~2.8 + arm to stud at (6.2,0.05) + pillar foot at (10.6, 2.6). Shape: blob from (5.4,-2.6) around to (11.4, 2.8)... I'll draw a rounded shape with holes: balance hole r 0.34, stud hole r 0.12 at (6.2,0.05)? The stud passes through cock? The hairspring outer end attaches to stud which is held by cock: stud from 6.3 to 6.9 through cock hole. OK hole r 0.12.

**Train bridge shape** (revised, x ≤ 2.2): covers center (-5,-4.2), third (-0.5,-4.2), fourth (-0.5,0.05):
points: (-8.6, 2.2), (-8.9, -1.0), (-7.4, -5.6), (-4.6, -7.0), (-0.8, -6.9), (1.8, -5.6), (2.2, -2.6), (1.6, 0.4), (-0.6, 2.4), (-4.0, 3.0) closed. Holes: center r0.36, third r0.32, fourth r0.32.

**Barrel bridge**: covers barrel (-5,0): from (-9.8, 3.2) to (-0.6, -3.4) with hole barrel r 0.42 and a hole/pillar at (-8.4,-2.6) r 0.3. y bottom 3.6.

Check barrel bridge vs train bridge overlap: barrel bridge bottom 3.6, train bridge bottom 4.7 — different heights; plan overlap fine (they'd intersect if overlapping in y: barrel bridge top 3.6+0.55+0.44=4.59 < 4.7 ✓ just clears).

**Screws**: on barrel bridge: (-8.4,-2.6) and (-1.6, 2.2); train bridge: (-7.8, 1.2), (1.6, -4.8); pallet cock: none; balance cock: (10.6, 2.6) screw? place screw_5 on balance cock at (10.4, 2.2) — wait that's the pillar hole; put screw at cock edge (9.8, 2.6)? The cock shape includes that area. ok.

**Pillars**: 
- pillar under barrel bridge foot (-8.4,-2.6): from plate 0 to 3.6.
- pillar under barrel bridge (-1.6, 2.2) → to 3.6.
- pillar under train bridge (-7.8, 1.2) → 4.7; (1.6,-4.8) → 4.7.
- pillar under pallet cock (6.3, 1.0) → 4.66.
- pillar under balance cock (10.6, 2.6) → 6.45.
- pillar at (-10.5, -5.5) decorative? skip; 5 pillars.

Pillar geometry: cylinder r 0.55/0.65 h scaled; position y = top - h/2.

**Crown/stem**: stem from x 11.5 to 15.3 at y 2.0, r 0.2; crown at (15.6, 2.0, 0.05) r 1.15 h 0.9 axis x. Setting lever at (12.8, 1.4, 2.6) rotated. Plate right edge x=14.6 — stem passes over plate edge; add a small tube where stem exits? skip.

Hmm wait — stem at y=2.0 but the balance rim extends to x=10.3; stem starts 11.5 ✓.

**jewel_13 stem**: at (11.8, 2.0, 0.05)? A jewel on the stem — weird; instead jewel_13 at the stem's plate bearing: the stem doesn't go through plate... Let me instead put jewel_13 on the setting lever? Already 14. Alternative: jewel_13 = crown pipe? Simplest: place jewel_13 at the lower end of the stem where it meets the movement: (11.6, 1.2, 0.05) floating — eh. Better: make the stem actually pass through a small cock/lever: the "stem tube" at the edge. I'll place jewel_13 at (12.0, 0.25, 0.05) in the plate as if the stem's lower pivot — visually it's near the stem base. Acceptable.

**Labels** update positions.

**Now write final code.** Also remember: `S.geo` created in initMaterials; helpers use S.geo!.

One more: **`gearOutline` first point moveTo logic** — my loop: for i=0, first pt (a=0, rRoot): moveTo; subsequent lineTo. The condition `i===0 && ang===a && r===rRoot` — ang===a always true for first pt; fine but fragile; simplify: track boolean.

**curveSegments for gear shapes**: straight lines only; curveSegments irrelevant. Holes use absarc → curveSegments applies ✓ (24).

**Torus for escRim**: TorusGeometry(0.6, 0.09) rotated flat ✓.

**Balance rim torus**: TorusGeometry(2.25, 0.3, 14, 56), rotateX(π/2) to lay in x-z plane, scale.y=0.75 flatten. Note: after rotateX(π/2) on geometry, scale on mesh y flattens tube ✓.

**Hairspring tube radius 0.045** — at macro visible ✓.

**Mainspring tube radius 0.09**, color brass-ish dark.

**Stud**: small cylinder r 0.09 h 0.7 at (6.2, 6.6, 0.05) + tiny block; register 'stud'.

**Balance jewel_11 (roller)**: pivot-origin box: geometry translate(0, 0, 0.5) then mesh at (BALANCE.x, Y.balance-0.55, BALANCE.z), rotation.y = balance → rolls around axis ✓. Add to balance rotator objs.

Wait — rotator objs rotate about their own origin; jewel_11 mesh at balance axis with offset geometry ✓.

**Stone A/B**: geometry translate(-1.9, 0, ±0.42)?? Let me recompute: pallet pivot (5.6, 0.05); escape at (3.9,0.05) direction -x. Stone tips at local (-1.0, ±0.35) relative pivot. Stone geometry (box 0.34,0.2,0.18) translated by (-1.0, 0, ±0.35). Mesh position (5.6, 4.5, 0.05). rotation.y = pallet ✓.

**Pallet fork group children** (local, pivot origin):
- body: box(1.9, 0.22, 0.55) at (-0.3, 4.5, 0)
- arms: box(1.15,0.18,0.3) at (-0.95, 4.5, ±0.35) rotY ∓0.35
- pivot pin: cyl r0.14 h1.0 at (0,4.5,0)
- tail: box(1.4,0.16,0.34) at (0.8,4.5,0)
- slot: box(0.45,0.3,0.12) at (1.5,4.5,0)

Check arm tips: arm center (-0.95, 0.35) rot 0.35: tip at local ≈ (-0.95-0.575·cos0.35 ∓ ..., ...) ≈ (-1.5, ±0.55) — near stones at (-1.0,±0.35)? Stones at -1.0, arms reach -1.5 — arms pass beyond stones; adjust arm length 0.8 centered (-0.75, ±0.3): tip ≈ (-1.1, ±0.45) ✓ roughly touching stones. Fine.

**Pallet rotation ±0.2** — stones swing ±0.2 rad around escape — teeth (12° steps) pass. Visually plausible.

**Now the code writing.** Also add `S.bokeh` resize handling and per-frame focus update.

Also **`renderer.outputColorSpace`** default is SRGBColorSpace in r160 ✓.

**Antialias with composer**: MSAA doesn't apply to render targets by default in WebGL2 unless using multisampled RT. EffectComposer default uses... In r160, EffectComposer creates render targets with samples: 4 if WebGL2? I recall EffectComposer sets `samples: 4`? Not by default. There's `renderer.antialias` only affects default framebuffer. With composer, edges may alias. I can set `composer.renderTarget1.samples = 4`? Hmm, or create composer with a custom RT with samples: 
```ts
const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
```
BokehPass renders depth to its own RT (no MSAA needed for depth? edges in depth affect bokeh — fine). The color RT with samples 4 gives MSAA in WebGL2 ✓. I'll do that. Note BokehPass reads readBuffer (the MSAA-resolved texture? with samples>0, three resolves to a texture — works).

Hmm, but does BokehPass's tColor = readBuffer.texture work with multisampled RT? Three handles resolve automatically when sampling. I think it works (WebGLRenderTarget with samples>0 has a resolve texture). OK.

Actually — risk assessment: if anything with composer+MSAA misbehaves, visuals suffer but no crash. Acceptable.

**BokehPass renderTargetDepth initial size**: I'll pass `width: window.innerWidth, height: window.innerHeight` in params if supported... BokehPass params: { focus, aperture, maxblur, width, height }? Not sure it reads width/height. I'll just manually setSize on the depth RT after creation and on resize:
```ts
const rp = S.bokeh as any;
if (rp.renderTargetDepth) rp.renderTargetDepth.setSize(w, h);
```
Using renderer.getSize + pixelRatio. Do it in a helper `fixBokehSize()`.

**Write the final file now.** I'll aim for clarity and correctness. Also add `window.__watch` expose.

Let me write out the state object and all functions in final form.

Also note: **`S.watch.state`** — the state function references S.watch.t; fine.

**reset()** should also be exposed as watch.reset ✓.

One more consideration: **`step` clamping** — render loop calls step(min(delta, 1/30)) when not paused ✓.

**Explode button label update**: when explodeTarget changes, update button text? Nice-to-have; skip or simple.

Let me also make sure **`applyState` runs once before first frame** (reset() does).

**Potential z-fighting**: jewels chatons on bridges — offset slightly.

**Text drawing flipY**: CanvasTexture default flipY = true, so v=0 → canvas bottom. In bridgeTexture, when computing canvas y for text: `const py = (1 - v) * s` where v = (textAt.z - minZ)/(maxZ-minZ). And u: canvas x = u*s, u = (textAt.x - minX)/(maxX-minX) ✓ (u axis not flipped).

Wait — but also the texture is applied to the bridge cap with UV = shape coords; shape y = world z? After rotateX(π/2), shape y → world z ✓, and UV generator uses shape (x,y) → u=x, v=y ✓. So v corresponds to world z ✓.

**Perlage orientation on plate**: same mapping ✓.

Now, **final check on BokehPass + OutputPass order**: composer: RenderPass → BokehPass → OutputPass. BokehPass writes to writeBuffer (or readBuffer?) — Pass base class: BokehPass needsSwap = true presumably. OutputPass reads from buffer, writes to screen with tonemap+sRGB ✓.

Also **when dof disabled (BokehPass.enabled=false)**, chain still works (bokeh skipped) ✓.

**Edge case**: `S.bokeh.uniforms` — type: in @types/three, BokehPass has `uniforms: { [uniform: string]: IUniform }`. I'll cast to any.

Alright, also the **`__ready` flag**: set after first rendered frame: in tick, after composer.render(), if !ready → set. Use a flag in S.

Let me now also decide **exact numbers for label positions** and write everything.

Also — **"paused (boolean): when true, the render loop must not call step(); it keeps rendering."** ✓.

**"The movement starts ASSEMBLED and running"** ✓ explode(0), not paused.

Let me write the code.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```

I'll now write the entire thing in one go, being careful.

Also: **gearOutline root arc between teeth** — consecutive teeth points connect with straight lines; with 15-80 teeth fine.

**Escape wheel shape**: use gearOutline(15, rTip, rRoot) with rTip = 0.75+0.085, rRoot = 0.75-0.12; hub hole 0.26; spokes 4? For escape, classic has 4 crossings; rInner = max(0.63-0.85, 0.375)=0.375; hubR 0.24; crescent holes between 0.24 and 0.375 — thin ring with 4 holes — looks ok.

Actually for small wheels, maybe solid with 3 crossings. Fine.

**Ratchet wheel**: gearOutline(26, 2.35, 2.05) hole 0.5, no spokes (solid) + hub. Real ratchets are solid-ish ✓.

**Click**: blued lever.

Let me also add a **lower plate ring / movement base**: the plate sits on table ✓.

**Shock protection on jewels** — skip.

Time to write. I'll keep functions organized per the required block order with comment dividers. Also ensure NO top-level executable statements except the S declaration and final main() call (and maybe constants). Constants are fine (they're declarations).

One concern: **`const S = {...}` uses THREE at module top** — imports hoisted ✓.

**Write it:**

Also, I realize for `registerPart` with explicit dir for groups like balance: dir = (0.15, 1, 0.05) normalized, dist ~ 8 — balance lifts up and slightly out. Good.

For **explode distances**: wheels dist = 4.5 + pos.distanceTo(center)*0.55: center-ish wheels ~ (dist ~4) → 6.7; balance (dist ~8) → 8.9; barrel bridge etc. Fine.

Also **make sure parts don't get double-registered** (e.g., balance group children not registered).

**applyState**: also rotate `stud`? No, stud stationary.

**hairspring breathing**: also slight y? no.

Let me write the final answer now. I'll be meticulous about syntax.

Additional API checks:
- `THREE.SpotLight(color, intensity, distance, angle, penumbra, decay)` ✓.
- `controls.enableDamping` ✓.
- `new THREE.WebGLRenderTarget(w, h, { samples: 4, type: THREE.HalfFloatType })` ✓.
- `EffectComposer(renderer, renderTarget)` ✓.
- `BokehPass(scene, camera, params)` ✓.
- `OutputPass()` ✓.
- `pmrem.fromScene(new RoomEnvironment(), 0.04).texture` ✓.
- `MeshPhysicalMaterial` transmission props ✓.
- `TubeGeometry(curve, tubularSegments, radius, radialSegments, closed)` ✓.
- `CatmullRomCurve3(points)` ✓.
- `CanvasTexture` ✓.
- `Sprite/SpriteMaterial` ✓.

For **jewel chaton**: cylinder r 0.34/0.38 h 0.16 gold; ruby cylinder r 0.16 h 0.22. At bridges: chaton at bridge top? I'll place jewel groups with chaton centered at given y.

For **plate jewels**: at y 0.25 (plate top 0): chaton center 0.25 → sits on plate ✓.

For **bridge jewels**: train bridge bottom ≈ 4.7 + ... wait I set bridge mesh position.y = bottom + depth/2 + bevel? I'll write makeBridge to position by bottom: mesh.position.y = bottomY + depth/2 + bevelThickness. Then jewel at bottomY - 0.35? The jewel should be at the bridge's lower face (facing the wheel): y = bottomY - 0.1. Hmm, jewels are inset in the bridge; chaton ring proud of surface. Place jewel center at bottomY - 0.05.

Wait, actually for upper jewels in bridges, the jewel faces DOWN toward the wheel. Chaton cylinder axis y — fine either way.

Train bridge bottom 4.7 → jewels at 4.62. But center wheel top at 3.15 — big gap; real movements the bridge is closer. It's fine.

Hmm, actually let me compress vertically a bit: train bridge bottom 4.55. fourth wheel top 4.3 ✓ clear 0.25.

Barrel bridge bottom 3.55 (ratchet top 3.325 ✓).

Pallet cock bottom 4.66 (pallet top 4.61 ✓).

Balance cock bottom 6.45.

OK writing now. Also the **engraving textAt** for train bridge: shape coords; text at (-3.2, -1.6).

For **stripes texture on barrel bridge & balance cock & pallet cock**: use M.bridge (stripesPlain). Set stripesPlain.repeat.set(1/12, 1/12). But M.bridge used by pillars too (cylinders — UV weird but ok).

Note: **sharing textures across materials with different repeats** — stripesPlain only used by M.bridge; stripesText separate instance ✓. perlage only plate ✓.

**Pillars material**: M.bridge (striped) or polished? Pillars usually polished steel or part of bridge — use M.steel.

Let me write everything now, final. I'll count roughly 700-800 lines. Ensure zero TS errors: careful with types (e.g., `S.mats!` since S.mats typed Record<string, THREE.Material> | null).

For the rotators: 
```ts
type RotEntry = { key: string; phase: number; objs: THREE.Object3D[] };
S.rotators = [] as RotEntry[];
function addRot(key: string, ...objs: THREE.Object3D[]): void {
  let e = S.rotators.find(r => r.key === key);
  if (!e) { e = { key, phase: 0, objs: [] }; S.rotators.push(e); }
  e.objs.push(...objs);
}
function setPhase(key: string, p: number): void {
  const e = S.rotators.find(r => r.key === key);
  if (e) e.phase = p;
}
```

applyState:
```ts
for (const r of S.rotators) {
  const ang = (a as any)[r.key] + r.phase;
  for (const o of r.objs) o.rotation.y = ang;
}
```

computePhases:
```ts
const phiBC = Math.atan2(POS.center.z - POS.barrel.z, POS.center.x - POS.barrel.x);
setPhase('center', phaseForPair(TEETH.barrel, PINION.center, phiBC, 0));
const phiCT = Math.atan2(POS.third.z - POS.center.z, POS.third.x - POS.center.x);
setPhase('third', phaseForPair(TEETH.center, PINION.third, phiCT, phaseOf('center')));
...
```
Need phaseOf helper reading rotators.

Now — writing the definitive file. I'll include careful comments. Also make sure to define `makeBridge` helper:

```ts
function makeBridge(shape: THREE.Shape, depth: number, bevel: number, capMat: THREE.Material, bottomY: number): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * 0.9, bevelSegments: 3, curveSegments: 24 });
  geo.rotateX(Math.PI / 2);
  const mesh = new THREE.Mesh(geo, [capMat, S.mats!.bridgeSide]);
  mesh.position.y = bottomY + depth / 2 + bevel;
  return mesh;
}
```
Wait: after rotateX(π/2), extrusion z∈[0,depth] → y∈[-depth,0], plus bevel extends z∈[-bevel, depth+bevel] → y∈[-(depth+bevel), bevel]. So mesh y position such that bottom = pos.y - depth/2 - bevel → pos.y = bottomY + depth/2 + bevel ✓.

Material array order for ExtrudeGeometry: group 0 = caps (front and back), group 1 = walls+bevel? Actually bevel faces belong to group 0 (caps)? In three's ExtrudeGeometry, addGroup(0, ..., 0) for lids and 1 for side walls including bevel? The bevel is part of the "side" generation? Looking at ExtrudeGeometry source: it builds `buildLidPlanes` (group 0) and `buildSideFaces` (group 1) — bevel included in side faces (the bevel segments are part of sidewall construction). Yes: bevel vertices are added in buildSideFaces. So material 1 = walls + bevel → polished bevel ✓.

**Plate** uses extrudeFlat (no bevel) with [plate, plateSide] ✓.

Now writing. Also remember **`S.geo.pillar`** unit height 1 centered at 0 → scale.y = h, position.y = center.

Also **screws on bridges** positioned at bridge top: y = bottomY + depth + 2*bevel + 0.1? screw head center at bridgeTop + 0.13. I'll compute: topY = bottomY + depth + 2*bevel.

Let me finalize numbers:
- barrelBridge: depth 0.55, bevel 0.22, bottom 3.55 → top 4.54. screws at 4.67.
- trainBridge: depth 0.55, bevel 0.22, bottom 4.55 → top 5.54. screws 5.67. jewels at 4.47.
- palletCock: depth 0.35, bevel 0.15, bottom 4.66 → top 5.31.
- balanceCock: depth 0.5, bevel 0.2, bottom 6.45 → top 7.35. jewel_10 at 6.4 (bottom face). screw_5 at 7.45? place at (10.2, 2.4)-ish on cock.

Hmm wait — balance cock top 7.35 and camera target y 2.2 — fine.

**Check train bridge vs barrel bridge plan overlap**: barrel bridge spans z -3.4..3.4 x -9.8..-0.6; train bridge x -8.9..2.2, z -7..3 — plan overlap big; heights: barrel top 4.54, train bottom 4.55 — clears by 0.01! Tight; lower barrel bridge bottom to 3.45 (top 4.44) ✓ gap 0.11. But ratchet top 3.325 < 3.45 ✓.

**Click at 3.45** vs barrel bridge bottom 3.45 — click under bridge ✓ (click pivot 3.45, body ±0.14 → 3.31..3.59 — pokes into bridge bottom 3.45?? click arm at y 3.45±0.14 = 3.31..3.59 > 3.45 — intersects bridge underside. Move click to 3.3: 3.16..3.44 ✓. Click jewel_12 at 3.3+0.35=3.65?? that's inside bridge (bottom 3.45) — the jewel should be BELOW the bridge where the click pivot is: jewel at 3.3, on a small cock? Real click pivots have a jewel in a small cock or the bridge itself. Place jewel_12 at (clickPivotX, 3.42, clickPivotZ) just under bridge bottom — chaton half-embedded — looks like it's in the bridge ✓ ok.

**Balance cock vs escape/pallet**: cock spans x 5.4..12.2 at y 6.45.. — nothing else up there ✓.

**Stud** at (6.2, 0.05): from y 6.2 to 6.9; cock hole there.

Wait — hairspring end: spiral turns 6.5, end angle = 6.5*2π = 13π → mod 2π = π → end point at angle π: (cos π * 1.85, sin π * 1.85) = (-1.85, 0) relative balance → world (8.05-1.85, 0.05) = (6.2, 0.05) ✓ matches stud position. 

**Balance cock shape** must include stud hole at (6.2, 0.05) and balance hole (8.05, 0.05), extending to pillar (10.6, 2.6).

Let me draw cock shape:
```
moveTo(5.8, -2.2)
quadraticCurveTo(5.2, 0.05, 6.0, 2.2)  // left edge curving around balance
quadraticCurveTo(6.6, 3.6, 8.6, 3.4)
quadraticCurveTo(11.4, 3.2, 11.8, 1.4)
quadraticCurveTo(12.0, -0.4, 10.8, -1.8)
quadraticCurveTo(9.2, -3.2, 7.0, -2.8)
quadraticCurveTo(5.9, -2.7, 5.8, -2.2)
```
holes: balance r 0.34 at (8.05,0.05); stud r 0.12 at (6.2,0.05). Hmm the left edge at x 5.2-6.0 — balance rim reaches x 8.05-2.55=5.5 — cock edge 5.2 < 5.5 → cock overhangs rim ✓ good (cock covers rim edge). But does cock hit pallet cock (top 5.31) — balance cock bottom 6.45 ✓ clear.

Pillar under cock at (10.6, 2.6) — inside shape? Shape at (10.6,2.6): within quad ranges ✓ roughly.

**Barrel bridge shape**:
```
moveTo(-9.8, 2.8)
quadraticCurveTo(-10.4, 0, -9.4, -3.0)
quadraticCurveTo(-8.0, -4.2, -5.2, -4.0)
quadraticCurveTo(-2.4, -3.8, -1.2, -1.8)
quadraticCurveTo(-0.6, 0.4, -1.8, 2.4)
quadraticCurveTo(-5.0, 4.0, -9.8, 2.8)
```
holes: barrel r 0.42 at (-5,0); foot hole r 0.3 at (-8.6,-2.6).

**Train bridge shape** as above.

**Pallet cock shape**:
```
moveTo(4.7, -1.1)
quadraticCurveTo(4.5, 0.05, 5.0, 1.1)
quadraticCurveTo(5.6, 1.7, 6.4, 1.3)
quadraticCurveTo(7.0, 0.6, 6.8, -0.4)
quadraticCurveTo(6.5, -1.3, 5.6, -1.5)
quadraticCurveTo(5.0, -1.5, 4.7, -1.1)
```
hole: pallet r 0.3 at (5.6, 0.05).

Check pallet cock vs balance rim: cock max x 7.0; rim nearest x 5.8 at z 0.05 — point (7.0, -0.4): dist to balance center (8.05,0.05) = sqrt(1.05²+0.45²)=1.14 < 2.55 → plan overlap; y: cock top 5.31 vs rim bottom 5.03 — OVERLAP 5.03..5.31! Shrink cock: max x 6.2: point (6.2,-0.4): dist = sqrt(1.85²+0.45²)=1.90 <2.55 still plan overlap; y overlap remains (cock top 5.31 > rim bottom 5.03). The cock is just too tall/close. Lower cock: bottom 4.62, depth 0.3, bevel 0.12 → top 4.62+0.3+0.24=5.16 > 5.03 still. top must be < 5.03: depth 0.25, bevel 0.1, bottom 4.64 → top 4.99 ✓. Thin cock 0.25+0.2=0.45 thick — fine.

Also pallet fork top 4.61 vs cock bottom 4.64 ✓.

And balance rim bottom: rim tube 0.3 scaled y 0.75 → half 0.225; rim center 5.2 → bottom 4.975. Cock top 4.99 — 0.015 gap!! Too tight; make cock top 4.9: bottom 4.62, depth 0.22, bevel 0.08 → top 4.62+0.22+0.16=5.0... let me just: bottom 4.60, depth 0.22, bevel 0.08 → top = 4.60+0.11+0.08=4.79 ✓ gap 0.185. Fork top 4.61 vs cock bottom 4.60 — 0.01 gap, tight but ok; move fork down: pallet plane Y.pallet = 4.45. Then fork top 4.56, cock bottom 4.60 ✓. And escape wheel at 4.5?? pallet should be at escape wheel plane: set Y.escapeWheel = 4.45 too, escape pinion 3.9. OK: escapeWheel 4.45, pallet 4.45.

Recompute: escape wheel top = 4.45+0.14+0.07 ≈ 4.66; cock bottom 4.60 — the cock is at pallet (5.6), escape wheel at (3.9) — plan distance 1.7; cock shape min x 4.5 — escape wheel edge at 3.9+0.85=4.75 > 4.5 — plan overlap of cock and escape wheel!! y: cock bottom 4.60 vs wheel top 4.66 — collision at overlap corner. Shrink cock shape min x to 4.85: adjust moveTo(4.85,-1.1)... and quadratic controls ≥4.7. Escape edge 4.75 — gap 0.1 ✓.

These micro-collisions are hard to perfect; I'll set reasonable values and accept tiny imperfections (macro photo, simplified).

Actually — simpler alternative: RAISE the whole escapement: put escape wheel + pallet at y 4.7 and train bridge bottom at 4.55?? conflicts. Or lower balance to 5.0 and rim bottom 4.775, giving room. Let me shift: balance Y 5.0, rim bottom 4.775; cock bottom 4.60 top 4.79 — still touches 4.775?! 4.79 > 4.775. Ugh.

Cleanest: make the pallet cock NOT extend under the balance: shape x range [4.85, 6.4]; balance rim nearest point x = 8.05-2.55 = 5.5... the rim is a CIRCLE: points of rim within the cock's x-range exist (rim passes through x 5.5..6.4 at z≈0.05). Any cock covering the pallet pivot (5.6) will be under the rim unless below 4.775. So cock top ≤ 4.75: bottom 4.58, depth 0.14, bevel 0.05 → top 4.58+0.07+0.05=4.70 ✓ gap 0.075. Thin but ok. Fork top 4.56 vs 4.58 ✓.

Fine: palletCock: depth 0.14, bevel 0.05, bottom 4.58. It'll look like a finger bridge. OK.

Alternatively — skip pallet cock; put the pallet pivot jewel in the TRAIN bridge? The train bridge is at 4.55 bottom... pallet at 4.45 — the train bridge shape could extend to cover the pallet pivot! Train bridge x up to 2.2 currently; extend a finger to (6.2, 0.05)?? It would pass over escape wheel (top 4.66) — bridge bottom 4.55 < 4.66 collision. No.

Keep the small pallet cock.

**Balance at Y.balance = 5.2** (keep), rim bottom 4.975, cock top 4.70 ✓ clear.

Staff: center 5.5, h 1.9 → 4.55..6.45. Roller at 4.35 (r 0.55 h 0.3 → 4.2..4.5); pallet at 4.45 — roller vs pallet tail: tail at 4.45±0.08=4.37..4.53; roller top 4.5 — plan: tail tip at world x 7.1 (local 1.5) z 0.05; roller edge at 8.05-0.55=7.5 — no plan overlap (7.1 < 7.5) ✓. The fork SLOT engages roller visually near 7.3..7.5 — close enough.

jewel_11 roller ruby at (0 offset z 0.5): world (8.05, 4.6, 0.55)?? on roller edge facing pallet — place at (8.05, 4.55, 0.5). It rotates with balance (pivot-origin geometry).

**Balance jewel_10** at cock bottom (8.05, 6.42, 0.05); staff top 6.45 — chaton around staff top ✓.

**Hairspring** y 6.30, collet 6.32 (on staff top area? staff top 6.45 — collet at 6.35 r 0.22 h 0.25 → 6.22..6.47 around staff ✓), spring inner r 0.35 around collet ✓.

**Stud** at (6.2, 0.05): cylinder r 0.09 from 6.15 to 6.85; cock hole r 0.12 at 6.2,0.05 ✓; stud top into cock ✓.

Now **crown/stem y**: stem at y 2.0 — near center wheel (2.7) — ok.

Alright — also **second hand length 3.0** at fourth (-0.5,0.05): tip reaches x 2.5 or z -3 — fine.

**Minute hand 3.4** from (-5,-4.2): tip z -7.6 = plate edge — ok.

**Hour hand 2.6**.

Now write the FINAL code. I'll write it out completely and carefully, then review for syntax errors.

Also, don't forget: **`S.watch` expose BEFORE reset?** order in main: build, interaction, create watch object, expose, reset, explode(0), setAnimationLoop.

Also **`state()` used by applyState in reset** — S.watch must exist before reset() called — yes set before.

Let me write:

```ts
function buildWatch(): void { ... creates everything, sets S.watch ... }
```

I'll structure main():

```ts
function main() {
  initRendererScene();
  initLights();
  initMaterials();
  buildMovement();
  initInteraction();
  const watch: Record<string, unknown> = {
    t: 0,
    parts: S.parts,
    reset: reset,
    step: step,
    state: state,
    explode: explode,
    paused: false,
  };
  Object.defineProperty(watch, 'paused', {
    get: () => S.paused,
    set: (v: boolean) => { S.paused = !!v; },
    configurable: true,
  });
  S.watch = watch;
  (window as any).__scene = S.scene;
  (window as any).__camera = S.camera;
  (window as any).__renderer = S.renderer;
  (window as any).__watch = watch;
  reset();
  explode(0);
  S.renderer!.setAnimationLoop(tick);
}
main();
```

And in tick set __ready after first render.

Now writing all of it. (Being extra careful with the long build code.)

For **addPart** default shadow: traverse set castShadow/receiveShadow — sprites not parts ✓.

One more: **`registerPart` for meshes with material arrays** — fine.

**`S.geo.pillar`** shared; pillars scale — shadows fine.

Let me also add **a few plate screws** (screw_6, screw_7) at plate corners for looks.

Also the spec says "heat-blued screws with slotted heads" ✓.

**Engraving also on barrel bridge?** just train bridge.

Final check on **`phaseForPair` mod handling**: 
```ts
let p = (raw) % period; if (p > Math.PI/teethB) p -= period; if (p < -Math.PI/teethB) p += period;
```
raw = (target - TA*phA)/TB. target in (-2π, 2π]. p could be outside [-π/TB, π/TB] by more than one period? target range 2π wide → raw range 2π/TB wide → p after % in (-period, period); adjustments bring into [-period/2, period/2]? If p > π/TB → p -= period → p ∈ (-period/2, π/TB]... hmm: p ∈ (-period, period); if p > π/TB (=period/2): p -= period → (-period/2, period/2) ✓; if p < -period/2: += period ✓. So after both, p ∈ [-period/2, period/2] ✓. Good.

**Now, is the phase maybe needing the sign flip for the PALLET?** pallet state ±0.2 — arbitrary phase 0 ✓.

Let me also double-check **rotation direction visuals**: balance sin — fine.

**Escape direction**: negative (clockwise viewed from top) ✓ whatever.

Write the code now. Also include **`S.dof` toggle B** and bokeh per-frame focus.

Also careful: **BokehPass param `aperture`** small values — fine.

Also — **`composer.setSize` on resize** and `renderer.setSize` ✓. Also `S.camera.updateProjectionMatrix` ✓.

Also **`window.addEventListener('resize')`** ✓.

I think I'm ready. Let me also compute **label positions** (y above parts):
- BARREL: (-5, 5.3, 0)
- CENTRE WHEEL: (-5, 5.3, -4.2)
- THIRD WHEEL: (-0.5, 5.3, -4.2)
- FOURTH WHEEL: (-0.5, 6.1, 0.05)
- ESCAPE WHEEL: (3.9, 6.1, 0.05)
- PALLET FORK: (5.6, 5.9, 0.05)
- BALANCE: (8.05, 7.0, 0.05)
- HAIRSPRING: (6.6, 6.8, 1.6)
- CROWN: (15.6, 4.0, 0.05)
- TRAIN BRIDGE: (-3.2, 6.4, -2.4)
- BALANCE COCK: (9.6, 8.2, -1.2)
- RATCHET & CLICK: (-2.2, 5.2, 2.6)

Sprite scale (4.4, 0.82) — might be large relative to 25mm movement; labels are annotations, fine. Maybe scale 3.6.

Now writing the complete final file. I'll review it once written for: syntax, TS strict, API misuse, name uniqueness, exactly 17 jewels.

One more architectural point: **`buildMovement` will be long**; that's fine.

Also **`addJewel` signature**: (x, y, z, name, opts?) → creates group with chaton+ruby, addPart, scene.add. For rotating roller jewel: separate handling with pivot-origin geometry — I'll create it manually in build.

Also **jewel on click (jewel_12)** at click pivot: click group at (POS.barrel.x+2.2, 3.3, POS.barrel.z+2.6) rotY -0.7 — the pivot is at group origin; jewel_12 top-level at that world pos, y 3.42 (just under bridge). But click rotates? No, click is stationary ✓.

Wait — the click pivot world pos: group position (POS.barrel.x + 2.2, 3.3, POS.barrel.z + 2.6) = (-2.8, 3.3, 2.6). jewel_12 at (-2.8, 3.42, 2.6)?? The bridge bottom is 3.45 — jewel chaton at 3.42±0.08 → 3.34..3.5 — pokes into bridge bottom 3.45 slightly — fine (inset look).

Hmm, but is the click pivot under the barrel bridge? Bridge spans x -9.8..-0.6, z -4.2..4.0 (roughly) — (-2.8, 2.6) inside ✓.

**clickSpring** at (-3.8, 3.35, 3.4)? near click. ok.

Let me also ensure the **ratchet wheel doesn't collide with center wheel**: ratchet at barrel (-5,0) r 2.35 top 3.325; center wheel at (-5,-4.2) r 4.0+ top 3.15 — plan: dist 4.2 < 2.35+4.0 — overlap; y: ratchet 2.975..3.325 vs center wheel 2.25..3.15 — OVERLAP! Ratchet too big/too high. Shrink ratchet: r 1.9 (teeth 26 → rP 1.9? gearOutline(26, 1.9, 1.65)), lower: y 2.95 → 2.775..3.125 vs center wheel top 3.15 — still overlap 2.775..3.15 in y AND plan. Hmm. The barrel arbor is LONG (extends past the barrel toward center? no—the arbor is along y at barrel axis; the ratchet sits on the barrel arbor above the barrel; the center wheel is on a DIFFERENT axis 4.2 away. Real movements: the ratchet wheel is above the barrel and the center wheel is inboard — they don't collide because the center wheel is offset. Plan distance 4.2; ratchet r 1.9 + center wheel r 4.0 = 5.9 > 4.2 → they DO overlap in plan. In reality the center wheel (r 4.0 in our scale) would overlap the barrel area — but real center wheels are ~r 4mm? Real: center wheel diameter ~ 8-9mm? Hmm, our center wheel r 4.0 (8mm diameter) vs barrel r 3.6 — in a real movement the center wheel is smaller than the barrel and sits inside its shadow... they're coaxial-ish? No — center is 4.2mm from barrel center; barrel r 3.6 → center axis is INSIDE the barrel footprint?! dist 4.2 > 3.6 — just outside. Center wheel r 4.0 extends back over the barrel (4.0 > 4.2-3.6=0.6). In real movements, wheels overlap in plan vertically separated — the center wheel is at a DIFFERENT HEIGHT than the barrel, so no collision. Our heights: barrel 1.6..2.6, center wheel 2.25..3.15 — overlap 2.25..2.6 → collision in the overlap plan region!

Fix: raise center wheel plane: centerWheel 2.9 (2.45..3.35)? still overlaps barrel top 2.6 in 2.45..2.6. Raise more: center wheel at 3.0 (2.55..3.45) — clears barrel top 2.6 ✓ (0.05 gap, tight; make 3.05). Then third pinion at 3.05, third wheel 3.65, fourth pinion 3.65, fourth wheel 4.25, escape pinion 4.25, escape wheel 4.75, pallet 4.75, balance 5.45, ... everything shifts up ~0.35. And ratchet at 2.95 vs center wheel (center at (-5,-4.2), ratchet at (-5,0)): plan overlap region exists; y ratchet 2.775..3.125 vs center wheel 2.6..3.5 — OVERLAP again!! The ratchet (on barrel arbor, above barrel) vs center wheel — in REAL movements, does the ratchet collide with the center wheel? The center wheel is at a lower height than the ratchet? Real: barrel arbor is between plate and the train; the ratchet is on top of the barrel; the center wheel meshes with the barrel?? NO — the barrel meshes with the center PINION? In our model barrel (72) meshes center pinion (12) — center pinion at barrel plane 2.1. The center WHEEL is above its pinion. The ratchet is on the barrel arbor ABOVE the barrel — but the center wheel is on the CENTER arbor, 4.2mm away, at a height above the center pinion. For no collision: center wheel bottom > ratchet top OR plan separation. Real movements solve this by having the ratchet wheel smaller and the center wheel further... whatever — simplest: put the ratchet BELOW? No. 

Solution: make the barrel arbor end at the ratchet which sits at height between barrel top and center wheel bottom: barrel top 2.6; center wheel bottom 2.6 (if center wheel at 3.05, bottom 2.6). Ratchet at 2.75 (2.575..2.925)?? overlaps center wheel bottom 2.6 in plan-overlap region. The plan overlap: ratchet r 1.9 around (-5,0); center wheel r 4.0 around (-5,-4.2): the overlap annular region is where distance to both centers < radii: it's a crescent near (-5, -1.0)..(-5,-3.8)? Points within 1.9 of (-5,0) AND within 4.0 of (-5,-4.2): the crescent around z -1.9..-2.1... e.g., point (-5,-1.9): dist to barrel 1.9 ✓, dist to center 2.3 < 4 ✓ — yes crescent exists. So any ratchet at y overlapping center wheel's y-range collides.

Real watch solution: the ratchet wheel is on the barrel arbor and the center wheel is BELOW the ratchet? No... In real movements the barrel's ratchet is up against the barrel bridge, and the center wheel is in the same height range as the barrel, NOT above it. The center wheel's plane ≈ barrel's plane (they're both "bottom" wheels; the pinions are what mesh across). Wait — in our model the barrel MESHES the center pinion: barrel wheel plane = center pinion plane. The center wheel is on the same arbor ABOVE the pinion. The ratchet is on the barrel arbor ABOVE the barrel. So ratchet and center wheel are both "one level up" — in real movements they coexist: the center wheel is on the center arbor; the ratchet on the barrel arbor; their heights: the center wheel top is below the ratchet? Real 6497: the ratchet wheel sits at about the same height as the center wheel, and they're arranged so they don't touch (different radii positions). The barrel arbor is SHORTER than the center arbor: the ratchet is at maybe 60% of the way up; the center wheel is at ~75%. So: barrel wheel 1.6..2.6; ratchet at 2.75..3.0 (r 1.9); center pinion 2.1 (mesh with barrel ✓); center wheel at 3.15 (2.7..3.6)?? Then ratchet top 3.0 vs center wheel bottom 2.7 — overlap again in the crescent.

OK the real geometry: the crescent overlap exists in PLAN; to avoid collision the y-ranges must be disjoint: ratchet top ≤ center wheel bottom. Set: center wheel bottom 3.2 (center wheel 3.2..4.1, th 0.9); ratchet top 3.1 (ratchet 2.85..3.1, r 1.9). Gap 0.1 ✓. Then third pinion at 3.2, third wheel 3.8, fourth pinion 3.8, fourth wheel 4.4, escape pinion 4.4, escape wheel 5.0, pallet 5.0, balance 5.7, hairspring 6.75, cock 7.1... getting tall but fine — it's a stylized macro.

But wait — train bridge must be above fourth wheel top 4.8 → bridge bottom 5.0. And center wheel top 4.1 vs train bridge 5.0 ✓. Third wheel top 4.2 ✓.

Barrel bridge bottom: above ratchet 3.1 → 3.3; top 4.08. Train bridge bottom 5.0 — big gap between bridges (4.08..5.0) — arbors visible — fine, realistic-ish.

Hmm, but now the center wheel (3.2..4.1) vs train bridge bottom 5.0 — the center arbor visible 4.1..5.0 ✓.

Pallet cock: above pallet (5.0): fork top 5.11; cock bottom 5.15, top 5.15+0.14+0.1=5.39; balance rim bottom: balance 5.7 - 0.225 = 5.475 ✓ gap 0.085. Tight but ok. Balance 5.7, rim top 5.925, staff 5.9..? staff center 6.1 h 1.9 → 5.15..7.05; collet 6.9; hairspring 6.85; cock bottom 7.1, top 7.8.

Let me recompute all Y:
- hourWheel 0.8, cannonPinion 1.25, minuteWheel 1.25
- barrelWheel 2.1 (1.6..2.6)
- centerPinion 2.1 (1.7..2.5)
- centerWheel 3.2 (2.75..3.65)
- thirdPinion 3.2 (2.825..3.575)
- thirdWheel 3.8 (3.4..4.2)
- fourthPinion 3.8 (3.425..4.175)
- fourthWheel 4.4 (4.0..4.8)
- escapePinion 4.4 (4.05..4.75)
- escapeWheel 5.0 (4.86..5.14)
- pallet 5.0 (4.86..5.14)
- balance 5.7
- barrelBridge bottom 3.3 (top 4.08)
- trainBridge bottom 5.0 (top 5.88)
- palletCock bottom 5.15 (top 5.39)
- balanceCock bottom 7.1 (top 7.9)
- hairspring 6.85, collet 6.9, staff 5.15..7.05
- crown/stem y 2.2

Check escape wheel (4.86..5.14) vs train bridge bottom 5.0: escape at (3.9,0.05); train bridge x ≤ 2.2 — no plan overlap ✓.

Pallet cock (x ≤ 6.4) vs balance rim (nearest x 5.5, bottom 5.475): cock top 5.39 ✓ gap 0.085.

Balance group registered; its dir up.

Camera target (1, 2.6, -0.5); camera pos (17, 16, 15).

Labels adjust y.

Also **hour hand 4.35 → now minute hand at 5.0+?** minute hand on center arbor above everything: y 5.6; hour hand 5.3? But train bridge top 5.88 — hands below bridge?? Hands should be ABOVE bridges (they're on the dial side). Minute hand at 6.2, hour hand 5.9? They'd be above the train bridge (top 5.88) — minute hand 6.2 ✓, hour 5.95. But then hour hand (5.95) vs minute hand (6.2) — coaxial stacked ✓. And center arbor must reach 6.2: center arbor h: from 0 to 6.3. Third/fourth arbors into train bridge (5.0..5.88): third arbor to 5.9, fourth to 5.9 ✓.

Wait, but the minute hand at 6.2 and balance cock at 7.1 — fine.

Hmm, hour hand at 5.95 ABOVE train bridge top 5.88 ✓.

Seconds hand on fourth arbor: above fourth wheel, below train bridge? Real seconds hand is on the fourth arbor, often under the bridge or on top. Put it at 4.95 (above fourth wheel top 4.8, below bridge bottom 5.0) ✓.

**Cannon pinion/hour wheel**: hour wheel 0.8, cannon 1.25, hour hand 5.95 on hour arbor (from 0 to 6.0). Center arbor 0..6.3. Both coaxial — visually two concentric staves ✓.

**Ratchet** at 2.85..3.1 r 1.9 — vs barrel bridge bottom 3.3 ✓.

**Click** at 3.0 (under bridge 3.3): 2.86..3.14; click tip touches ratchet edge (r 1.9 at y 2.85..3.1): click tip at y ~3.0 near ratchet rim — position click group at (barrel.x + 1.9·cos(a)... let me place click pivot at (-3.3, 3.0, 1.6), arm pointing toward barrel center with tip at r 1.95. I'll compute: direction from pivot to barrel center: (-5+3.3, 0-1.6) = (-1.7,-1.6), angle atan2(-1.6,-1.7) ≈ -2.38 rad. Set click.rotation.y = -2.38 + π/2? My click arm extends along +x local. To point toward barrel: local +x should aim at barrel center: rotation.y such that rotated +x = direction (cos θ, sin θ) in x-z with θ = atan2(dz,dx) = atan2(-1.6, -1.7) ≈ -2.38. World angle of local +x after rotY α: angle = -α (since local (1,0) → (cos α, -sin α) → world angle -α). Want -α = θ → α = -θ = 2.38. Set click.rotation.y = 2.38. Arm length: pivot at distance |(-1.7,-1.6)| = 2.33 from barrel center; ratchet r 1.9 → arm from pivot to ratchet edge ≈ 2.33-1.9 = 0.43 + tip. Arm box(1.6,0.28,0.7) centered at local x 0.5 → spans -0.3..1.3; tip at 1.3 → world distance from pivot 1.3 → reaches 2.33-1.3=1.03 from center — inside ratchet (1.9)?? The tip would penetrate the ratchet teeth. Arm should END at ~1.95 from center: tip local x = 2.33-1.95 = 0.38?? That makes a tiny arm. Move pivot further: pivot at (-2.6, 3.0, 2.4): dist to center = sqrt(2.4²+2.4²)=3.39; arm length 3.39-1.95=1.44: arm box(1.5,0.28,0.7) center x 0.55 (spans -0.2..1.3), tip box at 1.45. rotation: direction (-2.4,-2.4) θ=atan2(-2.4,-2.4)=-2.356; α=2.356. Click group at (-2.6,3.0,2.4) rotY 2.356. Is (-2.6,2.4) under barrel bridge (spans x -9.8..-0.6, z -4.2..4)? ✓. jewel_12 at (-2.6, 3.18, 2.4) (bridge bottom 3.3; chaton 3.18±0.08 → 3.1..3.26 ✓ below).

clickSpring: torus at (-3.6, 2.95, 3.2) rotated flat — pushing click. ok.

**Now write.** Also remember **`Y` object update**.

Also **`POS`** unchanged.

Also — **`makeHand` geometry**: shape in x-y, extrude depth thick along z, rotateX(π/2) → shape y → world z; bevel adds ±; translate to center? I translate(0, thick/2, 0)?? After rotateX(π/2), z∈[0,thick] → y∈[-thick,0]; translate(0, thick/2, 0) → centered ✓. But bevel extends z∈[-bev, thick+bev] → y∈[-thick-bev, bev]; after translate: [-thick/2-bev, thick/2+bev] ✓ centered-ish.

Hand pivot: shape drawn with stem at origin, length toward +y(shape) → +z world. rotation.y rotates ✓.

**Seconds hand**: makeHand('seconds_hand', 3.0, 0.14, 0.08).

OK — writing the final file NOW, complete. I'll do a careful mental syntax pass at the end.

Also, one thing: **`S.rotators` type** — define interface at top.

Also **`explode` for hands**: they're parts too ✓ fly off.

Also — **`registerPart` must be called AFTER position set** ✓ I'll set positions before registering.

Also for **children groups (click, crown, settingLever, balance)**: register the group; children not registered. But click group children include... fine.

**Balance group children**: rim, inner, staff, roller, rollerJewel, collet, 4 screws. rollerJewel is a ruby — extra. OK.

Let me make sure **jewel count exactly 17** and names jewel_1..jewel_17:
1 barrel upper (barrel bridge)
2 center upper (train bridge)
3 third upper
4 fourth upper
5 escape lower (plate)
6 cannon lower (plate center axis)
7 pallet cock
8 stone A
9 stone B
10 balance upper (cock)
11 roller (rotating)
12 click
13 stem
14 setting lever
15 barrel lower (plate)
16 third lower (plate)
17 fourth lower (plate)

✓ 17.

**Part name uniqueness check**: main_plate, mainspring_barrel, mainspring, arbor, ratchet_wheel, ratchet_hub, click, click_spring, jewel_12, center_wheel, center_hub, center_pinion, center_arbor, minute_wheel, minute_hub, minute_hand, hour_wheel, hour_hub, cannon_pinion, hour_arbor, hour_hand, third_wheel, third_hub, third_pinion, third_arbor, fourth_wheel, fourth_hub, fourth_pinion, fourth_arbor, seconds_hand, escape_wheel, escape_rim, escape_pinion, escape_arbor, pallet_fork, jewel_8, jewel_9, balance_wheel, hairspring, stud, jewel_10, jewel_11, crown, stem, jewel_13, setting_lever, jewel_14, barrel_bridge, train_bridge, balance_cock, pallet_cock, screw_1..5,6?, pillar_1..5, jewel_1,2,3,4,5,6,7,10,11,12,13,14,15,16,17. All unique ✓.

Wait jewel_10 and balance... jewel_10 on cock, jewel_11 roller — unique ✓.

Screws: screw_1..screw_6 (barrel bridge 2, train bridge 2, balance cock 1, plate 1).

Now — **writing**. Final answer will be one code block. Let me write it fully.

```ts
// full code
```

I'll write it out and double-check bracket balance mentally section by section.

Also note: **`THREE.MathUtils`** not needed.

Potential TS strict pitfalls:
- `S.mats!.ruby` etc — fine.
- `as const` not needed.
- Unused variable `e` in keydown? no.
- `for (const [px, pz, top, name] of pillarPositions)` — destructuring tuple ✓ types inferred.

Also **`renderer.domElement` style**: maybe position fixed? body margin default — canvas inline; fine. Add `renderer.domElement.style.display='block'` to avoid scrollbars.

Also **`document.body.appendChild(renderer.domElement)`** before UI — order irrelevant.

Let me also handle **`S.bokeh` uniforms focus update** with existence guard.

Final: write code.

Actually one more important check — **`extrudeFlat` translate sign** (critical): 

```ts
function extrudeFlat(shape, depth, curveSegments = 24) {
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, curveSegments });
  g.rotateX(Math.PI / 2);
  g.translate(0, depth / 2, 0);
  return g;
}
```
rotateX(π/2): (x,y,z)→(x,−z,y). Extrude: z∈[0,depth] → y∈[−depth,0]. translate +depth/2 → y∈[−depth/2, depth/2] ✓ centered. Shape point (x,y,0)→(x,0,y) ✓.

And **beveled bridge**: ExtrudeGeometry with bevel: z∈[−bev, depth+bev] → y∈[−(depth+bev), bev]; position.y = bottomY + depth/2 + bevel → bottom = bottomY ✓.

**Hands**: same as extrudeFlat but with bevel — write separately.

Now writing the answer. Given length constraints, I'll be efficient but complete. Let me draft the entire file:

(I'll write it in the final answer directly, carefully.)

A few more small decisions:
- `S.geo.pillar = new THREE.CylinderGeometry(0.5, 0.62, 1, 14)`.
- Pillar positions/heights: 
  - p1 (-8.6, -2.6) top 3.3 (barrel bridge foot)
  - p2 (-1.6, 2.2) top 3.3
  - p3 (-7.8, 1.2) top 5.0
  - p4 (1.6, -4.8) top 5.0
  - p5 (6.3, 1.0) top 5.15 (pallet cock)
  - p6 (10.6, 2.6) top 7.1 (balance cock)
  pillar mesh: scale.y = top + 0.2 (into plate), position.y = top/2 - 0.1... let me: height h = top + 0.2; center y = (top - 0.2)/2 + ... simpler: position.y = top/2 - 0.1 + ... I'll do: mesh.scale.y = h; mesh.position.y = (top - 0.2)/2 + 0.1? Overcomplicating: geometry height 1 centered 0 → scaled to h → spans ±h/2. Want spans -0.2..top: h = top+0.2; center = (top-0.2)/2 = top/2 - 0.1. ✓ position.y = top/2 - 0.1.

- Bridge screws: on barrel bridge top 4.08: screw y = 4.08+0.13=4.21 at (-8.6,-2.6)?? that's the foot hole — screw there covers hole ✓ nice. And (-1.6, 2.2). Train bridge top 5.88: screws at (-7.8,1.2) and (1.6,-4.8), y 6.01. Balance cock top 7.9: screw_5 at (10.2, 2.2)? on cock ✓ y 8.03. Plate screw_6 at (-10.5, 5.5), y 0.13; screw_7 at (13.0, -5.5).

- **train bridge hole for center arbor r 0.36** — center arbor r 0.17 ✓.

- **cannon pinion r 0.15** leaves 3 → rOf(3)=0.15 ✓.

- **hour wheel teeth 48 r 2.2** — check collision: hour wheel at (−5,−4.2) r 2.2+0.15 teeth → 2.35; vs center pinion (r 0.6 at 2.1±0.4=1.7..2.5): y hour wheel 0.55..1.05 ✓ clear. vs minute wheel r 1.8+0.085 at 1.05..1.45: hour wheel top 1.05 — touching! hour wheel 0.8 (0.55..1.05), minute wheel 1.25 (1.05..1.45) — coplanar touch at 1.05 — they're coaxial (both at center axis) — stacked wheels touching = fine (like real stacked wheels). Actually they're both centered at center axis: hour r 2.2, minute r 1.8 — the minute wheel sits ON TOP of the hour wheel edge?? Coaxial stacked: minute wheel above hour wheel — visually fine (like a stack). But cannon pinion at 1.25 r 0.15 also on hour arbor — between them? cannon 1.25 (1.0..1.5) overlaps minute wheel (1.05..1.45) — coaxial, cannon r 0.15 inside minute hub hole 0.4 ✓ no collision (cannon passes through minute wheel's center hole!). Realistic! cannon pinion meshes minute wheel teeth: cannon at radius 0 from axis, minute wheel teeth at r 1.8 — THEY DON'T MESH (coaxial!). 

  ARGH. The motion works again. OK — final answer for motion works: I will NOT mesh them visually. The cannon pinion will be coaxial beside... no. Let me think about what's physically possible: gear meshing requires parallel axes at distance = r1+r2. The hour wheel must rotate at minute/12. The ONLY clean way with coaxial hour hand: the hour wheel is coaxial with the center arbor, and it's driven by a pinion on the center arbor?? No — a gear on the center arbor driving a coaxial hour wheel is impossible (same axis).

  Real mechanism (now I finally remember correctly): The minute wheel is on the CENTER arbor. It meshes with a pinion on the HOUR WHEEL's arbor — and the hour wheel's arbor is NOT coaxial with the center arbor! The hour wheel is offset, and the hour HAND is on the cannon pinion... no, the hour hand must be coaxial with the minute hand on the dial.

  Truth: The cannon pinion is coaxial with the center arbor (it's the hour hand arbor, sitting inside/on the center arbor). The cannon pinion meshes with the minute wheel?? The minute wheel is on the center arbor — coaxial with cannon — impossible again!

  Let me actually recall the 6497 motion works photo: Under the center wheel, there's the cannon pinion (small, with the hour hand), and the minute wheel... In the 6497, the MINUTE WHEEL is on the FOURTH arbor?? No...

  OK here's the real deal (I'm confident now): The motion works: the center arbor carries the minute wheel at its lower end. The minute wheel meshes with a pinion fixed to the HOUR WHEEL. The hour wheel is NOT coaxial with the center arbor — it's a separate wheel in the plane below. The hour wheel's arbor carries the CANNON PINION at its upper end; the cannon pinion is a friction fit on the... no — the cannon pinion IS fixed to the hour wheel, and the cannon pinion's arbor passes through a bearing in the plate; the hour hand is fixed to the cannon pinion; the cannon pinion rotates freely on a FIXED arbor?? No — the cannon pinion is the hour arbor.

  The actual constraint: hour hand arbor must be coaxial with center arbor (dial). The hour hand arbor = cannon pinion. The cannon pinion must be driven at 1/12. It meshes with the minute wheel — but the minute wheel is on the center arbor (coaxial with cannon) — IMPOSSIBLE. Therefore the minute wheel is NOT on the center arbor in the way I think... 

  Resolution: The minute wheel is on the center arbor, and it meshes a pinion on a THIRD shaft; that shaft carries the hour wheel... no, that gives 1/12 via two stages: minute wheel → pinion on intermediate shaft → wheel on hour arbor. The intermediate shaft is a real thing! In many movements the motion works is: center arbor → minute wheel → pinion → hour wheel... with the hour wheel coaxial via... the hour wheel is on the hour arbor which IS the cannon pinion arbor — and that arbor is COAXIAL with the center arbor only at the DIAL; but mechanically the cannon pinion is a separate parallel axis?? No — the cannon pinion is literally on the center axis.

  I give up on exact mechanics — VISUAL solution: place the motion works as a decorative coaxial stack: hour wheel coaxial under the center wheel, cannon pinion coaxial, and DON'T show any mesh between them (the 12:1 is in the simulation). The spec's requirement is that "the motion works, 12:1, drive the hour hand" — i.e., the hour hand turns at minute/12 — satisfied by the simulation. The visual mesh between minute wheel and cannon pinion is impossible coaxially; omit it. To make it look mechanical, I'll add a thin "motion works bridge" over the cannon pinion. Fine.

  So: remove the meshing idea; keep minute_wheel (on center arbor, decorative, turns at center speed — realistic! the minute wheel DOES turn at center speed in real movements), cannon_pinion + hour_wheel on the hour arbor (turn at hour speed), all coaxial. 

- **hour hand at 5.95, minute hand at 6.25** — wait, hour hand should be BELOW minute hand: hour 5.95, minute 6.25 ✓. But hour hand (5.95) vs train bridge top 5.88 — 0.07 gap ✓.

Hmm, actually — the hour hand at 5.95 and minute at 6.25: when exploded they separate anyway.

- **center arbor**: from 0 to 6.35 (h 6.35, center 3.175).
- **hour arbor**: 0 to 6.0 (h 6.0, center 3.0), r 0.13.
- **third arbor**: 0..5.9 (h 5.9 center 2.95) r 0.15.
- **fourth arbor**: 0..5.9 r 0.15.
- **escape arbor**: 0..5.3 r 0.13.
- **barrel arbor**: 0..3.2 (h 3.2 center 1.6) r 0.22. Ratchet at 2.85..3.1 on it ✓ top 3.1 < arbor top 3.2 ✓.

- **center pinion** at 2.1: meshes barrel (2.1) ✓.

Now — **the escape wheel and pallet at 5.0; balance at 5.7** — the pallet fork pivot jewel_7 on pallet cock at 5.15+... fork pivot pin top 5.14; cock bottom 5.15; jewel_7 at (5.6, 5.22, 0.05) on cock top? The jewel should be at the pivot — chaton on cock top surface ✓.

**Balance jewel_10** at (8.05, 7.05, 0.05) — cock bottom 7.1; chaton at 7.05 (7.0±0.08... chaton h 0.16 → 6.97..7.13) — pokes into cock bottom slightly ✓ inset look. Staff top 7.05 ✓ meets it.

**hairspring 6.85** vs staff: collet at 6.9? staff top 7.05 — collet around staff at 6.9 (r 0.22 h 0.3 → 6.75..7.05) ✓; hairspring y 6.85 around collet ✓; cock bottom 7.1 ✓ clear.

**Stud** at (6.2, 0.05): cylinder r 0.09, from 6.7 to 7.15; cock hole at (6.2,0.05) r 0.14; stud top 7.15 into cock ✓. But hairspring outer end at (6.2, 0.05, 6.85) — stud passes through spring end ✓.

Wait — hairspring end angle: turns 6.5 → end angle 13π ≡ π → end at (-1.85, 0) relative → (8.05-1.85, 0.05) = (6.2, 0.05) ✓.

**Balance cock shape** must cover (6.2,0.05) and (8.05,0.05) with the finger to (10.6,2.6). My earlier shape ok; add stud hole r 0.14 at (6.2,0.05).

Alright. **NOW WRITE.**

Also — I must not forget: **`S.geo` shared geometries** used by addJewel/addScrew — created in initMaterials ✓ called before buildMovement ✓.

Also **`makeLabel`** uses document canvas ✓.

Also **`initInteraction`** creates UI ✓.

Also **`tick`** — `S.clock.getDelta()`; `S.controls.update()`; `S.composer.render()`; set __ready.

Also **`S.bokeh.enabled = S.dof`** each frame ✓.

Let me also double check **BokehPass constructor param names**: `{ focus, aperture, maxblur }` ✓ (and it reads `window.innerWidth` for RT size? if it creates RT at 1x1 default and never resizes... I'll explicitly setSize on it).

Hmm, actually now I really recall the r160 BokehPass source:

```js
constructor( scene, camera, params ) {
  super();
  this.scene = scene;
  this.camera = camera;
  const focus = ( params.focus !== undefined ) ? params.focus : 1.0;
  const aperture = ( params.aperture !== undefined ) ? params.aperture : 0.025;
  const maxblur = ( params.maxblur !== undefined ) ? params.maxblur : 1.0;
  this.renderTargetDepth = new WebGLRenderTarget( 1, 1, { type: HalfFloatType } ); // ??? 
  ...
}
```

I genuinely can't recall whether it sizes from window. My defensive resize handles it either way: set renderTargetDepth size to drawingBufferSize on init and resize. If the pass has setSize, EffectComposer calls it; if not, my manual call covers it. But note: EffectComposer.setSize is only called on resize; initial size: composer constructor sizes RTs from renderer size; passes' setSize not called initially? EffectComposer constructor calls... it doesn't call pass.setSize initially I think. So manual initial fix needed ✓ I'll call fixBokehSize() after creation and in resize.

Also **BokehPass might need `needsSwap`** — default true from Pass? Pass base: needsSwap = true. BokehPass sets `this.needsSwap = true`? If it writes to readBuffer and needsSwap false, OutputPass might read the wrong buffer... The example usage works in three's examples, so trust it.

OK writing final code now. For real this time. I'll also add small **"ETA/Unitas 6497" engraving on barrel bridge**? Just train bridge per spec.

Also, **perlage texture on plate with material array**: cap material gets map; the bottom cap also gets perlage — fine.

Let me also set **`M.plate.map.repeat`** — set on the texture: perlage.repeat.set(0.09, 0.09); perlage.offset.set(0.95, 0.68)? With repeat 0.09, one texture tile = 11.1mm; plate x span 26.4 → covers 2.4 tiles ✓. offset arbitrary 0.3.

Hmm — UV = shape coords (x from -11.8 to 14.6): u = x*0.09 + 0.3 → range -0.76..1.61 ✓ wraps.

**stripesPlain.repeat.set(0.08, 0.08)** → tile 12.5mm; stripe band 90px/512*12.5 = 2.2mm ✓.

**stripesText**: repeat (1/12, 1/9.6), offset computed.

Now writing!

After writing, I'll do a review pass for:
1. Balanced braces/parens.
2. All referenced names defined.
3. TS strict compliance.
4. API correctness.

Given the huge size, I'll keep the code as tight as reasonable while complete.

One more: **`state()` return** must include exactly the specified keys; I'll return an object with all.

**`watch.step`** = step function ✓; **`watch.reset`** ✓; **`watch.state`** ✓; **`watch.explode`** ✓; **`watch.paused`** getter/setter ✓.

Also expose `watch.t`? state().t covers. I'll also make `t` a getter for convenience. Eh — keep simple: include `t` as plain property updated in step? If someone reads watch.t directly it'd be stale... I'll defineProperty t getter reading S.watch internal. Actually S.watch IS the object; store time in a closure variable `let simT = 0` inside module? The state reads S.watch.t... Let me store time in S.time instead, and watch.t as getter. Cleaner:

```ts
let simTime = 0; // module-level? "single state object" — put in S: S.time.
```
S.time = 0. state() uses S.time. step(dt){ S.time += dt }. reset(){ S.time = 0 }. watch.t getter → S.time. 

Write now.

Also careful: **`S.watch` typed** — I'll type as `any` to avoid TS friction: `watch: any`.

Final code below. Let me also make sure I don't use `THREE.sRGBEncoding` (removed) — use colorSpace API ✓.

For **renderer.physicallyCorrectLights** — r160 default useLegacyLights = false ✓ intensities in physical units-ish; directional intensity 3 fine.

Writing the answer now. I'll write ~850 lines. Ensure the last line is `main();`.

Also — the required comment dividers for block order. I'll include them.

Let me think about **`gearOutline` performance**: 80 teeth × 8 pts = 640 points + holes — fine.

**One more check — `circlePath` uses absarc(aClockwise=true)** — holes should be opposite winding; three handles holes regardless of winding (it checks/reverses). ✓.

**`shape.holes.push(circlePath(...))`** ✓.

Also for **wheel with spokes where rInner ≈ hubR** (escape wheel: rInner 0.375, hubR 0.24) — crescent holes thin but valid.

For **minute wheel 36 teeth rP 1.8: rTip 1.885, rRoot 1.695; rInner = 1.695-0.85=0.845; hubR 0.4** ✓.

**hour wheel 48: rP 2.4? rOf(48)=2.4** — I said 2.2 earlier with teeth 48 → rOf gives 2.4. Use teeth 44 → r 2.2. Whatever: hourShape = gearOutline(44, 2.2+0.08, 2.2-0.1), hubR 0.35.

**ratchet 26 teeth rP 2.05?** gearOutline(26, 1.9, 1.65) — teeth count vs radius mismatch is fine visually (it's a ratchet). Actually keep consistent: ratchet = gearOutline(30, 1.9, 1.68), hole 0.45.

OK writing!

Actually, also need to double-check **`phaseForPair` usage for barrel→center**: TA=72 (barrel teeth), TB=12 (center pinion leaves) ✓.

And **center→third**: TA=80, TB=10 ✓. third→fourth: TA=75, TB=10 ✓. fourth→escape: TA=80, TB=8 ✓.

Now the final code:

I'll now write it completely, then mentally lint.

(Also add `S.labelSprites` maybe not needed.)

Also — **button for explode should also reflect state**; skip.

Let me write.

```ts
/* ============ 1. STATE & HELPERS ============ */
...
```

I'll produce the final answer directly with care. During writing I'll keep checking each function.

Note about **`S.geo!.jewelChaton`** etc — defined in initMaterials ✓.

Also **`makeBridge`** uses S.mats — defined ✓.

Also **`addPart`** sets `obj.name = name` — for groups with children, children keep their own names (default '') — unique names requirement is for parts array entries ✓. But to be safe, unnamed children are fine.

Also **`registerPart` shadow traverse** — sets castShadow on all descendant meshes ✓.

Also — **sprites**: not in parts ✓.

Also — **`S.parts` used for watch.parts** ✓.

Let me also add **`window.__watch.parts` uniqueness** — guaranteed by careful naming.

FINAL WRITE:

I also want to double check the **BokehPass `uniforms` access**: `(S.bokeh as any).uniforms` — if undefined, guard.

And **`S.bokeh.renderTargetDepth`** — guard.

Also in tick: `if (S.bokeh) { S.bokeh.enabled = S.dof; ... }`.

Write!

After the code, review checklist:
- imports ✓
- no `any` errors (any is fine)
- all functions defined before main() call (hoisting handles)
- main() at very bottom ✓

Let me also make sure the file has **no `console.log`** noise — fine to include none.

One last thing: **`THREE.Clock`** autoStart — getDelta first call returns time since construction; fine.

And **`renderer.setAnimationLoop(tick)`** — tick receives no args (optional time param) ✓.

Now writing the actual final response.</think>```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ============================================================
   1. SINGLE STATE OBJECT & HELPER FUNCTIONS
   ============================================================ */

const S = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  controls: null as OrbitControls | null,
  composer: null as EffectComposer | null,
  bokeh: null as BokehPass | null,
  mats: null as Record<string, THREE.Material> | null,
  geo: null as Record<string, THREE.BufferGeometry> | null,
  watch: null as any,
  time: 0,
  parts: [] as THREE.Object3D[],
  rotators: [] as { key: string; phase: number; objs: THREE.Object3D[] }[],
  explodables: [] as { obj: THREE.Object3D; base: THREE.Vector3; dir: THREE.Vector3; dist: number }[],
  exploded: 0,
  explodeTarget: 0,
  paused: false,
  dof: true,
  ready: false,
  clock: new THREE.Clock(),
  center: new THREE.Vector3(1, 2.6, -0.5),
  tmpV: new THREE.Vector3(),
};

const MOD = 0.1; // tooth module, mm
const rOf = (teeth: number) => (MOD * teeth) / 2;

const TEETH = { barrel: 72, center: 80, third: 75, fourth: 80, escape: 15 };
const PINION = { center: 12, third: 10, fourth: 10, escape: 8 };

const POS: Record<string, { x: number; z: number }> = {
  barrel: { x: -5, z: 0 },
  center: { x: -5, z: -4.2 },
  third: { x: -0.5, z: -4.2 },
  fourth: { x: -0.5, z: 0.05 },
  escape: { x: 3.9, z: 0.05 },
};
const PALLET = { x: 5.6, z: 0.05 };
const BALANCE = { x: 8.05, z: 0.05 };

// vertical planes of the going train (wheel axis heights, mm)
const Y = {
  hourWheel: 0.8,
  cannon: 1.25,
  minuteWheel: 1.25,
  barrelWheel: 2.1,
  centerPinion: 2.1,
  centerWheel: 3.2,
  thirdPinion: 3.2,
  thirdWheel: 3.8,
  fourthPinion: 3.8,
  fourthWheel: 4.4,
  escapePinion: 4.4,
  escapeWheel: 5.0,
  pallet: 5.0,
  balance: 5.7,
};

function phaseForPair(teethA: number, teethB: number, phi: number, phaseA: number): number {
  const twoPi = Math.PI * 2;
  const target = (-(teethA + teethB) * phi - Math.PI * (teethB - 1)) % twoPi;
  const raw = (target - teethA * phaseA) / teethB;
  const period = twoPi / teethB;
  let p = raw % period;
  if (p > Math.PI / teethB) p -= period;
  if (p < -Math.PI / teethB) p += period;
  return p;
}

function gearOutline(teeth: number, rTip: number, rRoot: number): THREE.Shape {
  const s = new THREE.Shape();
  const pitch = (Math.PI * 2) / teeth;
  let first = true;
  for (let i = 0; i < teeth; i++) {
    const a = i * pitch;
    const pts: [number, number][] = [
      [a, rRoot],
      [a + pitch * 0.16, rRoot],
      [a + pitch * 0.30, rRoot],
      [a + pitch * 0.38, rTip],
      [a + pitch * 0.50, rTip],
      [a + pitch * 0.62, rTip],
      [a + pitch * 0.70, rRoot],
      [a + pitch * 0.84, rRoot],
    ];
    for (const [ang, r] of pts) {
      const x = Math.cos(ang) * r;
      const y = Math.sin(ang) * r;
      if (first) { s.moveTo(x, y); first = false; } else s.lineTo(x, y);
    }
  }
  s.closePath();
  return s;
}

function circlePath(r: number, cx = 0, cy = 0): THREE.Path {
  const p = new THREE.Path();
  p.absarc(cx, cy, r, 0, Math.PI * 2, true);
  return p;
}

function extrudeFlat(shape: THREE.Shape, depth: number, curveSegments = 24): THREE.BufferGeometry {
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, curveSegments });
  g.rotateX(Math.PI / 2); // shape (x,y) -> world (x,z); thickness along y
  g.translate(0, depth / 2, 0);
  return g;
}

function makeCanvasTexture(size: number, draw: (ctx: CanvasRenderingContext2D, s: number) => void): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const ctx = c.getContext('2d')!;
  draw(ctx, size);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function perlageTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(512, (ctx, s) => {
    ctx.fillStyle = '#8f9296';
    ctx.fillRect(0, 0, s, s);
    const r = 34;
    const step = r * 1.7;
    let row = 0;
    for (let y = -r; y < s + r; y += step, row++) {
      const off = (row % 2) * step * 0.5;
      for (let x = -r + off; x < s + r; x += step) {
        const g = ctx.createRadialGradient(x, y, 2, x, y, r);
        g.addColorStop(0, 'rgba(255,255,255,0.16)');
        g.addColorStop(0.75, 'rgba(255,255,255,0.03)');
        g.addColorStop(1, 'rgba(0,0,0,0.16)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = 'rgba(0,0,0,0.10)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.arc(x, y, r * 0.72, 0, Math.PI * 2);
        ctx.stroke();
      }
    }
  });
}

function stripesTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(512, (ctx, s) => {
    ctx.fillStyle = '#9a9da1';
    ctx.fillRect(0, 0, s, s);
    ctx.save();
    ctx.translate(s / 2, s / 2);
    ctx.rotate(-Math.PI / 5);
    ctx.translate(-s, -s);
    const w = 74;
    for (let x = -s; x < s * 3; x += w) {
      const g = ctx.createLinearGradient(x, 0, x + w, 0);
      g.addColorStop(0, 'rgba(0,0,0,0.22)');
      g.addColorStop(0.35, 'rgba(255,255,255,0.16)');
      g.addColorStop(0.65, 'rgba(255,255,255,0.05)');
      g.addColorStop(1, 'rgba(0,0,0,0.22)');
      ctx.fillStyle = g;
      ctx.fillRect(x, -s, w, s * 3);
    }
    ctx.restore();
  });
}

function bridgeTexture(withText: boolean, textAt: { x: number; z: number } | null, bbox: { minX: number; maxX: number; minZ: number; maxZ: number }): THREE.CanvasTexture {
  return makeCanvasTexture(1024, (ctx, s) => {
    const g0 = ctx.createLinearGradient(0, 0, s, s);
    g0.addColorStop(0, '#a8abaf');
    g0.addColorStop(0.5, '#8b8e92');
    g0.addColorStop(1, '#9da0a4');
    ctx.fillStyle = g0;
    ctx.fillRect(0, 0, s, s);
    ctx.save();
    ctx.translate(s / 2, s / 2);
    ctx.rotate(-Math.PI / 5.5);
    ctx.translate(-s, -s);
    const w = 90;
    for (let x = -s; x < s * 3; x += w) {
      const g = ctx.createLinearGradient(x, 0, x + w, 0);
      g.addColorStop(0, 'rgba(0,0,0,0.20)');
      g.addColorStop(0.4, 'rgba(255,255,255,0.20)');
      g.addColorStop(0.7, 'rgba(255,255,255,0.04)');
      g.addColorStop(1, 'rgba(0,0,0,0.20)');
      ctx.fillStyle = g;
      ctx.fillRect(x, -s, w, s * 3);
    }
    ctx.restore();
    if (withText && textAt) {
      const { minX, maxX, minZ, maxZ } = bbox;
      const u = ((textAt.x - minX) / (maxX - minX)) * s;
      const v = 1 - ((textAt.z - minZ) / (maxZ - minZ));
      const py = v * s;
      ctx.fillStyle = 'rgba(28,28,32,0.85)';
      ctx.textAlign = 'center';
      ctx.font = '600 34px Georgia, serif';
      ctx.fillText('UNITAS 6497', u, py - 46);
      ctx.font = '600 25px Georgia, serif';
      ctx.fillText('17 JEWELS   SWISS MADE', u, py + 44);
    }
  });
}

function labelSprite(text: string): THREE.Sprite {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 96;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = 'rgba(8,8,10,0.55)';
  ctx.fillRect(0, 0, 512, 96);
  ctx.strokeStyle = 'rgba(255,255,255,0.35)';
  ctx.lineWidth = 3;
  ctx.strokeRect(3, 3, 506, 90);
  ctx.fillStyle = '#f2f2f4';
  ctx.font = '600 38px "Courier New", monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 52);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false, transparent: true }));
  sp.scale.set(3.8, 0.7, 1);
  sp.renderOrder = 999;
  return sp;
}

function addPart(obj: THREE.Object3D, name: string, opts?: { dir?: THREE.Vector3; dist?: number }): void {
  obj.name = name;
  S.parts.push(obj);
  obj.traverse((o) => {
    if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; }
  });
  const dir = opts?.dir ? opts.dir.clone().normalize() : S.tmpV.copy(obj.position).sub(S.center).normalize();
  const dist = opts?.dist ?? (4.5 + obj.position.distanceTo(S.center) * 0.55);
  S.explodables.push({ obj, base: obj.position.clone(), dir, dist });
}

function addRot(key: string, ...objs: THREE.Object3D[]): void {
  let e = S.rotators.find((r) => r.key === key);
  if (!e) { e = { key, phase: 0, objs: [] }; S.rotators.push(e); }
  e.objs.push(...objs);
}

function setPhase(key: string, p: number): void {
  const e = S.rotators.find((r) => r.key === key);
  if (e) e.phase = p;
}

function getPhase(key: string): number {
  const e = S.rotators.find((r) => r.key === key);
  return e ? e.phase : 0;
}

function addJewel(x: number, y: number, z: number, name: string): void {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  const chaton = new THREE.Mesh(S.geo!.jewelChaton, S.mats!.gold);
  const ruby = new THREE.Mesh(S.geo!.jewelRuby, S.mats!.ruby);
  ruby.position.y = 0.05;
  g.add(chaton, ruby);
  addPart(g, name);
  S.scene!.add(g);
}

function addScrew(x: number, y: number, z: number, name: string, rotY = 0): void {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  g.rotation.y = rotY;
  const head = new THREE.Mesh(S.geo!.screwHead, S.mats!.blued);
  const slot = new THREE.Mesh(S.geo!.screwSlot, S.mats!.dark);
  slot.position.y = 0.12;
  const shaft = new THREE.Mesh(S.geo!.screwShaft, S.mats!.blued);
  shaft.position.y = -0.5;
  g.add(head, slot, shaft);
  addPart(g, name);
  S.scene!.add(g);
}

function wheelMeshes(teeth: number, spokes: number, thickness: number, hubR: number, mat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const rP = rOf(teeth);
  const rTip = rP + MOD * 0.85;
  const rRoot = rP - MOD * 1.05;
  const shape = gearOutline(teeth, rTip, rRoot);
  const rInner = Math.max(rRoot - 0.85, rP * 0.5);
  shape.holes.push(circlePath(hubR));
  for (let i = 0; i < spokes; i++) {
    const step = (Math.PI * 2) / spokes;
    const a0 = i * step + step * 0.25;
    const a1 = (i + 1) * step - step * 0.25;
    const hole = new THREE.Path();
    hole.absarc(0, 0, rInner, a0, a1, false);
    hole.lineTo(Math.cos(a1) * hubR, Math.sin(a1) * hubR);
    hole.absarc(0, 0, hubR, a1, a0, true);
    hole.closePath();
    shape.holes.push(hole);
  }
  const ring = new THREE.Mesh(extrudeFlat(shape, thickness), mat);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(hubR, hubR, thickness * 1.3, 20), mat);
  g.add(ring, hub);
  return g;
}

function pinionMeshes(leaves: number, thickness: number): THREE.Group {
  const g = new THREE.Group();
  const r = rOf(leaves);
  const shape = gearOutline(leaves, r + MOD * 0.7, Math.max(r - MOD * 0.5, r * 0.55));
  shape.holes.push(circlePath(0.1));
  const teeth = new THREE.Mesh(extrudeFlat(shape, thickness), S.mats!.polished);
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.75, r * 0.75, thickness * 0.55, 14), S.mats!.steel);
  collar.position.y = -thickness * 0.8;
  g.add(teeth, collar);
  return g;
}

function arbor(r: number, h: number): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 12), S.mats!.polished);
  return m;
}

function spiralTube(r0: number, r1: number, turns: number, tubeR: number, mat: THREE.Material): THREE.Mesh {
  const pts: THREE.Vector3[] = [];
  const n = 220;
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const a = t * turns * Math.PI * 2;
    const r = r0 + (r1 - r0) * t;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  return new THREE.Mesh(new THREE.TubeGeometry(curve, 300, tubeR, 5, false), mat);
}

function makeHand(length: number, width: number, thick: number): THREE.Mesh {
  const s = new THREE.Shape();
  s.moveTo(-width * 0.5, -length * 0.25);
  s.quadraticCurveTo(-width * 0.55, length * 0.1, -width * 0.18, length * 0.55);
  s.lineTo(0, length);
  s.lineTo(width * 0.18, length * 0.55);
  s.quadraticCurveTo(width * 0.55, length * 0.1, width * 0.5, -length * 0.25);
  s.quadraticCurveTo(0, -length * 0.38, -width * 0.5, -length * 0.25);
  const geo = new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 1 });
  geo.rotateX(Math.PI / 2);
  geo.translate(0, thick / 2, 0);
  return new THREE.Mesh(geo, S.mats!.hand);
}

function makeBridge(shape: THREE.Shape, depth: number, bevel: number, capMat: THREE.Material, bottomY: number): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * 0.9, bevelSegments: 3, curveSegments: 24,
  });
  geo.rotateX(Math.PI / 2);
  const mesh = new THREE.Mesh(geo, [capMat, S.mats!.bridgeSide]);
  mesh.position.y = bottomY + depth / 2 + bevel;
  return mesh;
}

/* ============================================================
   2. RENDERER / SCENE / CAMERA / CONTROLS
   ============================================================ */

function initRendererScene(): void {
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.domElement.style.display = 'block';
  document.body.appendChild(renderer.domElement);
  S.renderer = renderer;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x060608);
  S.scene = scene;

  const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.5, 400);
  camera.position.set(17, 16, 15);
  S.camera = camera;

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(1, 2.6, -0.5);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.minDistance = 6;
  controls.maxDistance = 90;
  controls.maxPolarAngle = Math.PI * 0.55;
  S.controls = controls;

  const pmrem = new THREE.PMREMGenerator(renderer);
  const env = pmrem.fromScene(new RoomEnvironment(), 0.04);
  scene.environment = env.texture;
  pmrem.dispose();

  const rt = new THREE.WebGLRenderTarget(window.innerWidth, window.innerHeight, { type: THREE.HalfFloatType, samples: 4 });
  const composer = new EffectComposer(renderer, rt);
  composer.addPass(new RenderPass(scene, camera));
  const bokeh = new BokehPass(scene, camera, { focus: 30, aperture: 0.0011, maxblur: 0.0065 });
  composer.addPass(bokeh);
  composer.addPass(new OutputPass());
  S.composer = composer;
  S.bokeh = bokeh;
  fixBokehSize();
}

function fixBokehSize(): void {
  const rp = S.bokeh as any;
  if (!rp) return;
  const w = window.innerWidth * Math.min(window.devicePixelRatio, 2);
  const h = window.innerHeight * Math.min(window.devicePixelRatio, 2);
  if (rp.renderTargetDepth) rp.renderTargetDepth.setSize(w, h);
  if (rp.uniforms) {
    if (rp.uniforms['textureWidth']) rp.uniforms['textureWidth'].value = w;
    if (rp.uniforms['textureHeight']) rp.uniforms['textureHeight'].value = h;
    if (rp.uniforms['nearClip']) rp.uniforms['nearClip'].value = S.camera!.near;
    if (rp.uniforms['farClip']) rp.uniforms['farClip'].value = S.camera!.far;
    if (rp.uniforms['aspect']) rp.uniforms['aspect'].value = S.camera!.aspect;
  }
}

/* ============================================================
   3. LIGHTS, MATERIALS, SHARED GEOMETRIES
   ============================================================ */

function initLights(): void {
  const scene = S.scene!;

  const key = new THREE.DirectionalLight(0xfff2e0, 3.2);
  key.position.set(12, 20, 8);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = -18;
  key.shadow.camera.right = 18;
  key.shadow.camera.top = 18;
  key.shadow.camera.bottom = -18;
  key.shadow.camera.near = 2;
  key.shadow.camera.far = 60;
  key.shadow.bias = -0.0004;
  key.shadow.radius = 4;
  scene.add(key);

  const fill = new THREE.DirectionalLight(0xbfd0e8, 0.85);
  fill.position.set(-14, 10, -10);
  scene.add(fill);

  const rim = new THREE.DirectionalLight(0xffffff, 1.6);
  rim.position.set(-4, 8, -18);
  scene.add(rim);

  const spot = new THREE.SpotLight(0xffffff, 60, 80, Math.PI / 6, 0.5, 1.6);
  spot.position.set(6, 18, 10);
  spot.target.position.set(1, 2.5, -0.5);
  scene.add(spot, spot.target);

  scene.add(new THREE.AmbientLight(0x303038, 0.6));

  const table = new THREE.Mesh(
    new THREE.PlaneGeometry(300, 300),
    new THREE.MeshStandardMaterial({ color: 0x0c0c0f, roughness: 0.9, metalness: 0.1 }),
  );
  table.rotation.x = -Math.PI / 2;
  table.position.y = -3.4;
  table.receiveShadow = true;
  scene.add(table);
}

function initMaterials(): void {
  const perlage = perlageTexture();
  perlage.repeat.set(0.09, 0.09);
  perlage.offset.set(0.3, 0.2);
  const stripes = stripesTexture();
  stripes.repeat.set(0.08, 0.08);
  const stripesText = bridgeTexture(true, { x: -3.2, z: -1.6 }, { minX: -8.9, maxX: 2.2, minZ: -7.0, maxZ: 3.0 });
  stripesText.repeat.set(1 / 12, 1 / 9.6);
  stripesText.offset.set(-(-8.9) / 12, -(-7.0) / 9.6);

  const M: Record<string, THREE.Material> = {};
  M.steel = new THREE.MeshPhysicalMaterial({ color: 0xd8dce0, metalness: 1.0, roughness: 0.32, envMapIntensity: 1.1 });
  M.polished = new THREE.MeshPhysicalMaterial({ color: 0xf4f6f8, metalness: 1.0, roughness: 0.08, envMapIntensity: 1.3 });
  M.brass = new THREE.MeshPhysicalMaterial({ color: 0xc9a24b, metalness: 1.0, roughness: 0.3, envMapIntensity: 1.1 });
  M.gold = new THREE.MeshPhysicalMaterial({ color: 0xd8b25a, metalness: 1.0, roughness: 0.16, envMapIntensity: 1.2 });
  M.ruby = new THREE.MeshPhysicalMaterial({
    color: 0xd01030, metalness: 0.0, roughness: 0.05,
    transmission: 0.55, thickness: 0.6, ior: 1.76,
    clearcoat: 1.0, clearcoatRoughness: 0.05,
    attenuationColor: new THREE.Color(0x8f0018), attenuationDistance: 0.8,
    envMapIntensity: 1.4,
  });
  M.blued = new THREE.MeshPhysicalMaterial({ color: 0x1c3f9e, metalness: 1.0, roughness: 0.18, envMapIntensity: 1.25 });
  M.hairspring = new THREE.MeshPhysicalMaterial({ color: 0x2a4fd0, metalness: 0.95, roughness: 0.28, envMapIntensity: 1.2 });
  M.plate = new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: perlage, metalness: 0.92, roughness: 0.42, envMapIntensity: 1.0 });
  M.plateSide = new THREE.MeshPhysicalMaterial({ color: 0x9ea2a6, metalness: 0.95, roughness: 0.35 });
  M.bridge = new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: stripes, metalness: 0.92, roughness: 0.34, envMapIntensity: 1.1 });
  M.bridgeText = new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: stripesText, metalness: 0.92, roughness: 0.34, envMapIntensity: 1.1 });
  M.bridgeSide = new THREE.MeshPhysicalMaterial({ color: 0xf0f2f4, metalness: 1.0, roughness: 0.1, envMapIntensity: 1.3 });
  M.dark = new THREE.MeshStandardMaterial({ color: 0x3a3d42, metalness: 0.9, roughness: 0.5 });
  M.spring = new THREE.MeshPhysicalMaterial({ color: 0x7a6a3a, metalness: 1.0, roughness: 0.45 });
  M.hand = new THREE.MeshPhysicalMaterial({ color: 0x27408f, metalness: 1.0, roughness: 0.15, envMapIntensity: 1.3 });
  S.mats = M;

  S.geo = {
    jewelChaton: new THREE.CylinderGeometry(0.34, 0.38, 0.16, 24),
    jewelRuby: new THREE.CylinderGeometry(0.16, 0.16, 0.22, 16),
    screwHead: new THREE.CylinderGeometry(0.42, 0.46, 0.26, 20),
    screwSlot: new THREE.BoxGeometry(0.62, 0.06, 0.12),
    screwShaft: new THREE.CylinderGeometry(0.14, 0.14, 0.7, 10),
    pillar: new THREE.CylinderGeometry(0.5, 0.62, 1, 14),
  };
}

/* ============================================================
   4. GENERATION & SCENE ASSEMBLY
   ============================================================ */

function buildMovement(): void {
  const scene = S.scene!;
  const M = S.mats!;

  /* ---- main plate with perlage ---- */
  const plateShape = new THREE.Shape();
  plateShape.moveTo(-11.5, -7.6);
  plateShape.lineTo(13.5, -7.6);
  plateShape.quadraticCurveTo(14.6, -7.6, 14.6, -6.6);
  plateShape.lineTo(14.6, 6.2);
  plateShape.quadraticCurveTo(14.6, 7.4, 13.2, 7.4);
  plateShape.lineTo(-10.2, 7.4);
  plateShape.quadraticCurveTo(-11.8, 7.4, -11.8, 5.8);
  plateShape.lineTo(-11.8, -6.2);
  plateShape.quadraticCurveTo(-11.8, -7.6, -11.5, -7.6);
  const plateGeo = new THREE.ExtrudeGeometry(plateShape, { depth: 1.1, bevelEnabled: false, curveSegments: 12 });
  plateGeo.rotateX(Math.PI / 2);
  plateGeo.translate(0, -1.1, 0);
  const plate = new THREE.Mesh(plateGeo, [M.plate, M.plateSide]);
  addPart(plate, 'main_plate', { dir: new THREE.Vector3(0, -1, 0), dist: 2.2 });
  scene.add(plate);

  /* ---- barrel: drum, teeth, mainspring, arbor, ratchet wheel ---- */
  const bR = rOf(TEETH.barrel);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(bR, bR, 1.0, 64), M.steel);
  drum.position.set(POS.barrel.x, Y.barrelWheel, POS.barrel.z);
  addPart(drum, 'mainspring_barrel');
  scene.add(drum);
  addRot('barrel', drum);

  const teethShape = gearOutline(TEETH.barrel, bR + MOD * 0.85, bR - MOD * 1.05);
  const teethRing = new THREE.Mesh(extrudeFlat(teethShape, 1.0), M.steel);
  teethRing.position.set(POS.barrel.x, Y.barrelWheel, POS.barrel.z);
  addPart(teethRing, 'barrel_teeth');
  scene.add(teethRing);
  addRot('barrel', teethRing);

  const rim = new THREE.Mesh(new THREE.TorusGeometry(bR - 0.05, 0.09, 8, 48), M.polished);
  rim.rotation.x = Math.PI / 2;
  rim.position.set(POS.barrel.x, Y.barrelWheel + 0.5, POS.barrel.z);
  addPart(rim, 'barrel_rim');
  scene.add(rim);
  addRot('barrel', rim);

  const barrelArbor = arbor(0.22, 3.4);
  barrelArbor.position.set(POS.barrel.x, 1.6, POS.barrel.z);
  addPart(barrelArbor, 'arbor');
  scene.add(barrelArbor);
  addRot('barrel', barrelArbor);

  const spring = spiralTube(0.5, bR - 0.5, 5.5, 0.09, M.spring);
  spring.position.set(POS.barrel.x, Y.barrelWheel, POS.barrel.z);
  addPart(spring, 'mainspring', { dir: new THREE.Vector3(0.2, 1, 0.1), dist: 8 });
  scene.add(spring);
  addRot('barrel', spring);

  const ratchetShape = gearOutline(30, 1.9, 1.68);
  ratchetShape.holes.push(circlePath(0.45));
  const ratchet = new THREE.Mesh(extrudeFlat(ratchetShape, 0.26), M.polished);
  ratchet.position.set(POS.barrel.x, 2.95, POS.barrel.z);
  addPart(ratchet, 'ratchet_wheel');
  scene.add(ratchet);
  addRot('barrel', ratchet);
  const ratchetHub = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.4, 16), M.polished);
  ratchetHub.position.set(POS.barrel.x, 2.95, POS.barrel.z);
  addPart(ratchetHub, 'ratchet_hub');
  scene.add(ratchetHub);
  addRot('barrel', ratchetHub);

  /* ---- click & click spring ---- */
  const click = new THREE.Group();
  const clickArm = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.26, 0.6), M.blued);
  clickArm.position.set(0.55, 0, 0);
  const clickTip = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.32, 0.46), M.blued);
  clickTip.position.set(1.45, 0.05, 0);
  clickTip.rotation.z = 0.3;
  const clickPivot = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.5, 12), M.steel);
  click.add(clickArm, clickTip, clickPivot);
  click.position.set(-2.6, 3.0, 2.4);
  click.rotation.y = 2.356;
  addPart(click, 'click');
  scene.add(click);

  const clickSpring = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.09, 8, 20, Math.PI * 1.2), M.blued);
  clickSpring.rotation.x = Math.PI / 2;
  clickSpring.rotation.z = 0.6;
  clickSpring.position.set(-3.7, 2.95, 3.3);
  addPart(clickSpring, 'click_spring');
  scene.add(clickSpring);

  /* ---- centre wheel group of parts ---- */
  const cw = wheelMeshes(TEETH.center, 5, 0.9, 0.55, M.steel);
  cw.position.set(POS.center.x, Y.centerWheel, POS.center.z);
  addPart(cw.children[0], 'center_wheel');
  addPart(cw.children[1], 'center_hub');
  scene.add(cw);
  addRot('center', cw.children[0], cw.children[1]);

  const cp = pinionMeshes(PINION.center, 0.8);
  cp.position.set(POS.center.x, Y.centerPinion, POS.center.z);
  addPart(cp.children[0], 'center_pinion');
  addPart(cp.children[1], 'center_pinion_collar');
  scene.add(cp);
  addRot('center', cp.children[0], cp.children[1]);

  const centerArbor = arbor(0.17, 6.4);
  centerArbor.position.set(POS.center.x, 3.1, POS.center.z);
  addPart(centerArbor, 'center_arbor');
  scene.add(centerArbor);
  addRot('center', centerArbor);

  const minShape = gearOutline(36, rOf(36) + MOD * 0.8, rOf(36) - MOD * 1.0);
  minShape.holes.push(circlePath(0.4));
  const minuteWheel = new THREE.Mesh(extrudeFlat(minShape, 0.4), M.steel);
  minuteWheel.position.set(POS.center.x, Y.minuteWheel, POS.center.z);
  addPart(minuteWheel, 'minute_wheel');
  scene.add(minuteWheel);
  addRot('center', minuteWheel);
  const minHub = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.55, 14), M.steel);
  minHub.position.set(POS.center.x, Y.minuteWheel, POS.center.z);
  addPart(minHub, 'minute_hub');
  scene.add(minHub);
  addRot('center', minHub);

  const minuteHand = makeHand(3.4, 0.65, 0.16);
  minuteHand.position.set(POS.center.x, 6.15, POS.center.z);
  addPart(minuteHand, 'minute_hand');
  scene.add(minuteHand);
  addRot('center', minuteHand);

  /* ---- hour wheel / cannon pinion / hour hand (motion works) ---- */
  const hourShape = gearOutline(44, 2.2 + MOD * 0.8, 2.2 - MOD * 1.0);
  hourShape.holes.push(circlePath(0.35));
  const hourWheel = new THREE.Mesh(extrudeFlat(hourShape, 0.5), M.steel);
  hourWheel.position.set(POS.center.x, Y.hourWheel, POS.center.z);
  addPart(hourWheel, 'hour_wheel');
  scene.add(hourWheel);
  addRot('hour', hourWheel);
  const hourHub = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.7, 14), M.steel);
  hourHub.position.set(POS.center.x, Y.hourWheel, POS.center.z);
  addPart(hourHub, 'hour_hub');
  scene.add(hourHub);
  addRot('hour', hourHub);

  const cannon = pinionMeshes(3, 0.5);
  cannon.position.set(POS.center.x, Y.cannon, POS.center.z);
  addPart(cannon.children[0], 'cannon_pinion');
  addPart(cannon.children[1], 'cannon_collar');
  scene.add(cannon);
  addRot('hour', cannon.children[0], cannon.children[1]);

  const hourArbor = arbor(0.13, 6.1);
  hourArbor.position.set(POS.center.x, 3.0, POS.center.z);
  addPart(hourArbor, 'hour_arbor');
  scene.add(hourArbor);
  addRot('hour', hourArbor);

  const hourHand = makeHand(2.6, 0.55, 0.15);
  hourHand.position.set(POS.center.x, 5.95, POS.center.z);
  addPart(hourHand, 'hour_hand');
  scene.add(hourHand);
  addRot('hour', hourHand);

  /* ---- third wheel ---- */
  const tw = wheelMeshes(TEETH.third, 4, 0.8, 0.5, M.steel);
  tw.position.set(POS.third.x, Y.thirdWheel, POS.third.z);
  addPart(tw.children[0], 'third_wheel');
  addPart(tw.children[1], 'third_hub');
  scene.add(tw);
  addRot('third', tw.children[0], tw.children[1]);
  const tp = pinionMeshes(PINION.third, 0.75);
  tp.position.set(POS.third.x, Y.thirdPinion, POS.third.z);
  addPart(tp.children[0], 'third_pinion');
  addPart(tp.children[1], 'third_pinion_collar');
  scene.add(tp);
  addRot('third', tp.children[0], tp.children[1]);
  const thirdArbor = arbor(0.15, 5.9);
  thirdArbor.position.set(POS.third.x, 2.95, POS.third.z);
  addPart(thirdArbor, 'third_arbor');
  scene.add(thirdArbor);
  addRot('third', thirdArbor);

  /* ---- fourth wheel + seconds hand ---- */
  const fw = wheelMeshes(TEETH.fourth, 4, 0.8, 0.5, M.steel);
  fw.position.set(POS.fourth.x, Y.fourthWheel, POS.fourth.z);
  addPart(fw.children[0], 'fourth_wheel');
  addPart(fw.children[1], 'fourth_hub');
  scene.add(fw);
  addRot('fourth', fw.children[0], fw.children[1]);
  const fp = pinionMeshes(PINION.fourth, 0.75);
  fp.position.set(POS.fourth.x, Y.fourthPinion, POS.fourth.z);
  addPart(fp.children[0], 'fourth_pinion');
  addPart(fp.children[1], 'fourth_pinion_collar');
  scene.add(fp);
  addRot('fourth', fp.children[0], fp.children[1]);
  const fourthArbor = arbor(0.15, 5.9);
  fourthArbor.position.set(POS.fourth.x, 2.95, POS.fourth.z);
  addPart(fourthArbor, 'fourth_arbor');
  scene.add(fourthArbor);
  addRot('fourth', fourthArbor);
  const secondsHand = makeHand(3.0, 0.15, 0.09);
  secondsHand.position.set(POS.fourth.x, 4.95, POS.fourth.z);
  addPart(secondsHand, 'seconds_hand');
  scene.add(secondsHand);
  addRot('fourth', secondsHand);

  /* ---- escape wheel ---- */
  const escShape = gearOutline(TEETH.escape, rOf(TEETH.escape) + MOD, rOf(TEETH.escape) - MOD * 1.2);
  escShape.holes.push(circlePath(0.24));
  const escapeWheel = new THREE.Mesh(extrudeFlat(escShape, 0.28), M.polished);
  escapeWheel.position.set(POS.escape.x, Y.escapeWheel, POS.escape.z);
  addPart(escapeWheel, 'escape_wheel');
  scene.add(escapeWheel);
  addRot('escape', escapeWheel);
  const escRim = new THREE.Mesh(new THREE.TorusGeometry(rOf(TEETH.escape) - 0.16, 0.08, 8, 32), M.polished);
  escRim.rotation.x = Math.PI / 2;
  escRim.position.set(POS.escape.x, Y.escapeWheel, POS.escape.z);
  addPart(escRim, 'escape_rim');
  scene.add(escRim);
  addRot('escape', escRim);
  const ep = pinionMeshes(PINION.escape, 0.7);
  ep.position.set(POS.escape.x, Y.escapePinion, POS.escape.z);
  addPart(ep.children[0], 'escape_pinion');
  addPart(ep.children[1], 'escape_pinion_collar');
  scene.add(ep);
  addRot('escape', ep.children[0], ep.children[1]);
  const escapeArbor = arbor(0.13, 5.4);
  escapeArbor.position.set(POS.escape.x, 2.7, POS.escape.z);
  addPart(escapeArbor, 'escape_arbor');
  scene.add(escapeArbor);
  addRot('escape', escapeArbor);

  /* ---- pallet fork (pivot at PALLET) ---- */
  const pallet = new THREE.Group();
  pallet.position.set(PALLET.x, 0, PALLET.z);
  const forkBody = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.2, 0.5), M.steel);
  forkBody.position.set(-0.3, Y.pallet, 0);
  const armA = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.16, 0.26), M.steel);
  armA.position.set(-0.75, Y.pallet, 0.3);
  armA.rotation.y = 0.35;
  const armB = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.16, 0.26), M.steel);
  armB.position.set(-0.75, Y.pallet, -0.3);
  armB.rotation.y = -0.35;
  const pivotPin = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 1.0, 10), M.polished);
  pivotPin.position.y = Y.pallet;
  const tail = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.14, 0.3), M.steel);
  tail.position.set(0.8, Y.pallet, 0);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.26, 0.1), M.steel);
  slot.position.set(1.5, Y.pallet, 0);
  pallet.add(forkBody, armA, armB, pivotPin, tail, slot);
  addPart(pallet, 'pallet_fork');
  scene.add(pallet);
  addRot('pallet', pallet);

  // pallet stones: top-level meshes with geometry offset so they rotate about the pallet pivot
  const stoneGeoA = new THREE.BoxGeometry(0.32, 0.2, 0.18);
  stoneGeoA.translate(-1.0, 0, 0.38);
  const stoneA = new THREE.Mesh(stoneGeoA, M.ruby);
  stoneA.position.set(PALLET.x, Y.pallet, PALLET.z);
  addPart(stoneA, 'jewel_8');
  scene.add(stoneA);
  addRot('pallet', stoneA);
  const stoneGeoB = new THREE.BoxGeometry(0.32, 0.2, 0.18);
  stoneGeoB.translate(-1.0, 0, -0.38);
  const stoneB = new THREE.Mesh(stoneGeoB, M.ruby);
  stoneB.position.set(PALLET.x, Y.pallet, PALLET.z);
  addPart(stoneB, 'jewel_9');
  scene.add(stoneB);
  addRot('pallet', stoneB);

  /* ---- balance wheel ---- */
  const balance = new THREE.Group();
  balance.position.set(BALANCE.x, 0, BALANCE.z);
  const bRim = new THREE.Mesh(new THREE.TorusGeometry(2.25, 0.3, 14, 56), M.steel);
  bRim.rotation.x = Math.PI / 2;
  bRim.scale.y = 0.75;
  bRim.position.y = Y.balance;
  const bInner = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.18, 32), M.steel);
  bInner.position.y = Y.balance;
  const staff = arbor(0.14, 1.9);
  staff.position.y = 6.1;
  const roller = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.3, 18), M.steel);
  roller.position.y = 4.35;
  const rollerJewel = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.2, 0.26), M.ruby);
  rollerJewel.position.set(0, 4.5, 0.5);
  const collet = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.3, 12), M.blued);
  collet.position.y = 6.9;
  balance.add(bRim, bInner, staff, roller, rollerJewel, collet);
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
    const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.34, 10), i % 2 ? M.gold : M.polished);
    screw.position.set(Math.cos(a) * 2.25, Y.balance, Math.sin(a) * 2.25);
    screw.rotation.z = Math.PI / 2;
    screw.rotation.y = -a;
    balance.add(screw);
  }
  addPart(balance, 'balance_wheel');
  scene.add(balance);
  addRot('balance', balance);

  // roller jewel: rotates with the balance, geometry offset from its own origin
  const rollerJewelGeo = new THREE.BoxGeometry(0.26, 0.2, 0.26);
  rollerJewelGeo.translate(0, 0, 0.5);
  const rollerJewelMesh = new THREE.Mesh(rollerJewelGeo, M.ruby);
  rollerJewelMesh.position.set(BALANCE.x, 4.5, BALANCE.z);
  addPart(rollerJewelMesh, 'jewel_11');
  scene.add(rollerJewelMesh);
  addRot('balance', rollerJewelMesh);

  /* ---- hairspring & stud ---- */
  const hairspring = spiralTube(0.35, 1.85, 6.5, 0.045, M.hairspring);
  hairspring.position.set(BALANCE.x, 6.85, BALANCE.z);
  addPart(hairspring, 'hairspring', { dir: new THREE.Vector3(0, 1, 0), dist: 7 });
  scene.add(hairspring);

  const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.6, 8), M.steel);
  stud.position.set(6.2, 6.9, BALANCE.z);
  addPart(stud, 'stud');
  scene.add(stud);

  /* ---- crown, stem, setting lever ---- */
  const crown = new THREE.Group();
  const crownBody = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.9, 24), M.polished);
  crownBody.rotation.z = Math.PI / 2;
  crownBody.position.set(15.4, 2.2, 0.05);
  const crownRing = new THREE.Mesh(new THREE.TorusGeometry(1.15, 0.12, 8, 24), M.polished);
  crownRing.rotation.y = Math.PI / 2;
  crownRing.position.set(14.95, 2.2, 0.05);
  crown.add(crownBody, crownRing);
  addPart(crown, 'crown');
  scene.add(crown);

  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 4.4, 10), M.polished);
  stem.rotation.z = Math.PI / 2;
  stem.position.set(12.6, 2.2, 0.05);
  addPart(stem, 'stem');
  scene.add(stem);
  addJewel(12.0, 0.25, 0.05, 'jewel_13');

  const settingLever = new THREE.Group();
  const leverBody = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.22, 0.8), M.steel);
  const leverHub = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.5, 14), M.steel);
  settingLever.add(leverBody, leverHub);
  settingLever.position.set(12.6, 1.5, 2.4);
  settingLever.rotation.y = 0.5;
  addPart(settingLever, 'setting_lever');
  scene.add(settingLever);
  addJewel(12.6, 1.9, 2.4, 'jewel_14');

  /* ---- barrel bridge ---- */
  const barrelBridgeShape = new THREE.Shape();
  barrelBridgeShape.moveTo(-9.8, 2.8);
  barrelBridgeShape.quadraticCurveTo(-10.4, 0, -9.4, -3.0);
  barrelBridgeShape.quadraticCurveTo(-8.0, -4.2, -5.2, -4.0);
  barrelBridgeShape.quadraticCurveTo(-2.4, -3.8, -1.2, -1.8);
  barrelBridgeShape.quadraticCurveTo(-0.6, 0.4, -1.8, 2.4);
  barrelBridgeShape.quadraticCurveTo(-5.0, 4.0, -9.8, 2.8);
  barrelBridgeShape.holes.push(circlePath(0.42, POS.barrel.x, POS.barrel.z));
  barrelBridgeShape.holes.push(circlePath(0.3, -8.6, -2.6));
  const barrelBridge = makeBridge(barrelBridgeShape, 0.55, 0.22, M.bridge, 3.3);
  addPart(barrelBridge, 'barrel_bridge', { dir: new THREE.Vector3(0, 1, 0), dist: 6 });
  scene.add(barrelBridge);
  addJewel(POS.barrel.x, 3.22, POS.barrel.z, 'jewel_1');
  addScrew(-8.6, 4.17, -2.6, 'screw_1', 0.4);
  addScrew(-1.6, 4.17, 2.2, 'screw_2', 1.2);

  /* ---- train bridge with engraving ---- */
  const trainShape = new THREE.Shape();
  trainShape.moveTo(-8.4, 2.4);
  trainShape.quadraticCurveTo(-8.8, -1.5, -7.2, -5.2);
  trainShape.quadraticCurveTo(-4.5, -7.0, -0.5, -6.8);
  trainShape.quadraticCurveTo(2.6, -6.6, 3.2, -4.2);
  trainShape.quadraticCurveTo(3.6, -1.8, 2.6, 0.6);
  trainShape.quadraticCurveTo(1.8, 2.4, 0.2, 2.6);
  trainShape.quadraticCurveTo(-3.5, 3.0, -8.4, 2.4);
  trainShape.holes.push(circlePath(0.36, POS.center.x, POS.center.z));
  trainShape.holes.push(circlePath(0.32, POS.third.x, POS.third.z));
  trainShape.holes.push(circlePath(0.32, POS.fourth.x, POS.fourth.z));
  const trainBridge = makeBridge(trainShape, 0.55, 0.22, M.bridgeText, 5.0);
  addPart(trainBridge, 'train_bridge', { dir: new THREE.Vector3(0, 1, 0), dist: 6.5 });
  scene.add(trainBridge);
  addJewel(POS.center.x, 4.92, POS.center.z, 'jewel_2');
  addJewel(POS.third.x, 4.92, POS.third.z, 'jewel_3');
  addJewel(POS.fourth.x, 4.92, POS.fourth.z, 'jewel_4');
  addScrew(-7.8, 5.77, 1.2, 'screw_3', 2.1);
  addScrew(1.6, 5.77, -4.8, 'screw_4', 0.9);

  /* ---- pallet cock ---- */
  const palletCockShape = new THREE.Shape();
  palletCockShape.moveTo(4.85, -1.0);
  palletCockShape.quadraticCurveTo(4.7, 0.05, 5.1, 1.0);
  palletCockShape.quadraticCurveTo(5.6, 1.5, 6.3, 1.1);
  palletCockShape.quadraticCurveTo(6.6, 0.5, 6.4, -0.4);
  palletCockShape.quadraticCurveTo(6.1, -1.2, 5.4, -1.35);
  palletCockShape.quadraticCurveTo(5.0, -1.35, 4.85, -1.0);
  palletCockShape.holes.push(circlePath(0.28, PALLET.x, PALLET.z));
  const palletCock = makeBridge(palletCockShape, 0.22, 0.08, M.bridge, 4.58);
  addPart(palletCock, 'pallet_cock', { dir: new THREE.Vector3(0.1, 1, 0), dist: 5 });
  scene.add(palletCock);
  addJewel(PALLET.x, 4.85, PALLET.z, 'jewel_7');

  /* ---- balance cock ---- */
  const cockShape = new THREE.Shape();
  cockShape.moveTo(5.8, -2.2);
  cockShape.quadraticCurveTo(5.2, 0.05, 6.0, 2.2);
  cockShape.quadraticCurveTo(6.6, 3.6, 8.6, 3.4);
  cockShape.quadraticCurveTo(11.4, 3.2, 11.8, 1.4);
  cockShape.quadraticCurveTo(12.0, -0.4, 10.8, -1.8);
  cockShape.quadraticCurveTo(9.2, -3.2, 7.0, -2.8);
  cockShape.quadraticCurveTo(5.9, -2.7, 5.8, -2.2);
  cockShape.holes.push(circlePath(0.34, BALANCE.x, BALANCE.z));
  cockShape.holes.push(circlePath(0.14, 6.2, BALANCE.z));
  const cock = makeBridge(cockShape, 0.5, 0.2, M.bridge, 7.1);
  addPart(cock, 'balance_cock', { dir: new THREE.Vector3(0, 1, 0), dist: 7 });
  scene.add(cock);
  addJewel(BALANCE.x, 7.02, BALANCE.z, 'jewel_10');
  addScrew(10.2, 7.95, 2.2, 'screw_5', 1.8);

  /* ---- lower pivot jewels in the plate ---- */
  addJewel(POS.escape.x, 0.25, POS.escape.z, 'jewel_5');
  addJewel(POS.center.x, 0.25, POS.center.z, 'jewel_6');
  addJewel(POS.barrel.x, 0.25, POS.barrel.z, 'jewel_15');
  addJewel(POS.third.x, 0.25, POS.third.z, 'jewel_16');
  addJewel(POS.fourth.x, 0.25, POS.fourth.z, 'jewel_17');
  addJewel(-2.6, 3.18, 2.4, 'jewel_12');

  /* ---- pillars ---- */
  const pillars: [number, number, number, string][] = [
    [-8.6, -2.6, 3.3, 'pillar_1'],
    [-1.6, 2.2, 3.3, 'pillar_2'],
    [-7.8, 1.2, 5.0, 'pillar_3'],
    [1.6, -4.8, 5.0, 'pillar_4'],
    [6.3, 1.0, 4.58, 'pillar_5'],
    [10.6, 2.6, 7.1, 'pillar_6'],
  ];
  for (const [px, pz, top, name] of pillars) {
    const h = top + 0.2;
    const p = new THREE.Mesh(S.geo!.pillar, M.steel);
    p.scale.y = h;
    p.position.set(px, top / 2 - 0.1, pz);
    addPart(p, name, { dir: new THREE.Vector3(0, 1, 0), dist: 5 });
    scene.add(p);
  }

  /* ---- extra plate screws ---- */
  addScrew(-10.5, 0.16, 5.5, 'screw_6', 0.2);
  addScrew(13.0, 0.16, -5.5, 'screw_7', 1.5);

  /* ---- labels ---- */
  const labelData: [string, number, number, number][] = [
    ['BARREL', POS.barrel.x, 5.6, POS.barrel.z],
    ['CENTRE WHEEL', POS.center.x, 6.9, POS.center.z],
    ['THIRD WHEEL', POS.third.x, 6.9, POS.third.z],
    ['FOURTH WHEEL', POS.fourth.x, 7.4, POS.fourth.z],
    ['ESCAPE WHEEL', POS.escape.x, 7.4, POS.escape.z],
    ['PALLET FORK', PALLET.x, 6.6, PALLET.z],
    ['BALANCE', BALANCE.x, 8.6, BALANCE.z],
    ['HAIRSPRING', 6.6, 8.0, 1.8],
    ['CROWN', 15.4, 4.6, 0.05],
    ['TRAIN BRIDGE', -3.2, 7.6, -2.4],
    ['BALANCE COCK', 9.6, 9.4, -1.4],
    ['RATCHET & CLICK', -2.2, 6.4, 3.0],
  ];
  for (const [text, x, y, z] of labelData) {
    const sp = labelSprite(text);
    sp.position.set(x, y, z);
    scene.add(sp);
  }

  computePhases();
}

function computePhases(): void {
  const phiBC = Math.atan2(POS.center.z - POS.barrel.z, POS.center.x - POS.barrel.x);
  setPhase('center', phaseForPair(TEETH.barrel, PINION.center, phiBC, 0));
  const phiCT = Math.atan2(POS.third.z - POS.center.z, POS.third.x - POS.center.x);
  setPhase('third', phaseForPair(TEETH.center, PINION.third, phiCT, getPhase('center')));
  const phiTF = Math.atan2(POS.fourth.z - POS.third.z, POS.fourth.x - POS.third.x);
  setPhase('fourth', phaseForPair(TEETH.third, PINION.fourth, phiTF, getPhase('third')));
  const phiFE = Math.atan2(POS.escape.z - POS.fourth.z, POS.escape.x - POS.fourth.x);
  setPhase('escape', phaseForPair(TEETH.fourth, PINION.escape, phiFE, getPhase('fourth')));
}

/* ============================================================
   5. SIMULATION & ANIMATION
   ============================================================ */

function state(): Record<string, number> {
  const t = S.time;
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (2 * Math.PI / 30);
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * PINION.fourth) / TEETH.third;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * PINION.center) / TEETH.barrel;
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

function applyState(a: Record<string, number>): void {
  for (const r of S.rotators) {
    const ang = a[r.key] + r.phase;
    for (const o of r.objs) o.rotation.y = ang;
  }
  // hairspring breathing with the balance
  const breathe = 1 + 0.045 * Math.sin(2 * Math.PI * 2.5 * a.t);
  for (const p of S.parts) {
    if (p.name === 'hairspring') {
      p.scale.x = breathe;
      p.scale.z = breathe;
    }
  }
}

function reset(): void {
  S.time = 0;
  applyState(state());
}

function step(dt: number): void {
  S.time += dt;
}

function explode(f: number): void {
  S.exploded = f;
  for (const p of S.explodables) {
    p.obj.position.copy(p.base).addScaledVector(p.dir, p.dist * f);
  }
}

function animateExplode(dt: number): void {
  if (Math.abs(S.explodeTarget - S.exploded) < 0.001) {
    S.exploded = S.explodeTarget;
    return;
  }
  const dir = Math.sign(S.explodeTarget - S.exploded);
  S.exploded += dir * Math.min(Math.abs(S.explodeTarget - S.exploded), dt * 1.4);
  explode(S.exploded);
}

/* ============================================================
   6. INTERACTION (keys, buttons, resize)
   ============================================================ */

function initInteraction(): void {
  const ui = document.createElement('div');
  ui.style.cssText = 'position:fixed;top:10px;left:10px;z-index:10;color:#ccc;font:12px/1.6 monospace;background:rgba(10,10,12,0.55);padding:10px 12px;border-radius:8px;border:1px solid #333;';
  ui.innerHTML = 'ETA/Unitas 6497-1 &mdash; working model<br>drag: orbit &middot; wheel: zoom<br><b>E</b> explode/assemble &middot; <b>Space</b> pause &middot; <b>B</b> depth of field';
  document.body.appendChild(ui);

  const btnRow = document.createElement('div');
  btnRow.style.cssText = 'position:fixed;top:10px;right:10px;z-index:10;display:flex;gap:8px;';
  const bExplode = document.createElement('button');
  bExplode.textContent = 'Explode / Assemble (E)';
  bExplode.style.cssText = 'padding:8px 14px;background:#1c1e24;color:#eee;border:1px solid #444;border-radius:6px;cursor:pointer;font:13px monospace;';
  const bPause = document.createElement('button');
  bPause.textContent = 'Pause (Space)';
  bPause.style.cssText = 'padding:8px 14px;background:#1c1e24;color:#eee;border:1px solid #444;border-radius:6px;cursor:pointer;font:13px monospace;';
  btnRow.appendChild(bExplode);
  btnRow.appendChild(bPause);
  document.body.appendChild(btnRow);

  bExplode.addEventListener('click', () => { S.explodeTarget = S.explodeTarget > 0.5 ? 0 : 1; });
  bPause.addEventListener('click', () => {
    S.paused = !S.paused;
    bPause.textContent = S.paused ? 'Resume (Space)' : 'Pause (Space)';
  });

  window.addEventListener('keydown', (e: KeyboardEvent) => {
    if (e.code === 'KeyE') {
      S.explodeTarget = S.explodeTarget > 0.5 ? 0 : 1;
    } else if (e.code === 'Space') {
      e.preventDefault();
      S.paused = !S.paused;
      bPause.textContent = S.paused ? 'Resume (Space)' : 'Pause (Space)';
    } else if (e.code === 'KeyB') {
      S.dof = !S.dof;
    }
  });

  window.addEventListener('resize', () => {
    const w = window.innerWidth;
    const h = window.innerHeight;
    S.camera!.aspect = w / h;
    S.camera!.updateProjectionMatrix();
    S.renderer!.setSize(w, h);
    S.composer!.setSize(w, h);
    fixBokehSize();
  });
}

/* ============================================================
   7. MAIN LOOP & BOOTSTRAP
   ============================================================ */

function tick(): void {
  const delta = Math.min(S.clock.getDelta(), 0.1);
  if (!S.paused) {
    step(Math.min(delta, 1 / 30));
  }
  animateExplode(delta);
  applyState(state());
  if (S.bokeh) {
    S.bokeh.enabled = S.dof;
    const u = (S.bokeh as any).uniforms as Record<string, { value: number }> | undefined;
    if (u && u['focus']) u['focus'].value = S.camera!.position.distanceTo(S.controls!.target);
  }
  S.controls!.update();
  S.composer!.render();
  if (!S.ready) {
    S.ready = true;
    (window as any).__ready = true;
  }
}

function main(): void {
  initRendererScene();
  initLights();
  initMaterials();
  buildMovement();
  initInteraction();

  const watch: Record<string, unknown> = {
    parts: S.parts,
    reset,
    step,
    state,
    explode,
  };
  Object.defineProperty(watch, 't', { get: () => S.time, configurable: true });
  Object.defineProperty(watch, 'paused', {
    get: () => S.paused,
    set: (v: boolean) => { S.paused = !!v; },
    configurable: true,
  });
  S.watch = watch;

  (window as any).__scene = S.scene;
  (window as any).__camera = S.camera;
  (window as any).__renderer = S.renderer;
  (window as any).__watch = watch;

  reset();
  explode(0);

  S.renderer!.setAnimationLoop(tick);
}

main();
```