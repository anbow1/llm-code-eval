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
