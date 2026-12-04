```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ================= renderer / scene =================
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0d12);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.5, 300);
camera.position.set(17, 40, 33);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.6, -0.5);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 13;
controls.maxDistance = 110;
controls.maxPolarAngle = Math.PI * 0.47;

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ================= lights (studio macro) =================
const key = new THREE.DirectionalLight(0xffffff, 3.1);
key.position.set(24, 38, 18);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 8; key.shadow.camera.far = 110;
key.shadow.camera.left = -30; key.shadow.camera.right = 30;
key.shadow.camera.top = 30; key.shadow.camera.bottom = -30;
key.shadow.bias = -0.0004; key.shadow.normalBias = 0.035;
scene.add(key);
const fill = new THREE.DirectionalLight(0xcdd7ff, 0.55); fill.position.set(-26, 15, -7); scene.add(fill);
const rim = new THREE.DirectionalLight(0xffe0b3, 1.55); rim.position.set(-5, 26, -32); scene.add(rim);
scene.add(new THREE.HemisphereLight(0xa7b4c8, 0x10131a, 0.5));

// ================= procedural textures =================
function roundedRectPath(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y); ctx.arcTo(x + w, y, x + w, y + r, r);
  ctx.lineTo(x + w, y + h - r); ctx.arcTo(x + w, y + h, x + w - r, y + h, r);
  ctx.lineTo(x + r, y + h); ctx.arcTo(x, y + h, x, y + h - r, r);
  ctx.lineTo(x, y + r); ctx.arcTo(x, y, x + r, y, r);
  ctx.closePath();
}
function makePerlageTexture(): THREE.CanvasTexture {
  const s = 1024;
  const c = document.createElement('canvas'); c.width = c.height = s;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#b9bdc9'; ctx.fillRect(0, 0, s, s);
  const r = 44;
  for (let row = -1; row < s / r + 1; row++) {
    for (let col = -1; col < s / r + 1; col++) {
      const cx = col * r + (row % 2 ? r * 0.5 : 0);
      const cy = row * r;
      const g = ctx.createRadialGradient(cx - r * 0.22, cy - r * 0.24, 4, cx, cy, r * 0.98);
      g.addColorStop(0, 'rgba(255,255,255,0.55)');
      g.addColorStop(0.5, 'rgba(215,218,226,0.32)');
      g.addColorStop(0.92, 'rgba(78,82,96,0.55)');
      g.addColorStop(1, 'rgba(70,74,88,0.0)');
      ctx.beginPath(); ctx.arc(cx, cy, r * 0.96, 0, Math.PI * 2); ctx.fillStyle = g; ctx.fill();
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}
function makeGenevaTexture(): THREE.CanvasTexture {
  const w = 512, h = 512;
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const ctx = c.getContext('2d')!;
  for (let y = 0; y < h; y++) {
    const s = (Math.sin(y * 0.052) + 1) / 2;
    const v = 128 + 105 * s;
    ctx.fillStyle = `rgb(${v + 12},${(v * 0.84) | 0},${(v * 0.52) | 0})`;
    ctx.fillRect(0, y, w, 1);
  }
  // subtle sheen noise
  for (let i = 0; i < 2200; i++) {
    const x = Math.random() * w, y = Math.random() * h;
    ctx.fillStyle = `rgba(255,255,255,${Math.random() * 0.045})`;
    ctx.fillRect(x, y, 1.4, 1.4);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}
function makeEngravingTexture(): THREE.CanvasTexture {
  const w = 1024, h = 320;
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const ctx = c.getContext('2d')!;
  ctx.clearRect(0, 0, w, h);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const lines: Array<[string, number, string]> = [
    ['UNITAS 6497', 92, '600 92px Georgia, "Times New Roman", serif'],
    ['17 JEWELS', 178, '600 66px Georgia, "Times New Roman", serif'],
    ['SWISS MADE', 258, 'italic 600 44px Georgia, "Times New Roman", serif'],
  ];
  for (const [txt, y, font] of lines) {
    ctx.font = font;
    ctx.fillStyle = 'rgba(255,238,190,0.4)'; ctx.fillText(txt, w / 2, y + 5);
    ctx.fillStyle = 'rgba(66,46,18,0.95)'; ctx.fillText(txt, w / 2, y);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

// ================= materials =================
const M = {
  brass: new THREE.MeshPhysicalMaterial({ color: 0xc9a24b, metalness: 1.0, roughness: 0.26, clearcoat: 0.35, clearcoatRoughness: 0.3 }),
  steel: new THREE.MeshPhysicalMaterial({ color: 0xe7e9ef, metalness: 1.0, roughness: 0.16, clearcoat: 0.55, clearcoatRoughness: 0.22 }),
  steelDark: new THREE.MeshPhysicalMaterial({ color: 0x99a0ad, metalness: 1.0, roughness: 0.32 }),
  blued: new THREE.MeshPhysicalMaterial({ color: 0x1f4d8f, metalness: 0.85, roughness: 0.2, clearcoat: 0.7, clearcoatRoughness: 0.18 }),
  gold: new THREE.MeshPhysicalMaterial({ color: 0xe0ac3f, metalness: 1.0, roughness: 0.22, clearcoat: 0.5, clearcoatRoughness: 0.2 }),
  hairspring: new THREE.MeshPhysicalMaterial({ color: 0x2a4fa8, metalness: 0.9, roughness: 0.18, clearcoat: 0.6, clearcoatRoughness: 0.2 }),
  ruby: new THREE.MeshPhysicalMaterial({ color: 0xb01030, metalness: 0, roughness: 0.12, transmission: 0.68, thickness: 0.9, ior: 1.77, attenuationColor: new THREE.Color(0xff2040), attenuationDistance: 1.6, clearcoat: 1, clearcoatRoughness: 0.08, emissive: new THREE.Color(0x2c000a), emissiveIntensity: 0.6 }),
};
M.brass.envMapIntensity = 1.15;
M.steel.envMapIntensity = 1.1;
const plateTopMat = new THREE.MeshPhysicalMaterial({ map: makePerlageTexture(), metalness: 0.75, roughness: 0.42, envMapIntensity: 0.9 });
const plateSideMat = new THREE.MeshPhysicalMaterial({ color: 0x848b9b, metalness: 0.9, roughness: 0.45 });
const plateBottomMat = new THREE.MeshPhysicalMaterial({ color: 0x4c525e, metalness: 0.85, roughness: 0.55 });
const bridgeMat = new THREE.MeshPhysicalMaterial({ map: makeGenevaTexture(), color: 0xffffff, metalness: 0.82, roughness: 0.3, clearcoat: 0.35, clearcoatRoughness: 0.25, envMapIntensity: 1.05 });
const engravingMat = new THREE.MeshBasicMaterial({ map: makeEngravingTexture(), transparent: true, depthWrite: false });

// ================= geometry helpers =================
function gearShape(teeth: number, module: number): THREE.Shape {
  const pitch = (module * teeth) / 2;
  const root = pitch - module * 0.82;
  const tip = pitch + module * 0.62;
  const pa = (Math.PI * 2) / teeth;
  const shape = new THREE.Shape();
  for (let i = 0; i < teeth; i++) {
    const a = i * pa;
    const P = (r: number, f: number): [number, number] => [Math.cos(a + pa * f) * r, Math.sin(a + pa * f) * r];
    const [x1, y1] = P(root, 0.06); const [x2, y2] = P(root, 0.36);
    const [x3, y3] = P(tip, 0.44); const [x4, y4] = P(tip, 0.58); const [x5, y5] = P(root, 0.70);
    if (i === 0) shape.moveTo(x1, y1); else shape.lineTo(x1, y1);
    shape.lineTo(x2, y2); shape.lineTo(x3, y3); shape.lineTo(x4, y4); shape.lineTo(x5, y5);
  }
  shape.closePath();
  return shape;
}
function gearGeometry(teeth: number, module: number, thickness: number, innerR: number): { geo: THREE.BufferGeometry; rootR: number; tipR: number; pitch: number } {
  const shape = gearShape(teeth, module);
  const hole = new THREE.Path(); hole.absarc(0, 0, innerR, 0, Math.PI * 2, true);
  shape.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness, bevelEnabled: true, bevelThickness: 0.045, bevelSize: 0.045, bevelSegments: 2, curveSegments: 22,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  const pitch = (module * teeth) / 2;
  return { geo, rootR: pitch - module * 0.82, tipR: pitch + module * 0.62, pitch };
}
function roundedRectShape(x0: number, y0: number, x1: number, y1: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(x0 + r, y0);
  s.lineTo(x1 - r, y0); s.absarc(x1 - r, y0 + r, r, -Math.PI / 2, 0, false);
  s.lineTo(x1, y1 - r); s.absarc(x1 - r, y1 - r, r, 0, Math.PI / 2, false);
  s.lineTo(x0 + r, y1); s.absarc(x0 + r, y1 - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(x0, y0 + r); s.absarc(x0 + r, y0 + r, r, Math.PI, Math.PI * 1.5, false);
  s.closePath();
  return s;
}
function addSpokes(group: THREE.Group, n: number, rootR: number, innerR: number, width: number, height: number, material: THREE.Material) {
  const len = rootR - innerR + 0.55;
  const mid = (innerR + rootR) / 2;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2 + Math.PI / (2 * n);
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(len, height, width), material);
    spoke.position.set(Math.cos(a) * mid, 0, Math.sin(a) * mid);
    spoke.rotation.y = -a;
    spoke.castShadow = true;
    group.add(spoke);
  }
}
function makeTrainWheel(name: string, teeth: number, module: number, thickness: number, innerR: number, spokes: number, hubR: number): THREE.Group {
  const g = new THREE.Group();
  const { geo, rootR, pitch } = gearGeometry(teeth, module, thickness, innerR);
  const rim = new THREE.Mesh(geo, M.steel);
  rim.castShadow = true; rim.receiveShadow = true;
  g.add(rim);
  addSpokes(g, spokes, rootR, innerR, teeth === 15 ? 0.46 : 1.25, thickness * 0.55, M.steel);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(hubR, hubR, thickness * 1.55, 28), M.steel);
  hub.position.y = 0.12; hub.castShadow = true;
  g.add(hub);
  g.name = name;
  g.userData = { teeth, pinion: 0, radius: pitch, pinionRadius: 0 };
  return g;
}
function makePinion(name: string, teeth: number, module: number, thickness: number): THREE.Group {
  const g = new THREE.Group();
  const { geo, pitch } = gearGeometry(teeth, module, thickness, 0.3);
  const ring = new THREE.Mesh(geo, M.brass);
  ring.castShadow = true;
  g.add(ring);
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.85, 0.16, 24), M.brass);
  collar.position.y = thickness / 2 + 0.08; collar.castShadow = true;
  g.add(collar);
  g.name = name;
  g.userData = { pinion: teeth, pinionRadius: pitch };
  return g;
}
function makeScrew(name: string, r: number, headAngle: number): THREE.Group {
  const g = new THREE.Group();
  const head = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.12, 0.3, 26), M.blued);
  head.castShadow = true;
  g.add(head);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(r * 1.42, 0.09, 0.24), new THREE.MeshStandardMaterial({ color: 0x14171d, roughness: 0.7, metalness: 0.4 }));
  slot.position.y = 0.16; slot.rotation.y = headAngle;
  g.add(slot);
  g.name = name;
  return g;
}
function makeJewel(name: string): THREE.Group {
  const g = new THREE.Group();
  const chaton = new THREE.Mesh(new THREE.TorusGeometry(0.78, 0.17, 12, 30), M.gold);
  chaton.rotation.x = Math.PI / 2;
  const ruby = new THREE.Mesh(new THREE.CylinderGeometry(0.54, 0.58, 0.3, 24), M.ruby);
  ruby.position.y = 0.05;
  g.add(chaton, ruby);
  g.name = name;
  return g;
}
function makeHand(len: number, tail: number, wBase: number, wTip: number, thick: number): THREE.Mesh {
  const shape = new THREE.Shape();
  shape.moveTo(-tail, -wBase / 2);
  shape.lineTo(len - 1.5, -wTip / 2);
  shape.lineTo(len, 0);
  shape.lineTo(len - 1.5, wTip / 2);
  shape.lineTo(-tail, wBase / 2);
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, { depth: thick, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 2, curveSegments: 8 });
  geo.rotateX(-Math.PI / 2);
  const mesh = new THREE.Mesh(geo, M.brass);
  mesh.castShadow = true;
  return mesh;
}

// ================= label sprites =================
function makeLabel(text: string): THREE.Sprite {
  const c = document.createElement('canvas'); c.width = 512; c.height = 128;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = 'rgba(16,19,26,0.82)';
  roundedRectPath(ctx, 6, 12, 500, 104, 48); ctx.fill();
  ctx.strokeStyle = 'rgba(230,208,148,0.6)'; ctx.lineWidth = 3; ctx.stroke();
  ctx.fillStyle = '#f3ecda'; ctx.font = '600 42px \"Segoe UI\", system-ui, sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 68);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false }));
  sprite.scale.set(4.6, 1.15, 1);
  sprite.renderOrder = 100;
  return sprite;
}

// ================= layout =================
const moduleSize = 0.1;
const BARREL = { teeth: 72, radius: 3.6 };
const CENTER = { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 };
const THIRD = { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 };
const FOURTH = { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 };
const ESCAPE = { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 };
const HOUR = { teeth: 96, pinion: 8, radius: 4.8, pinionRadius: 0.4 };
const HOUR_ANGLE = 155 * Math.PI / 180;

const barrelPos: [number, number] = [-7.5, -5.0];
const centerPos: [number, number] = [barrelPos[0] + 4.2 * Math.cos(30 * Math.PI / 180), barrelPos[1] + 4.2 * Math.sin(30 * Math.PI / 180)];
const thirdPos: [number, number] = [centerPos[0] + 4.5 * Math.cos(-40 * Math.PI / 180), centerPos[1] + 4.5 * Math.sin(-40 * Math.PI / 180)];
const fourthPos: [number, number] = [thirdPos[0] + 4.25 * Math.cos(62 * Math.PI / 180), thirdPos[1] + 4.25 * Math.sin(62 * Math.PI / 180)];
const escapePos: [number, number] = [fourthPos[0] + 4.4 * Math.cos(-22 * Math.PI / 180), fourthPos[1] + 4.4 * Math.sin(-22 * Math.PI / 180)];
const hourPos: [number, number] = [centerPos[0] + 5.2 * Math.cos(HOUR_ANGLE), centerPos[1] + 5.2 * Math.sin(HOUR_ANGLE)];
const balancePos: [number, number] = [escapePos[0] + 4.9 * Math.cos(70 * Math.PI / 180), escapePos[1] + 4.9 * Math.sin(70 * Math.PI / 180)];
// pallet fork pivot: between escape wheel and balance
const palletPivot: [number, number] = [escapePos[0] + 2.6 * Math.cos(70 * Math.PI / 180), escapePos[1] + 2.6 * Math.sin(70 * Math.PI / 180)];
const cockAnchor: [number, number] = [4.3, 4.9];

// ================= parts registry =================
const parts: THREE.Object3D[] = [];
const registry: Array<{ obj: THREE.Object3D; base: THREE.Vector3; explodeVec: THREE.Vector3 }> = [];
function registerPart(obj: THREE.Object3D, explodeVec: THREE.Vector3) {
  obj.userData.basePos = obj.position.clone();
  obj.userData.explodeVec = explodeVec.clone();
  scene.add(obj);
  parts.push(obj);
  registry.push({ obj, base: obj.position.clone(), explodeVec: explodeVec.clone() });
}
function radialVec(px: number, pz: number, radial: number, lift: number): THREE.Vector3 {
  const len = Math.hypot(px, pz) || 1;
  return new THREE.Vector3((px / len) * radial, lift, (pz / len) * radial);
}

// ================= main plate =================
const plateGroup = new THREE.Group();
const plateMesh = new THREE.Mesh(
  new THREE.CylinderGeometry(17, 17.25, 1.6, 96),
  [plateSideMat, plateTopMat, plateBottomMat]
);
plateMesh.position.y = -0.8;
plateMesh.castShadow = true; plateMesh.receiveShadow = true;
plateGroup.add(plateMesh);
const plateRim = new THREE.Mesh(new THREE.TorusGeometry(17.1, 0.3, 12, 96), M.steelDark);
plateRim.rotation.x = Math.PI / 2;
plateRim.position.y = -1.5; plateRim.castShadow = true;
plateGroup.add(plateRim);
plateGroup.name = 'main_plate';
registerPart(plateGroup, new THREE.Vector3(0, -4.5, 0));

// ================= floor (shadow catcher) =================
const floor = new THREE.Mesh(new THREE.CircleGeometry(80, 64), new THREE.MeshStandardMaterial({ color: 0x0d0f14, roughness: 1, metalness: 0 }));
floor.rotation.x = -Math.PI / 2;
floor.position.y = -5.4;
floor.receiveShadow = true;
scene.add(floor);

// ================= barrel =================
const barrelGroup = new THREE.Group();
barrelGroup.position.set(barrelPos[0], 0, barrelPos[1]);
const barrelBand = new THREE.Mesh(gearGeometry(72, moduleSize, 0.75, 2.8).geo, M.brass);
barrelBand.position.y = 0.72;
barrelBand.castShadow = true; barrelBand.receiveShadow = true;
barrelGroup.add(barrelBand);
const barrelBottom = new THREE.Mesh(new THREE.CylinderGeometry(3.3, 3.3, 0.14, 72), M.brass);
barrelBottom.position.y = 0.40; barrelBottom.castShadow = true;
barrelGroup.add(barrelBottom);
const barrelHub = new THREE.Mesh(new THREE.CylinderGeometry(1.32, 1.32, 1.5, 40), M.brass);
barrelHub.position.y = 1.12; barrelHub.castShadow = true;
barrelGroup.add(barrelHub);
const barrelHubCap = new THREE.Mesh(new THREE.CylinderGeometry(1.36, 1.36, 0.12, 40), M.brass);
barrelHubCap.position.y = 1.90; barrelHubCap.castShadow = true;
barrelGroup.add(barrelHubCap);
barrelGroup.name = 'mainspring_barrel';
barrelGroup.userData = { teeth: 72, pinion: 12, radius: 3.6, pinionRadius: 0.6 };
registerPart(barrelGroup, radialVec(barrelPos[0], barrelPos[1], 4.5, 2.2));
barrelGroup.add(makeLabel('Barrel'));
barrelGroup.children[barrelGroup.children.length - 1].position.set(0, 3.0, 0);

const mainspring = new THREE.Group();
mainspring.position.set(barrelPos[0], 0.68, barrelPos[1]);
{
  const turns = 5.6, outer = 3.0, inner = 1.5, endAng = Math.PI * 0.7;
  const pts: THREE.Vector3[] = [];
  const N = 460;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const ang = endAng - t * turns * Math.PI * 2;
    const r = outer - t * (outer - inner);
    pts.push(new THREE.Vector3(Math.cos(ang) * r, 0, Math.sin(ang) * r));
  }
  for (let j = 1; j <= 4; j++) {
    const r = outer + j * 0.16;
    pts.push(new THREE.Vector3(Math.cos(endAng) * r, 0, Math.sin(endAng) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 760, 0.095, 6, false), M.steelDark);
  tube.castShadow = true;
  mainspring.add(tube);
}
mainspring.name = 'mainspring';
registerPart(mainspring, radialVec(barrelPos[0], barrelPos[1], 4.5, 6.5));

const arbor = new THREE.Group();
arbor.position.set(barrelPos[0], 0, barrelPos[1]);
const arborShaft = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.52, 2.15, 24), M.steel);
arborShaft.position.y = 1.05; arborShaft.castShadow = true;
arbor.add(arborShaft);
const arborCap = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.68, 0.14, 24), M.gold);
arborCap.position.y = 2.2; arborCap.castShadow = true;
arbor.add(arborCap);
arbor.name = 'arbor';
registerPart(arbor, radialVec(barrelPos[0], barrelPos[1], 4.5, 7.5));

// ================= train wheels =================
function placeWheel(name: string, teeth: number, thickness: number, innerR: number, spokes: number, hubR: number, pos: [number, number], y: number, userData: any): THREE.Group {
  const wheel = makeTrainWheel(name, teeth, moduleSize, thickness, innerR, spokes, hubR);
  wheel.position.set(pos[0], y, pos[1]);
  Object.assign(wheel.userData, userData);
  registerPart(wheel, radialVec(pos[0], pos[1], 4.5, 2.6));
  return wheel;
}
function placePinion(name: string, teeth: number, thickness: number, pos: [number, number], y: number, userData: any): THREE.Group {
  const p = makePinion(name, teeth, moduleSize, thickness);
  p.position.set(pos[0], y, pos[1]);
  Object.assign(p.userData, userData);
  registerPart(p, radialVec(pos[0], pos[1], 5.0, 4.6));
  return p;
}
const center_wheel = placeWheel('center_wheel', 80, 0.45, 1.2, 5, 1.15, centerPos, 1.15, { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 });
const center_pinion = placePinion('center_pinion', 12, 0.42, centerPos, 0.55, { pinion: 12, pinionRadius: 0.6 });
const third_wheel = placeWheel('third_wheel', 75, 0.45, 1.15, 5, 1.1, thirdPos, 1.75, { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 });
const third_pinion = placePinion('third_pinion', 10, 0.42, thirdPos, 1.15, { pinion: 10, pinionRadius: 0.5 });
const fourth_wheel = placeWheel('fourth_wheel', 80, 0.45, 1.2, 5, 1.15, fourthPos, 2.35, { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 });
const fourth_pinion = placePinion('fourth_pinion', 10, 0.42, fourthPos, 1.75, { pinion: 10, pinionRadius: 0.5 });
const escape_wheel = placeWheel('escape_wheel', 15, 0.36, 0.34, 3, 0.62, escapePos, 2.95, { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 });
const escape_pinion = placePinion('escape_pinion', 8, 0.36, escapePos, 2.35, { pinion: 8, pinionRadius: 0.4 });

// ================= center arbor + minute works =================
const center_arbor = new THREE.Group();
center_arbor.position.set(centerPos[0], 0, centerPos[1]);
const cArmShaft = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.5, 4.25, 24), M.steel);
cArmShaft.position.y = 2.1; cArmShaft.castShadow = true;
center_arbor.add(cArmShaft);
const cArmCap = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 0.12, 24), M.gold);
cArmCap.position.y = 4.24; cArmCap.castShadow = true;
center_arbor.add(cArmCap);
center_arbor.name = 'center_arbor';
registerPart(center_arbor, radialVec(centerPos[0], centerPos[1], 5.0, 5.5));

const minute_wheel = new THREE.Group();
minute_wheel.position.set(centerPos[0], 2.55, centerPos[1]);
{
  const { geo, rootR, pitch } = gearGeometry(24, 0.2, 0.3, 1.1);
  const rim = new THREE.Mesh(geo, M.steel); rim.castShadow = true;
  minute_wheel.add(rim);
  addSpokes(minute_wheel, 5, rootR, 1.05, 0.8, 0.16, M.steel);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 0.5, 24), M.steel);
  hub.castShadow = true; minute_wheel.add(hub);
  minute_wheel.userData = { teeth: 24, pinion: 12, radius: pitch, pinionRadius: 0.6 };
  minute_wheel.name = 'minute_wheel';
}
registerPart(minute_wheel, radialVec(centerPos[0], centerPos[1], 4.5, 4.2));

const cannon_pinion = makePinion('cannon_pinion', 8, 0.1, 0.34);
cannon_pinion.position.set(centerPos[0], 3.25, centerPos[1]);
cannon_pinion.userData = { pinion: 8, pinionRadius: 0.4 };
registerPart(cannon_pinion, radialVec(centerPos[0], centerPos[1], 5.0, 4.4));

const minute_hand = new THREE.Group();
minute_hand.position.set(centerPos[0], 3.82, centerPos[1]);
const mh = makeHand(10.6, 2.1, 1.05, 0.4, 0.24);
minute_hand.add(mh);
const mhBoss = new THREE.Mesh(new THREE.CylinderGeometry(0.72, 0.72, 0.34, 24), M.brass);
mhBoss.castShadow = true; minute_hand.add(mhBoss);
minute_hand.name = 'minute_hand';
registerPart(minute_hand, radialVec(centerPos[0], centerPos[1], 3.0, 11.0));

const small_seconds = new THREE.Group();
small_seconds.position.set(fourthPos[0], 2.78, fourthPos[1]);
const ss = makeHand(5.2, 1.5, 0.7, 0.22, 0.14);
small_seconds.add(ss);
const ssBoss = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.24, 22), M.steelDark);
small_seconds.add(ssBoss);
small_seconds.name = 'small_seconds_hand';
registerPart(small_seconds, radialVec(fourthPos[0], fourthPos[1], 4.5, 4.0));

// hour works
const hour_wheel = makeTrainWheel('hour_wheel', 96, 0.1, 0.4, 1.0, 6, 1.05);
hour_wheel.position.set(hourPos[0], 3.25, hourPos[1]);
hour_wheel.userData = { teeth: 96, pinion: 8, radius: 4.8, pinionRadius: 0.4 };
{
  const arborH = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.46, 3.65, 24), M.steel);
  arborH.position.y = -1.6; arborH.castShadow = true;
  hour_wheel.add(arborH);
}
registerPart(hour_wheel, radialVec(hourPos[0], hourPos[1], 4.5, 3.4));
hour_wheel.add(makeLabel('Hour wheel'));
hour_wheel.children[hour_wheel.children.length - 1].position.set(0, 2.1, 0);

const hour_hand = new THREE.Group();
hour_hand.position.set(hourPos[0], 3.62, hourPos[1]);
hour_hand.add(makeHand(7.6, 1.7, 1.45, 0.55, 0.24));
const hhBoss = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.8, 0.36, 24), M.brass);
hhBoss.castShadow = true; hour_hand.add(hhBoss);
hour_hand.name = 'hour_hand';
registerPart(hour_hand, radialVec(hourPos[0], hourPos[1], 3.0, 10.5));

// ================= pallet fork =================
const forkBaseRot = Math.atan2(-(escapePos[1] - palletPivot[1]), escapePos[0] - palletPivot[0]);
const pallet_fork = new THREE.Group();
pallet_fork.position.set(palletPivot[0], 2.95, palletPivot[1]);
pallet_fork.rotation.y = forkBaseRot;
{
  const pivotDisc = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.78, 0.3, 26), M.steel);
  pivotDisc.castShadow = true;
  pallet_fork.add(pivotDisc);
  const tail = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.2, 0.42), M.steel);
  tail.position.set(-0.85, 0, 0); tail.castShadow = true;
  pallet_fork.add(tail);
  for (const sgn of [-1, 1]) {
    const arm = new THREE.Mesh(new THREE.BoxGeometry(1.55, 0.22, 0.34), M.steel);
    arm.position.set(1.02, 0, sgn * 0.44); arm.castShadow = true;
    pallet_fork.add(arm);
    const tip = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.22, 0.4), M.steel);
    tip.position.set(1.72, 0, sgn * 0.33);
    tip.rotation.y = -sgn * 0.62; tip.castShadow = true;
    pallet_fork.add(tip);
  }
}
pallet_fork.name = 'pallet_fork';
registerPart(pallet_fork, radialVec(palletPivot[0], palletPivot[1], 5.0, 5.5));
pallet_fork.add(makeLabel('Pallet fork'));
pallet_fork.children[pallet_fork.children.length - 1].position.set(0, 1.15, 0);

// ================= balance =================
const balance_wheel = new THREE.Group();
balance_wheel.position.set(balancePos[0], 0, balancePos[1]);
{
  const staff = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 3.5, 20), M.steel);
  staff.position.y = 1.68; staff.castShadow = true;
  balance_wheel.add(staff);
  const rimT = new THREE.Mesh(new THREE.TorusGeometry(2.35, 0.32, 16, 72), M.steel);
  rimT.rotation.x = Math.PI / 2;
  rimT.position.y = 2.95; rimT.castShadow = true;
  balance_wheel.add(rimT);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.7, 24), M.steel);
  hub.position.y = 2.95; hub.castShadow = true;
  balance_wheel.add(hub);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2;
    const arm = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.36, 0.5), M.steel);
    arm.position.set(Math.cos(a) * 1.0, 2.95, Math.sin(a) * 1.0);
    arm.rotation.y = -a; arm.castShadow = true;
    balance_wheel.add(arm);
  }
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2 + 0.35;
    const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.5, 12), M.steelDark);
    sc.geometry = sc.geometry.clone();
    sc.geometry.rotateZ(Math.PI / 2);
    sc.position.set(Math.cos(a) * 2.56, 2.95, Math.sin(a) * 2.56);
    sc.rotation.y = -a; sc.castShadow = true;
    balance_wheel.add(sc);
  }
  const collet = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.34, 0.3, 16), M.gold);
  collet.position.y = 3.38; collet.castShadow = true;
  balance_wheel.add(collet);
}
balance_wheel.name = 'balance_wheel';
registerPart(balance_wheel, radialVec(balancePos[0], balancePos[1], 4.5, 6.2));
balance_wheel.add(makeLabel('Balance'));
balance_wheel.children[balance_wheel.children.length - 1].position.set(0, 5.0, 0);

// hairspring
const hairspring = new THREE.Group();
hairspring.position.set(balancePos[0], 3.45, balancePos[1]);
{
  const endAng = Math.atan2(cockAnchor[1] - balancePos[1], cockAnchor[0] - balancePos[0]);
  const turns = 5.3, outerR = 1.85, innerR = 0.6;
  const pts: THREE.Vector3[] = [];
  const N = 420;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const ang = endAng - t * turns * Math.PI * 2;
    const r = outerR - t * (outerR - innerR);
    pts.push(new THREE.Vector3(Math.cos(ang) * r, 0, Math.sin(ang) * r));
  }
  for (let j = 1; j <= 3; j++) {
    const r = outerR + j * 0.15;
    pts.push(new THREE.Vector3(Math.cos(endAng) * r, 0, Math.sin(endAng) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 700, 0.072, 6, false), M.hairspring);
  tube.castShadow = true;
  hairspring.add(tube);
  const collet = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.24, 0.22, 16), M.hairspring);
  collet.position.y = -0.02; hairspring.add(collet);
}
hairspring.name = 'hairspring';
registerPart(hairspring, radialVec(balancePos[0], balancePos[1], 4.5, 9.2));
hairspring.add(makeLabel('Hairspring'));
hairspring.children[hairspring.children.length - 1].position.set(2.9, 0.7, 0);

// stud (hairspring anchor)
const studPos: [number, number] = [balancePos[0] + 2.1 * Math.cos(Math.atan2(cockAnchor[1] - balancePos[1], cockAnchor[0] - balancePos[0])), balancePos[1] + 2.1 * Math.sin(Math.atan2(cockAnchor[1] - balancePos[1], cockAnchor[0] - balancePos[0]))];
const stud = new THREE.Group();
stud.position.set(studPos[0], 3.5, studPos[1]);
const studPost = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.26, 0.6, 14), M.gold);
studPost.castShadow = true; stud.add(studPost);
stud.name = 'stud';
registerPart(stud, radialVec(balancePos[0], balancePos[1], 4.5, 10.2));

// balance cock
const cockLocal: [number, number][] = [];
const cockD = Math.hypot(cockAnchor[0] - balancePos[0], cockAnchor[1] - balancePos[1]);
const cockAng = Math.atan2(-(balancePos[1] - cockAnchor[1]), balancePos[0] - cockAnchor[0]);
const cockGroup = new THREE.Group();
cockGroup.position.set(cockAnchor[0], 3.62, cockAnchor[1]);
cockGroup.rotation.y = cockAng;
{
  const shape = roundedRectShape(-1.6, -1.2, cockD + 2.2, 1.2, 1.0);
  const hole = new THREE.Path(); hole.absarc(cockD, 0, 0.6, 0, Math.PI * 2, true);
  shape.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(shape, { depth: 0.42, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.12, bevelSegments: 2, curveSegments: 24 });
  geo.rotateX(-Math.PI / 2);
  const cock = new THREE.Mesh(geo, bridgeMat);
  cock.castShadow = true; cock.receiveShadow = true;
  cockGroup.add(cock);
}
cockGroup.name = 'balance_cock';
registerPart(cockGroup, radialVec(balancePos[0], balancePos[1], 3.0, 9.0));
cockGroup.add(makeLabel('Balance cock'));
cockGroup.children[cockGroup.children.length - 1].position.set(cockD / 2, 1.05, 0);
cockLocal.push([-1.0, 0], [cockD + 1.55, 0], [cockD - 1.55, 0]);

// ================= barrel / center train bridge =================
const bridgeTheta = -Math.PI / 6;
const bridgeGroup = new THREE.Group();
bridgeGroup.position.set(barrelPos[0], 1.72, barrelPos[1]);
bridgeGroup.rotation.y = bridgeTheta;
{
  const shape = roundedRectShape(-1.9, -3.2, 6.1, 3.2, 1.15);
  const h1 = new THREE.Path(); h1.absarc(0, 0, 1.45, 0, Math.PI * 2, true); shape.holes.push(h1);
  const h2 = new THREE.Path(); h2.absarc(4.2, 0, 1.55, 0, Math.PI * 2, true); shape.holes.push(h2);
  const geo = new THREE.ExtrudeGeometry(shape, { depth: 0.42, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.12, bevelSegments: 2, curveSegments: 20 });
  geo.rotateX(-Math.PI / 2);
  const bridge = new THREE.Mesh(geo, bridgeMat);
  bridge.castShadow = true; bridge.receiveShadow = true;
  bridgeGroup.add(bridge);
  // Geneva stripes decal uses the material map (already applied)
  const enc = new THREE.Mesh(new THREE.PlaneGeometry(5.0, 1.6), engravingMat);
  enc.rotation.x = -Math.PI / 2;
  enc.position.set(2.05, 0.58, 0);
  bridgeGroup.add(enc);
}
bridgeGroup.name = 'bridge_train';
registerPart(bridgeGroup, radialVec(-5.68, -3.95, 2.5, 8.5));
bridgeGroup.add(makeLabel('Train bridge'));
bridgeGroup.children[bridgeGroup.children.length - 1].position.set(2.1, 1.35, 0);

// ================= escape bridge =================
const escape_bridge = new THREE.Group();
escape_bridge.position.set(escapePos[0], 3.05, escapePos[1]);
{
  const shape = roundedRectShape(-1.5, -1.15, 1.5, 1.15, 0.65);
  const hole = new THREE.Path(); hole.absarc(0, 0, 0.7, 0, Math.PI * 2, true); shape.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(shape, { depth: 0.36, bevelEnabled: true, bevelThickness: 0.1, bevelSize: 0.1, bevelSegments: 2, curveSegments: 20 });
  geo.rotateX(-Math.PI / 2);
  const m = new THREE.Mesh(geo, bridgeMat);
  m.castShadow = true; m.receiveShadow = true;
  escape_bridge.add(m);
}
escape_bridge.name = 'escape_bridge';
registerPart(escape_bridge, radialVec(escapePos[0], escapePos[1], 2.5, 7.0));

// ================= crown / stem / ratchet (edge) =================
const crown = new THREE.Group();
crown.position.set(19.55, 1.55, 0);
{
  const body = new THREE.Mesh(new THREE.CylinderGeometry(2.05, 2.05, 1.7, 36), M.gold);
  body.geometry.rotateZ(Math.PI / 2);
  body.castShadow = true; crown.add(body);
  for (const off of [-0.62, 0, 0.62]) {
    const ridge = new THREE.Mesh(new THREE.TorusGeometry(2.03, 0.16, 12, 44), M.gold);
    ridge.geometry.rotateY(Math.PI / 2);
    ridge.position.x = off; ridge.castShadow = true; crown.add(ridge);
  }
}
crown.name = 'crown';
registerPart(crown, new THREE.Vector3(9.0, 2.0, 0));
crown.add(makeLabel('Crown'));
crown.children[crown.children.length - 1].position.set(0, 2.6, 0);

const stem = new THREE.Group();
stem.position.set(17.4, 1.55, 0);
{
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.44, 3.6, 20), M.steel);
  tube.geometry.rotateZ(Math.PI / 2);
  tube.castShadow = true; stem.add(tube);
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.05, 0.5, 20), M.steelDark);
  collar.geometry.rotateZ(Math.PI / 2);
  collar.position.x = -1.7; collar.castShadow = true; stem.add(collar);
}
stem.name = 'stem';
registerPart(stem, new THREE.Vector3(7.0, 1.5, 0));

const ratchet_wheel = new THREE.Group();
ratchet_wheel.position.set(15.9, 1.55, 0);
{
  const { geo } = gearGeometry(24, 0.115, 0.22, 0.55);
  geo.rotateY(Math.PI / 2);
  const ratchet = new THREE.Mesh(geo, M.steel);
  ratchet.castShadow = true; ratchet_wheel.add(ratchet);
}
ratchet_wheel.name = 'ratchet_wheel';
registerPart(ratchet_wheel, new THREE.Vector3(5.0, 1.8, 0));

const click = new THREE.Group();
click.position.set(16.1, 1.55, 2.2);
{
  const arm = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.28, 0.52), M.steel);
  arm.position.x = 0.5; arm.castShadow = true; click.add(arm);
  const tooth = new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.8, 10), M.steel);
  tooth.geometry.rotateZ(-Math.PI / 2);
  tooth.position.set(1.5, 0, 0); tooth.rotation.y = 0.7; tooth.castShadow = true; click.add(tooth);
}
click.name = 'click';
registerPart(click, new THREE.Vector3(6.0, 2.5, 0));

const setting_lever = new THREE.Group();
setting_lever.position.set(15.2, 1.1, -2.7);
{
  const lever = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.32, 0.62), M.steelDark);
  lever.position.set(-0.6, 0, 0); lever.rotation.y = 0.42; lever.castShadow = true; setting_lever.add(lever);
  const tooth = new THREE.Mesh(new THREE.ConeGeometry(0.26, 0.7, 10), M.steel);
  tooth.geometry.rotateZ(Math.PI / 2);
  tooth.position.set(-1.6, 0, 0); tooth.rotation.y = 0.42; tooth.castShadow = true; setting_lever.add(tooth);
}
setting_lever.name = 'setting_lever';
registerPart(setting_lever, new THREE.Vector3(7.0, 3.0, 0));

// ================= jewels (17) =================
function placeJewel(name: string, x: number, y: number, z: number) {
  const j = makeJewel(name);
  j.position.set(x, y, z);
  registerPart(j, radialVec(x, z, 3.2, 7.6));
}
// bridge jewels (positions in bridge local coords → world via bridge transform)
function bridgeLocal(lx: number, lz: number): [number, number] {
  const bx = bridgeGroup.position.x, bz = bridgeGroup.position.z;
  const th = bridgeTheta;
  return [bx + lx * Math.cos(th) + lz * Math.sin(th), bz + (-lx * Math.sin(th) + lz * Math.cos(th))];
}
function cockLocalToWorld(lx: number, lz: number): [number, number] {
  const ax = cockGroup.position.x, az = cockGroup.position.z;
  const th = cockAng;
  return [ax + lx * Math.cos(th) + lz * Math.sin(th), az + (-lx * Math.sin(th) + lz * Math.cos(th))];
}
{
  const [w1x, w1z] = bridgeLocal(0.8, 2.1); placeJewel('jewel_1', w1x, 2.34, w1z);
  const [w2x, w2z] = bridgeLocal(4.2, -2.15); placeJewel('jewel_2', w2x, 2.34, w2z);
  const [w3x, w3z] = bridgeLocal(2.0, 2.0); placeJewel('jewel_3', w3x, 2.34, w3z);
  const [w12x, w12z] = bridgeLocal(4.2, 2.1); placeJewel('jewel_12', w12x, 2.34, w12z);
  placeJewel('jewel_14', barrelPos[0], 1.99, barrelPos[1]);
  placeJewel('jewel_4', centerPos[0], 0.18, centerPos[1]);
  placeJewel('jewel_5', thirdPos[0], 0.18, thirdPos[1]);
  placeJewel('jewel_6', fourthPos[0], 0.18, fourthPos[1]);
  placeJewel('jewel_9', balancePos[0], 0.18, balancePos[1]);
  placeJewel('jewel_10', hourPos[0], 0.18, hourPos[1]);
  placeJewel('jewel_11', hourPos[0], 3.6, hourPos[1]);
  const [w7x, w7z] = [escapePos[0] + 0.72, escapePos[1] + 0.58]; placeJewel('jewel_7', w7x, 3.58, w7z);
  const [w15x, w15z] = [escapePos[0] - 0.72, escapePos[1] - 0.55]; placeJewel('jewel_15', w15x, 3.58, w15z);
  placeJewel('jewel_8', palletPivot[0], 2.66, palletPivot[1]);
  placeJewel('jewel_16', setting_lever.position.x, 1.4, setting_lever.position.z);
  const [w13x, w13z] = cockLocalToWorld(cockD - 1.55, 0); placeJewel('jewel_13', w13x, 4.06, w13z);
  placeJewel('jewel_17', balancePos[0], 4.06, balancePos[1]);
}
// pallet pivot post
const pallet_post = new THREE.Group();
pallet_post.position.set(palletPivot[0], 0, palletPivot[1]);
const ppShaft = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.46, 2.55, 20), M.steel);
ppShaft.position.y = 1.28; ppShaft.castShadow = true;
pallet_post.add(ppShaft);
pallet_post.name = 'pallet_post';
registerPart(pallet_post, radialVec(palletPivot[0], palletPivot[1], 4.5, 5.0));

// ================= screws =================
function placeScrew(name: string, x: number, y: number, z: number, r: number, angle: number) {
  const s = makeScrew(name, r, angle);
  s.position.set(x, y, z);
  registerPart(s, radialVec(x, z, 2.5, 10.5));
}
{
  const [w1x, w1z] = bridgeLocal(-1.15, -2.1); placeScrew('screw_1', w1x, 2.46, w1z, 0.95, 0.6);
  const [w2x, w2z] = bridgeLocal(-1.15, 2.1); placeScrew('screw_2', w2x, 2.46, w2z, 0.95, 2.4);
  const [w3x, w3z] = cockLocalToWorld(-1.0, 0); placeScrew('screw_3', w3x, 4.4, w3z, 0.72, 1.1);
  const [w4x, w4z] = cockLocalToWorld(cockD + 1.55, 0); placeScrew('screw_4', w4x, 4.4, w4z, 0.72, 2.9);
  const [w5x, w5z] = [escapePos[0] - 0.7, escapePos[1] + 0.85]; placeScrew('screw_5', w5x, 3.72, w5z, 0.72, 1.7);
  // plate screws (decorative anchors)
  placeScrew('screw_6', 12.0, 0.32, 6.0, 1.1, 0.35);
  placeScrew('screw_7', -13.2, 0.32, -7.6, 1.1, 1.4);
  placeScrew('screw_8', -12.6, 0.32, 7.6, 1.1, 2.6);
}

// labels for a few more parts
center_wheel.add(makeLabel('Center wheel'));
center_wheel.children[center_wheel.children.length - 1].position.set(0, 2.2, 0);
third_wheel.add(makeLabel('Third wheel'));
third_wheel.children[third_wheel.children.length - 1].position.set(0, 2.9, 0);
fourth_wheel.add(makeLabel('Fourth wheel'));
fourth_wheel.children[fourth_wheel.children.length - 1].position.set(0, 2.9, 0);
escape_wheel.add(makeLabel('Escape wheel'));
escape_wheel.children[escape_wheel.children.length - 1].position.set(0, 1.35, 0);

// label sprites should not rotate with wheels — sprites face camera automatically; children of rotated parts are fine
// ================= verification — all parts unique =================
const seen = new Set<string>();
for (const p of parts) {
  if (!p.name || seen.has(p.name)) {
    console.warn('Duplicate/empty part name:', p.name);
  }
  seen.add(p.name);
}
const names = parts.map(p => p.name);

// ================= simulation core =================
let t = 0;
function state() {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (2 * Math.PI / 30);
  const fourth = 2 * Math.PI * tau / 60;
  const third = -fourth * (FOURTH.pinion / THIRD.teeth);
  const center = 2 * Math.PI * tau / 3600;
  const barrel = -center * (CENTER.pinion / BARREL.teeth);
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

const watch = {
  t: 0,
  paused: false,
  parts: parts,
  reset() { t = 0; watch.t = 0; },
  step(dt: number) { t += Math.max(0, dt); watch.t = t; },
  state: () => state(),
  explode(f: number) { setExplode(f, true); },
};
(window as any).__watch = watch;

function setExplode(f: number, immediate: boolean) {
  explodeCur = immediate ? f : explodeCur;
  explodeTarget = f;
  if (immediate) applyExplode(f);
}

// ================= explode =================
let explodeCur = 0;
let explodeTarget = 0;
function applyExplode(f: number) {
  for (const e of registry) {
    e.obj.position.copy(e.base).addScaledVector(e.explodeVec, f);
  }
}

// ================= UI =================
const style = document.createElement('style');
style.textContent = `
  #ui-panel { position: fixed; left: 14px; bottom: 14px; z-index: 10; display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  .ui-btn { background: rgba(18,22,30,0.82); color: #ece4cf; border: 1px solid rgba(224,190,110,0.45); border-radius: 9px; padding: 9px 15px; font: 600 13px "Segoe UI", system-ui, sans-serif; letter-spacing: 0.4px; cursor: pointer; backdrop-filter: blur(6px); transition: all 0.15s ease; }
  .ui-btn:hover { background: rgba(40,48,64,0.9); border-color: rgba(240,205,120,0.8); transform: translateY(-1px); }
  #ui-title { position: fixed; left: 16px; top: 14px; z-index: 10; pointer-events: none; }
  #ui-title h1 { margin: 0; font: 700 19px Georgia, serif; color: #efe6cf; letter-spacing: 1.5px; text-shadow: 0 2px 12px rgba(0,0,0,0.8); }
  #ui-title p { margin: 3px 0 0 0; font: 500 11px "Segoe UI", system-ui, sans-serif; color: #9aa3b5; letter-spacing: 1.1px; text-transform: uppercase; }
  #ui-readout { position: fixed; right: 16px; top: 14px; z-index: 10; background: rgba(18,22,30,0.75); border: 1px solid rgba(224,190,110,0.3); color: #e8dfc7; border-radius: 9px; padding: 7px 12px; font: 600 12px "Segoe UI", system-ui, sans-serif; letter-spacing: 0.6px; }
`;
document.head.appendChild(style);
const titleDiv = document.createElement('div');
titleDiv.id = 'ui-title';
titleDiv.innerHTML = '<h1>UNITAS 6497-1</h1><p>17 Jewels · 18 000 vph · Swiss Lever</p>';
document.body.appendChild(titleDiv);
const readout = document.createElement('div');
readout.id = 'ui-readout';
readout.textContent = 't = 0.00 s';
document.body.appendChild(readout);
const panel = document.createElement('div');
panel.id = 'ui-panel';
const btnExplode = document.createElement('button'); btnExplode.className = 'ui-btn'; btnExplode.textContent = 'Explode view';
const btnPause = document.createElement('button'); btnPause.className = 'ui-btn'; btnPause.textContent = 'Pause';
const btnReset = document.createElement('button'); btnReset.className = 'ui-btn'; btnReset.textContent = 'Reset';
panel.appendChild(btnExplode); panel.appendChild(btnPause); panel.appendChild(btnReset);
document.body.appendChild(panel);
function updateButtons() {
  btnExplode.textContent = explodeTarget > 0.5 ? 'Assemble' : 'Explode view';
  btnPause.textContent = watch.paused ? 'Resume' : 'Pause';
}
function toggleExplode() { explodeTarget = explodeTarget > 0.5 ? 0 : 1; updateButtons(); }
function togglePause() { watch.paused = !watch.paused; updateButtons(); }
btnExplode.addEventListener('click', toggleExplode);
btnPause.addEventListener('click', togglePause);
btnReset.addEventListener('click', () => { watch.reset(); });
window.addEventListener('keydown', (e) => {
  if (e.code === 'KeyE') toggleExplode();
  if (e.code === 'Space') { togglePause(); e.preventDefault(); }
});
updateButtons();

// ================= per-frame update =================
function update(s: ReturnType<typeof state>) {
  barrelGroup.rotation.y = -s.barrel;
  mainspring.rotation.y = -s.barrel;
  center_wheel.rotation.y = -s.center;
  center_pinion.rotation.y = -s.center;
  center_arbor.rotation.y = -s.center;
  minute_wheel.rotation.y = -s.center;
  cannon_pinion.rotation.y = -s.center;
  minute_hand.rotation.y = Math.PI / 2 - s.minute;
  third_wheel.rotation.y = -s.third;
  third_pinion.rotation.y = -s.third;
  fourth_wheel.rotation.y = -s.fourth;
  fourth_pinion.rotation.y = -s.fourth;
  small_seconds.rotation.y = Math.PI / 2 - s.second;
  escape_wheel.rotation.y = -s.escape;
  escape_pinion.rotation.y = -s.escape;
  hour_wheel.rotation.y = -s.hour;
  hour_hand.rotation.y = Math.PI / 2 - s.hour;
  pallet_fork.rotation.y = forkBaseRot + s.pallet;
  balance_wheel.rotation.y = -s.balance;
  const breathe = s.balance / (1.2 * Math.PI);
  const sc = 1 + 0.075 * breathe;
  hairspring.scale.set(sc, 1, sc);
  hairspring.rotation.y = -s.balance * 0.1;
}

// ================= main loop =================
let prevT: number | null = null;
renderer.setAnimationLoop((now) => {
  if (prevT === null) prevT = now;
  const delta = Math.min((now - prevT) / 1000, 0.1);
  prevT = now;
  if (!watch.paused) watch.step(Math.min(delta, 1 / 30));
  if (Math.abs(explodeCur - explodeTarget) > 1e-4) {
    explodeCur += (explodeTarget - explodeCur) * Math.min(1, delta * 5.5);
    if (Math.abs(explodeTarget - explodeCur) < 1e-3) explodeCur = explodeTarget;
    applyExplode(explodeCur);
  }
  update(watch.state());
  readout.textContent = `t = ${watch.t.toFixed(2)} s · beats = ${Math.floor(5 * watch.t)}`;
  controls.update();
  renderer.render(scene, camera);
  (window as any).__ready = true;
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ================= expose for testing =================
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

// label list of main parts (for tests/debugging)
(window as any).__partNames = names;
```