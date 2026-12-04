```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';

// ============================================================
//  ETA / Unitas 6497-1  —  working hand-wound movement model
//  1 unit = 1 mm, plate horizontal (x-z), wheel axes along y.
// ============================================================

const MODULE = 0.1;                 // gear module (mm)
const BEATS_PER_SEC = 5;            // 2.5 Hz
const ESCAPE_TEETH = 15;

// ---------------------------- train definition ----------------------------
const TRAIN = {
  barrel:  { name: 'barrel',  x: 0,    z: 4.2,  teeth: 72 },
  center:  { name: 'center',  x: 0,    z: 0,    teeth: 80,  pinion: 12 },
  third:   { name: 'third',   x: 4.5,  z: 0,    teeth: 75,  pinion: 10 },
  fourth:  { name: 'fourth',  x: 4.5,  z: -4.25, teeth: 80, pinion: 10 },
  escape:  { name: 'escape',  x: 0.1,  z: -4.25, teeth: 15, pinion: 8 },
};
TRAIN.barrel.pinion = 0; // barrel has no pinion (it is driven by the crown)
const R = (t: number) => (MODULE * t) / 2;
for (const k of Object.values(TRAIN)) {
  (k as any).radius = R((k as any).teeth);
  (k as any).pinionRadius = (k as any).pinion ? R((k as any).pinion) : 0;
}
const C = TRAIN.center as any, B = TRAIN.barrel as any, T = TRAIN.third as any,
      F = TRAIN.fourth as any, E = TRAIN.escape as any;

// motion work (exact 12 : 1, same module so both meshes close)
const MOTION = {
  cannon: { teeth: 15 },          // r 0.75   coaxial with center
  minute: { teeth: 45 },          // r 2.25   on arbor at distance 3.0
  minutePinion: { teeth: 12 },    // r 0.6
  hour: { teeth: 48 },            // r 2.4    coaxial with center
};
MOTION.minuteArborAngle = Math.PI;            // arbor at (-3, 0)
MOTION.minuteArborDist = R(MOTION.cannon.teeth) + R(MOTION.minute.teeth); // 3.0

// ---------------------------- renderer / scene ----------------------------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0a0c);
scene.fog = new THREE.Fog(0x0a0a0c, 60, 140);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 400);
camera.position.set(16, 26, 30);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0.6, 1.0, -0.6);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 6;
controls.maxDistance = 120;
controls.maxPolarAngle = Math.PI * 0.62;

// label renderer (DOM overlays)
const labelRenderer = new CSS2DRenderer();
labelRenderer.setSize(window.innerWidth, window.innerHeight);
Object.assign(labelRenderer.domElement.style, {
  position: 'absolute', top: '0', left: '0', pointerEvents: 'none', zIndex: '5',
});
document.body.appendChild(labelRenderer.domElement);

// ---------------------------- procedural textures ----------------------------
function canvasTex(size: number, draw: (g: CanvasRenderingContext2D, s: number) => void, repeat = 1) {
  const cv = document.createElement('canvas');
  cv.width = cv.height = size;
  const g = cv.getContext('2d')!;
  draw(g, size);
  const tex = new THREE.CanvasTexture(cv);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeat, repeat);
  tex.anisotropy = 8;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// Geneva stripes (côtes de Genève)
const stripesTex = canvasTex(512, (g, s) => {
  g.fillStyle = '#8f8f94'; g.fillRect(0, 0, s, s);
  const band = s / 7;
  for (let i = 0; i < 8; i++) {
    const x = i * band;
    const gr = g.createLinearGradient(x, 0, x + band, 0);
    gr.addColorStop(0, '#6d6d73');
    gr.addColorStop(0.35, '#c9c9cf');
    gr.addColorStop(0.65, '#b4b4bb');
    gr.addColorStop(1, '#63636a');
    g.fillStyle = gr;
    g.fillRect(x, 0, band + 1, s);
    // circular brushing streaks inside each band
    g.globalAlpha = 0.10;
    for (let k = 0; k < 40; k++) {
      g.strokeStyle = k % 2 ? '#ffffff' : '#55555c';
      g.beginPath();
      const yy = Math.random() * s, rr = 60 + Math.random() * 160;
      g.arc(x + band / 2, yy, rr, Math.PI * 0.15, Math.PI * 0.85);
      g.stroke();
    }
    g.globalAlpha = 1;
  }
}, 1);

// perlage (overlapping circular grain)
const perlageTex = canvasTex(512, (g, s) => {
  g.fillStyle = '#9a7b33'; g.fillRect(0, 0, s, s);
  const r = s / 12;
  for (let row = 0; row < 14; row++) {
    for (let col = 0; col < 14; col++) {
      const x = col * r * 1.05 + (row % 2 ? r * 0.52 : 0);
      const y = row * r * 0.92;
      const gr = g.createRadialGradient(x, y, r * 0.1, x, y, r);
      gr.addColorStop(0, 'rgba(255,235,180,0.20)');
      gr.addColorStop(0.75, 'rgba(120,90,30,0.10)');
      gr.addColorStop(1, 'rgba(60,40,10,0.28)');
      g.fillStyle = gr;
      g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    }
  }
}, 3);

// engraved movement text
const engravingTex = canvasTex(1024, (g, s) => {
  g.clearRect(0, 0, s, s);
  g.fillStyle = 'rgba(30,30,34,0.95)';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = '600 74px Georgia, serif';
  g.fillText('UNITAS', s / 2, s * 0.30);
  g.font = '600 60px Georgia, serif';
  g.fillText('6497', s / 2, s * 0.52);
  g.font = '600 44px Georgia, serif';
  g.fillText('17 JEWELS', s / 2, s * 0.70);
  g.font = '600 40px Georgia, serif';
  g.fillText('SWISS MADE', s / 2, s * 0.86);
});

// ---------------------------- materials ----------------------------
const matBrass = new THREE.MeshPhysicalMaterial({           // gilt main plate
  color: 0xb08a3e, metalness: 1.0, roughness: 0.42,
  map: perlageTex, roughnessMap: perlageTex, envMapIntensity: 0.9,
});
const matBrassPlain = new THREE.MeshPhysicalMaterial({
  color: 0xb08a3e, metalness: 1.0, roughness: 0.38, envMapIntensity: 0.9,
});
const matRhodium = new THREE.MeshPhysicalMaterial({         // striped bridges
  color: 0xdfe3e6, metalness: 1.0, roughness: 0.30,
  map: stripesTex, roughnessMap: stripesTex, envMapIntensity: 1.0,
});
const matSteel = new THREE.MeshPhysicalMaterial({           // polished steel wheels
  color: 0xf2f4f6, metalness: 1.0, roughness: 0.16, envMapIntensity: 1.15,
});
const matSteelDark = new THREE.MeshPhysicalMaterial({
  color: 0x9aa0a6, metalness: 1.0, roughness: 0.3, envMapIntensity: 0.9,
});
const matBlued = new THREE.MeshPhysicalMaterial({           // heat-blued screws
  color: 0x2a4d8f, metalness: 1.0, roughness: 0.18, envMapIntensity: 1.2,
});
const matHairspring = new THREE.MeshPhysicalMaterial({      // blued hairspring
  color: 0x27408b, metalness: 0.9, roughness: 0.25, envMapIntensity: 1.2,
});
const matRuby = new THREE.MeshPhysicalMaterial({            // ruby jewels
  color: 0xc01030, metalness: 0.0, roughness: 0.12,
  transmission: 0.55, thickness: 0.6, ior: 1.76,
  clearcoat: 1.0, clearcoatRoughness: 0.08,
  attenuationColor: new THREE.Color(0xd00030), attenuationDistance: 1.5,
  envMapIntensity: 1.2,
});
const matGold = new THREE.MeshPhysicalMaterial({            // chatons
  color: 0xd9a83c, metalness: 1.0, roughness: 0.15, envMapIntensity: 1.2,
});
const matHand = new THREE.MeshPhysicalMaterial({
  color: 0xe8c35a, metalness: 1.0, roughness: 0.2, envMapIntensity: 1.1,
});
const matDark = new THREE.MeshPhysicalMaterial({ color: 0x1c1c1f, metalness: 0.6, roughness: 0.6 });

// ---------------------------- helpers ----------------------------
const parts: THREE.Object3D[] = [];
const partByName = new Map<string, THREE.Object3D>();
function addPart(obj: THREE.Object3D, name: string): THREE.Object3D {
  obj.name = name;
  parts.push(obj);
  partByName.set(name, obj);
  scene.add(obj);
  return obj;
}
function mesh(geo: THREE.BufferGeometry, mat: THREE.Material, name: string, parent: THREE.Object3D) {
  const m = new THREE.Mesh(geo, mat);
  m.name = name;
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

// toothed gear outline (trapezoidal teeth)
function gearShape(teeth: number, radius: number, mod: number, holeRadius = 0) {
  const s = new THREE.Shape();
  const pitch = (Math.PI * 2) / teeth;
  const rOut = radius + mod * 0.85;
  const rRoot = Math.max(radius - mod * 1.05, holeRadius + mod * 0.4);
  const pt = (a: number, r: number) => new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r);
  for (let i = 0; i < teeth; i++) {
    const a = i * pitch;
    const pts = [
      pt(a, rRoot), pt(a + pitch * 0.22, rRoot),
      pt(a + pitch * 0.36, rOut), pt(a + pitch * 0.64, rOut),
      pt(a + pitch * 0.78, rRoot), pt(a + pitch, rRoot),
    ];
    if (i === 0) s.moveTo(pts[0].x, pts[0].y);
    else s.lineTo(pts[0].x, pts[0].y);
    for (let k = 1; k < pts.length; k++) s.lineTo(pts[k].x, pts[k].y);
  }
  s.closePath();
  if (holeRadius > 0) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, holeRadius, 0, Math.PI * 2, true);
    s.holes.push(hole);
  }
  return s;
}

function gearGeo(teeth: number, radius: number, mod: number, thickness: number, holeRadius = 0, bevel = 0.025) {
  const geo = new THREE.ExtrudeGeometry(gearShape(teeth, radius, mod, holeRadius), {
    depth: thickness, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel,
    bevelSegments: 2, curveSegments: 6,
  });
  geo.translate(0, 0, -thickness / 2);
  geo.rotateX(-Math.PI / 2); // extrude along +z -> shape in x-y becomes x-z plane, thickness along y
  return geo;
}

// a wheel with spokes: toothed rim + hub + spokes (+ optional decorative inner ring)
function buildWheel(name: string, teeth: number, radius: number, thickness: number,
                    spokeCount: number, mat: THREE.Material, parent: THREE.Object3D,
                    hubR = 0.0, hubH = 0) {
  const g = new THREE.Group();
  const rimHole = radius - MODULE * 1.05 - MODULE * 2.2; // rim width ~2.2 modules
  const rim = mesh(gearGeo(teeth, radius, MODULE, thickness, rimHole), mat, name + '_rim', g);
  const hub = mesh(new THREE.CylinderGeometry(hubR || radius * 0.16, hubR || radius * 0.16,
    hubH || thickness * 1.7, 20), mat, name + '_hub', g);
  hub.position.y = 0;
  const spokeLen = rimHole - (hubR || radius * 0.16) * 0.6;
  for (let i = 0; i < spokeCount; i++) {
    const sp = mesh(new THREE.BoxGeometry(spokeLen, thickness * 0.72, MODULE * 2.6), mat,
      name + '_spoke' + i, g);
    const a = (i / spokeCount) * Math.PI * 2;
    sp.position.set(Math.cos(a) * (spokeLen / 2 + (hubR || radius * 0.16) * 0.5), 0, -Math.sin(a) * (spokeLen / 2 + (hubR || radius * 0.16) * 0.5));
    sp.rotation.y = a;
  }
  parent.add(g);
  return g;
}

// small pinion (separate toothed part on the same axis)
function buildPinion(name: string, leaves: number, radius: number, thickness: number, parent: THREE.Object3D) {
  const g = new THREE.Group();
  mesh(gearGeo(leaves, radius, MODULE, thickness, 0, 0.015), matSteel, name + '_gear', g);
  const hub = mesh(new THREE.CylinderGeometry(radius * 0.45, radius * 0.45, thickness * 1.8, 12),
    matSteel, name + '_hub', g);
  parent.add(g);
  return g;
}

// ---------------------------- pivot data ----------------------------
interface Pivot { x: number; z: number; y: number; name: string; jewelScale?: number }
const pivots: Pivot[] = [
  { x: 0, z: 0, y: 0.62, name: 'center' },
  { x: 0, z: 4.2, y: 2.55, name: 'barrel' },
  { x: 4.5, z: 0, y: 0.95, name: 'third' },
  { x: 4.5, z: -4.25, y: 0.35, name: 'fourth' },
  { x: 0.1, z: -4.25, y: 0.2, name: 'escape' },
  { x: -1.4, z: -4.25, y: 0.3, name: 'pallet' },
  { x: -3.0, z: -4.25, y: 0.3, name: 'balance_roller' },
  { x: -3.0, z: -4.25, y: 1.95, name: 'balance_top' },
  { x: -3.0, z: 0, y: 1.05, name: 'minute' },
];

// ---------------------------- main plate ----------------------------
function buildPlate() {
  const s = new THREE.Shape();
  // rounded-rectangle plate covering the movement
  const w = 16.5, h = 16.0, r = 3.2;
  const x0 = -6.2, z0 = -8.0, x1 = x0 + w, z1 = z0 + h;
  s.moveTo(x0 + r, z0);
  s.lineTo(x1 - r, z0); s.quadraticCurveTo(x1, z0, x1, z0 + r);
  s.lineTo(x1, z1 - r); s.quadraticCurveTo(x1, z1, x1 - r, z1);
  s.lineTo(x0 + r, z1); s.quadraticCurveTo(x0, z1, x0, z1 - r);
  s.lineTo(x0, z0 + r); s.quadraticCurveTo(x0, z0, x0 + r, z0);
  for (const p of pivots) {
    const hole = new THREE.Path();
    hole.absarc(p.x, -p.z, 0.34, 0, Math.PI * 2, true); // note: shape y = -z (extrude mapping)
    s.holes.push(hole);
  }
  // decorative sinkings
  const geo = new THREE.ExtrudeGeometry(s, { depth: 0.85, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 2, curveSegments: 24 });
  geo.rotateX(-Math.PI / 2);
  const plate = mesh(geo, matBrass, 'main_plate', scene);
  plate.position.y = 0;
  return plate;
}
buildPlate();

// ---------------------------- barrel & mainspring ----------------------------
const barrelGroup = addPart(new THREE.Group(), 'mainspring_barrel');
barrelGroup.position.set(B.x, 2.55, B.z);
barrelGroup.userData = { teeth: B.teeth, pinion: 0, radius: B.radius, pinionRadius: 0 };
{
  const drum = mesh(new THREE.CylinderGeometry(B.radius, B.radius, 1.0, 64, 1, true), matBrassPlain, 'barrel_drum', barrelGroup);
  const floor = mesh(new THREE.CylinderGeometry(B.radius - 0.15, B.radius - 0.15, 0.12, 64), matBrassPlain, 'barrel_floor', barrelGroup);
  floor.position.y = -0.44;
  const teethMesh = mesh(gearGeo(B.teeth, B.radius, MODULE, 0.5, B.radius - 0.9), matBrassPlain, 'barrel_teeth', barrelGroup);
  teethMesh.position.y = -0.28;
  const rim = mesh(new THREE.TorusGeometry(B.radius - 0.05, 0.09, 10, 64), matBrassPlain, 'barrel_rim', barrelGroup);
  rim.rotation.x = Math.PI / 2; rim.position.y = 0.48;
  // mainspring: flat spiral inside
  const spring = new THREE.Group();
  const pts: THREE.Vector3[] = [];
  const turns = 5.2, rIn = 0.55, rOut = B.radius - 0.55;
  for (let i = 0; i <= 220; i++) {
    const t = i / 220;
    const a = t * turns * Math.PI * 2;
    const r = rIn + (rOut - rIn) * t;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0.28, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.TubeGeometry(curve, 220, 0.075, 6, false);
  mesh(tube, matSteelDark, 'mainspring', spring);
  barrelGroup.add(spring);
  (barrelGroup.userData as any).spring = spring;
}
// barrel arbor + ratchet + click + crown + stem
const barrelArbor = addPart(new THREE.Group(), 'arbor');
barrelArbor.position.set(B.x, 0, B.z);
{
  const rod = mesh(new THREE.CylinderGeometry(0.22, 0.22, 2.6, 12), matSteel, 'arbor_rod', barrelArbor);
  rod.position.y = 2.3;
  const sq = mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.35, 4), matSteel, 'arbor_square', barrelArbor);
  sq.position.y = 3.75; sq.rotation.y = Math.PI / 4;
}
const ratchet = addPart(new THREE.Group(), 'ratchet_wheel');
ratchet.position.set(B.x, 3.15, B.z);
ratchet.userData = { teeth: 20 };
{
  mesh(gearGeo(20, 2.5, MODULE * 1.6, 0.35, 0.5), matSteel, 'ratchet_gear', ratchet);
  mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.5, 16), matSteel, 'ratchet_hub', ratchet);
}
const click = addPart(new THREE.Group(), 'click');
click.position.set(B.x + 2.2, 3.55, B.z + 1.4);
click.rotation.y = Math.atan2(B.x - click.position.x, B.z - click.position.z);
{
  const arm = mesh(new THREE.BoxGeometry(0.55, 0.18, 2.6), matSteel, 'click_arm', click);
  arm.position.z = -0.9;
  const pivot = mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.5, 12), matSteel, 'click_pivot', click);
  pivot.position.z = 0.35;
  const tip = mesh(new THREE.BoxGeometry(0.5, 0.3, 0.7), matSteel, 'click_tip', click);
  tip.position.set(0, 0.1, -2.0); tip.rotation.x = 0.5;
}
const crown = addPart(new THREE.Group(), 'crown');
crown.position.set(B.x, 4.05, B.z);
{
  const body = mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.55, 24), matSteelDark, 'crown_body', crown);
  for (let i = 0; i < 18; i++) {
    const a = (i / 18) * Math.PI * 2;
    const tooth = mesh(new THREE.BoxGeometry(0.16, 0.5, 0.28), matSteelDark, 'crown_grip' + i, crown);
    tooth.position.set(Math.cos(a) * 1.18, 0, Math.sin(a) * 1.18);
    tooth.rotation.y = -a;
  }
  const cap = mesh(new THREE.CylinderGeometry(0.5, 0.7, 0.2, 20), matSteelDark, 'crown_cap', crown);
  cap.position.y = 0.36;
}
const stem = addPart(new THREE.Group(), 'stem');
stem.position.set(B.x, 0, B.z);
{
  const rod = mesh(new THREE.CylinderGeometry(0.16, 0.16, 1.1, 10), matSteel, 'stem_rod', stem);
  rod.position.y = 3.5;
}
const settingLever = addPart(new THREE.Group(), 'setting_lever');
settingLever.position.set(4.2, 1.9, 2.6);
settingLever.rotation.y = Math.atan2(0 - 4.2, 0 - 2.6);
{
  const arm = mesh(new THREE.BoxGeometry(0.4, 0.16, 3.4), matSteel, 'setting_arm', settingLever);
  arm.position.z = -1.5;
  const tail = mesh(new THREE.BoxGeometry(0.7, 0.16, 1.0), matSteel, 'setting_tail', settingLever);
  tail.position.z = -3.2;
  const boss = mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.4, 16), matSteel, 'setting_boss', settingLever);
}

// ---------------------------- train wheels ----------------------------
function makeTrainWheel(def: any, name: string, y: number, spokes: number, thickness: number) {
  const grp = addPart(new THREE.Group(), name);
  grp.position.set(def.x, y, def.z);
  grp.userData = { teeth: def.teeth, pinion: def.pinion, radius: def.radius, pinionRadius: def.pinionRadius };
  buildWheel(name, def.teeth, def.radius, thickness, spokes, matSteel, grp, def.teeth > 60 ? 0.62 : 0.3, 0);
  return grp;
}

const centerWheel = makeTrainWheel(C, 'center_wheel', 1.5, 5, 0.35);
const thirdWheel = makeTrainWheel(T, 'third_wheel', 0.95, 4, 0.32);
const fourthWheel = makeTrainWheel(F, 'fourth_wheel', 0.35, 5, 0.32);
const escapeWheel = addPart(new THREE.Group(), 'escape_wheel');
escapeWheel.position.set(E.x, 0.2, E.z);
escapeWheel.userData = { teeth: E.teeth, pinion: E.pinion, radius: E.radius, pinionRadius: E.pinionRadius };
{
  // club-toothed escape wheel look: slim rim with 15 teeth
  mesh(gearGeo(E.teeth, E.radius, MODULE, 0.22, E.radius - 0.28), matSteel, 'escape_rim', escapeWheel);
  mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.3, 14), matSteel, 'escape_hub', escapeWheel);
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2;
    const sp = mesh(new THREE.BoxGeometry(E.radius - 0.5, 0.14, 0.22), matSteel, 'escape_spoke' + i, escapeWheel);
    sp.position.set(Math.cos(a) * (E.radius * 0.55), 0, -Math.sin(a) * (E.radius * 0.55));
    sp.rotation.y = a;
  }
}

// pinions
const centerPinion = buildPinion('center_pinion', C.pinion, C.pinionRadius, 0.34, scene);
centerPinion.position.set(C.x, 2.5, C.z);
centerPinion.userData.phaseOwner = 'center_pinion';
const thirdPinion = buildPinion('third_pinion', T.pinion, T.pinionRadius, 0.3, scene);
thirdPinion.position.set(T.x, 1.5, T.z);
const fourthPinion = buildPinion('fourth_pinion', F.pinion, F.pinionRadius, 0.3, scene);
fourthPinion.position.set(F.x, 0.95, F.z);
const escapePinion = buildPinion('escape_pinion', E.pinion, E.pinionRadius, 0.34, scene);
escapePinion.position.set(E.x, 0.55, E.z);
// register pinions as parts (with unique names)
for (const p of [centerPinion, thirdPinion, fourthPinion, escapePinion]) {
  parts.push(p);
  partByName.set(p.name, p);
}

// ---------------------------- motion work ----------------------------
const cannonPinion = buildPinion('cannon_pinion', MOTION.cannon.teeth, R(MOTION.cannon.teeth), 0.3, scene);
cannonPinion.position.set(0, 1.05, 0);
const minuteWheelGrp = addPart(new THREE.Group(), 'minute_wheel');
{
  const mx = Math.cos(MOTION.minuteArborAngle) * MOTION.minuteArborDist;
  const mz = -Math.sin(MOTION.minuteArborAngle) * MOTION.minuteArborDist;
  minuteWheelGrp.position.set(mx, 1.05, mz);
  buildWheel('minute_wheel', MOTION.minute.teeth, R(MOTION.minute.teeth), 0.3, 4, matSteel, minuteWheelGrp, 0.34, 0);
}
const minutePinionGrp = buildPinion('minute_pinion', MOTION.minutePinion.teeth, R(MOTION.minutePinion.teeth), 0.26, scene);
{
  const mx = Math.cos(MOTION.minuteArborAngle) * MOTION.minuteArborDist;
  const mz = -Math.sin(MOTION.minuteArborAngle) * MOTION.minuteArborDist;
  minutePinionGrp.position.set(mx, 0.55, mz);
  const arbor = mesh(new THREE.CylinderGeometry(0.14, 0.14, 1.0, 10), matSteel, 'minute_arbor', minutePinionGrp);
  arbor.position.y = 0.2;
}
const hourWheelGrp = addPart(new THREE.Group(), 'hour_wheel');
{
  hourWheelGrp.position.set(0, 0.55, 0);
  buildWheel('hour_wheel', MOTION.hour.teeth, R(MOTION.hour.teeth), 0.26, 4, matSteel, hourWheelGrp, 0.3, 0);
}

// ---------------------------- hands ----------------------------
function buildHand(name: string, len: number, width: number, tail: number, mat: THREE.Material) {
  const g = new THREE.Group();
  const body = mesh(new THREE.BoxGeometry(width, 0.05, len), mat, name + '_body', g);
  body.position.z = -len / 2 + tail * 0.2;
  const tailG = mesh(new THREE.BoxGeometry(width * 0.9, 0.05, tail), mat, name + '_tail', g);
  tailG.position.z = tail / 2;
  const boss = mesh(new THREE.CylinderGeometry(width * 1.4, width * 1.4, 0.12, 12), mat, name + '_boss', g);
  const tip = mesh(new THREE.ConeGeometry(width * 0.9, 0.5, 4), mat, name + '_tip', g);
  tip.rotation.x = -Math.PI / 2; tip.position.z = -len - 0.2;
  return g;
}
const minuteHand = addPart(buildHand('minute_hand', 5.6, 0.34, 1.0, matHand), 'minute_hand');
minuteHand.position.set(0, 1.22, 0);
const hourHand = addPart(buildHand('hour_hand', 3.4, 0.4, 0.9, matHand), 'hour_hand');
hourHand.position.set(0, 0.78, 0);
const secondHand = addPart(buildHand('second_hand', 4.6, 0.12, 0.8, matHand), 'second_hand');
secondHand.position.set(F.x, 0.68, F.z);
// counterweight for seconds
{
  const cw = mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.06, 16), matHand, 'second_counterweight', secondHand);
  cw.position.set(0, 0, 1.0);
}

// ---------------------------- pallet fork ----------------------------
const palletFork = addPart(new THREE.Group(), 'pallet_fork');
palletFork.position.set(-1.4, 0.3, -4.25);
{
  const body = mesh(new THREE.BoxGeometry(0.34, 0.16, 1.9), matSteel, 'pallet_body', palletFork);
  body.position.z = 0.1;
  // counterweight tail
  const tail = mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.14, 14), matSteel, 'pallet_tail', palletFork);
  tail.position.set(0, 0, 1.15);
  // pallet arms + ruby stones
  for (const side of [-1, 1]) {
    const arm = mesh(new THREE.BoxGeometry(0.16, 0.14, 0.75), matSteel, 'pallet_arm' + side, palletFork);
    const a = side * 0.42;
    arm.position.set(Math.sin(a) * 0.55, 0, Math.cos(a) * 0.55);
    arm.rotation.y = -a * side * 1.6;
    const stone = mesh(new THREE.BoxGeometry(0.22, 0.22, 0.3), matRuby, 'pallet_stone' + side, palletFork);
    stone.position.set(Math.sin(a) * 1.05, 0, Math.cos(a) * 1.05);
    stone.rotation.y = -a;
  }
  const boss = mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.4, 12), matSteel, 'pallet_boss', palletFork);
}

// ---------------------------- balance ----------------------------
const balanceWheel = addPart(new THREE.Group(), 'balance_wheel');
balanceWheel.position.set(-3.0, 1.55, -4.25);
{
  const rim = mesh(new THREE.TorusGeometry(1.55, 0.16, 12, 48), matSteel, 'balance_rim', balanceWheel);
  rim.rotation.x = Math.PI / 2;
  // timing screws around the rim
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const sc = mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.22, 8), matSteel, 'balance_screw' + i, balanceWheel);
    sc.position.set(Math.cos(a) * 1.72, 0, Math.sin(a) * 1.72);
  }
  const arm1 = mesh(new THREE.BoxGeometry(2.9, 0.1, 0.3), matSteel, 'balance_arm1', balanceWheel);
  const arm2 = mesh(new THREE.BoxGeometry(0.3, 0.1, 2.9), matSteel, 'balance_arm2', balanceWheel);
  const hub = mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.3, 14), matSteel, 'balance_hub', balanceWheel);
}
// roller with fork slot
const roller = addPart(new THREE.Group(), 'balance_roller');
roller.position.set(-3.0, 0.3, -4.25);
{
  const disc = mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.14, 24), matSteelDark, 'roller_disc', roller);
  const slot = mesh(new THREE.BoxGeometry(0.16, 0.2, 0.5), matDark, 'roller_slot', roller);
  slot.position.set(0.42, 0, 0);
}
// hairspring: flat blued spiral
const hairspring = addPart(new THREE.Group(), 'hairspring');
hairspring.position.set(-3.0, 1.05, -4.25);
{
  const pts: THREE.Vector3[] = [];
  const turns = 5.5, rIn = 0.28, rOut = 1.35;
  for (let i = 0; i <= 260; i++) {
    const t = i / 260;
    const a = t * turns * Math.PI * 2;
    const r = rIn + (rOut - rIn) * t;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  mesh(new THREE.TubeGeometry(curve, 260, 0.045, 5, false), matHairspring, 'hairspring_coil', hairspring);
  // stud block at outer end
  const studG = new THREE.Group();
  studG.name = 'stud';
  const studBody = mesh(new THREE.BoxGeometry(0.3, 0.5, 0.3), matSteelDark, 'stud_body', studG);
  studBody.position.y = -0.1;
  const studSlot = mesh(new THREE.BoxGeometry(0.1, 0.2, 0.34), matDark, 'stud_slot', studG);
  studG.position.set(rOut * Math.cos(turns * Math.PI * 2), 0.1, rOut * Math.sin(turns * Math.PI * 2));
  hairspring.add(studG);
  partByName.set('stud', studG);
  parts.push(studG);
}
// balance staff + cock
const balanceStaff = addPart(new THREE.Group(), 'balance_staff');
balanceStaff.position.set(-3.0, 0, -4.25);
{
  const rod = mesh(new THREE.CylinderGeometry(0.12, 0.12, 2.0, 10), matSteel, 'balance_staff_rod', balanceStaff);
  rod.position.y = 1.0;
}
const balanceCock = addPart(new THREE.Group(), 'balance_cock');
{
  // shaped plate over the balance
  const s = new THREE.Shape();
  s.moveTo(-2.6, -1.6); s.lineTo(2.6, -1.6); s.quadraticCurveTo(3.4, 0, 2.6, 1.6);
  s.lineTo(-2.6, 1.6); s.quadraticCurveTo(-3.4, 0, -2.6, -1.6);
  const hole = new THREE.Path(); hole.absarc(0, 0, 0.3, 0, Math.PI * 2, true); s.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(s, { depth: 0.4, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.12, bevelSegments: 3, curveSegments: 24 });
  geo.rotateX(-Math.PI / 2);
  const cock = mesh(geo, matRhodium, 'balance_cock_body', balanceCock);
  cock.position.set(-3.0, 1.95, -4.25);
  // engraving plate
  const eng = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 1.7),
    new THREE.MeshBasicMaterial({ map: engravingTex, transparent: true, depthWrite: false }));
  eng.name = 'bridge_engraving';
  eng.rotation.x = -Math.PI / 2;
  eng.position.set(-3.0, 2.38, -4.25);
  balanceCock.add(eng);
  // jewel + stud carrier arm
  const arm = mesh(new THREE.BoxGeometry(0.5, 0.16, 2.6), matRhodium, 'cock_arm', balanceCock);
  arm.position.set(0, -0.1, 1.6);
}

// ---------------------------- bridges ----------------------------
function bridgeShape(pts: [number, number][], holeList: [number, number][]) {
  const s = new THREE.Shape();
  s.moveTo(pts[0][0], -pts[0][1]);
  for (let i = 1; i < pts.length; i++) s.lineTo(pts[i][0], -pts[i][1]);
  s.closePath();
  for (const h of holeList) {
    const hole = new THREE.Path();
    hole.absarc(h[0], -h[1], 0.34, 0, Math.PI * 2, true);
    s.holes.push(hole);
  }
  return s;
}
function extrudeBridge(name: string, shape: THREE.Shape, thickness: number, y: number, parent: THREE.Object3D) {
  const geo = new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled: true, bevelThickness: 0.14, bevelSize: 0.14, bevelSegments: 4, curveSegments: 24 });
  geo.rotateX(-Math.PI / 2);
  const m = mesh(geo, matRhodium, name, parent);
  m.position.y = y;
  return m;
}
// barrel bridge
const barrelBridge = addPart(new THREE.Group(), 'barrel_bridge');
{
  const sh = bridgeShape([[-3.4, 1.2], [3.4, 1.2], [4.6, 4.6], [1.2, 7.6], [-2.4, 7.4], [-4.4, 4.2]], [[0, 4.2]]);
  extrudeBridge('barrel_bridge_body', sh, 0.42, 3.1, barrelBridge);
}
// train bridge (third + fourth)
const trainBridge = addPart(new THREE.Group(), 'train_bridge');
{
  const sh = bridgeShape([[2.2, 1.6], [7.0, 0.6], [7.4, -3.0], [4.6, -6.6], [1.6, -5.6], [2.6, -1.6]], [[4.5, 0], [4.5, -4.25]]);
  extrudeBridge('train_bridge_body', sh, 0.4, 1.35, trainBridge);
}
// center bridge (small, over center pinion area)
const centerBridge = addPart(new THREE.Group(), 'center_bridge');
{
  const sh = bridgeShape([[-2.2, -2.2], [2.2, -2.2], [2.6, 0.6], [0.6, 2.6], [-2.4, 2.2], [-2.6, -0.6]], [[0, 0]]);
  extrudeBridge('center_bridge_body', sh, 0.36, 2.72, centerBridge);
}
// pallet bridge
const palletBridge = addPart(new THREE.Group(), 'pallet_bridge');
{
  const sh = bridgeShape([[-3.6, -3.2], [-0.6, -3.0], [-0.2, -5.2], [-2.2, -6.0], [-3.8, -5.2]], [[-1.4, -4.25]]);
  extrudeBridge('pallet_bridge_body', sh, 0.3, 0.75, palletBridge);
}

// ---------------------------- jewels (17) ----------------------------
const jewelSpecs: { x: number; z: number; y: number; name: string }[] = [
  { x: 0, z: 0, y: 0.62, name: 'jewel_1' },          // center lower
  { x: 0, z: 0, y: 2.42, name: 'jewel_2' },          // center upper (in center bridge)
  { x: 0, z: 4.2, y: 1.98, name: 'jewel_3' },        // barrel lower
  { x: 0, z: 4.2, y: 3.32, name: 'jewel_4' },        // barrel upper (in barrel bridge)
  { x: 4.5, z: 0, y: 0.68, name: 'jewel_5' },        // third lower
  { x: 4.5, z: 0, y: 1.28, name: 'jewel_6' },        // third upper
  { x: 4.5, z: -4.25, y: 0.08, name: 'jewel_7' },    // fourth lower
  { x: 4.5, z: -4.25, y: 1.08, name: 'jewel_8' },    // fourth upper
  { x: 0.1, z: -4.25, y: 0.02, name: 'jewel_9' },    // escape lower
  { x: 0.1, z: -4.25, y: 0.72, name: 'jewel_10' },   // escape upper
  { x: -1.4, z: -4.25, y: 0.02, name: 'jewel_11' },  // pallet lower
  { x: -1.4, z: -4.25, y: 0.6, name: 'jewel_12' },   // pallet upper
  { x: -3.0, z: -4.25, y: 0.02, name: 'jewel_13' },  // balance roller lower
  { x: -3.0, z: -4.25, y: 1.86, name: 'jewel_14' },  // balance top
  { x: -3.0, z: 0, y: 0.72, name: 'jewel_15' },      // cannon pinion
  { x: -3.0, z: 0, y: 1.32, name: 'jewel_16' },      // minute upper
  { x: 0, z: 0, y: 0.28, name: 'jewel_17' },         // hour wheel
];
jewelSpecs.forEach((j, i) => {
  const g = new THREE.Group();
  g.name = j.name;
  const chaton = mesh(new THREE.CylinderGeometry(0.34, 0.38, 0.16, 20), matGold, j.name + '_chaton', g);
  chaton.position.set(j.x, j.y, j.z);
  const ruby = mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.2, 14), matRuby, j.name + '_ruby', g);
  ruby.position.set(j.x, j.y, j.z);
  parts.push(g);
  partByName.set(j.name, g);
  scene.add(g);
});

// ---------------------------- screws (heat-blued, slotted) ----------------------------
const screwPositions: [number, number, number][] = [
  [5.6, 1.55, 5.4], [6.4, 1.55, -4.6], [3.2, 1.55, -6.6],   // train bridge
  [-2.2, 3.3, 5.6], [2.6, 3.3, 6.4],                        // barrel bridge
  [-5.4, 2.1, -4.6], [-0.6, 2.1, -4.9],                     // balance cock
  [-5.2, -0.35, 2.2], [6.2, -0.35, 1.4],                    // plate edges
];
screwPositions.forEach((p, i) => {
  const g = new THREE.Group();
  g.name = 'screw_' + (i + 1);
  const head = mesh(new THREE.CylinderGeometry(0.34, 0.36, 0.2, 20), matBlued, 'screw_head', g);
  head.position.set(p[0], p[1], p[2]);
  const slot = mesh(new THREE.BoxGeometry(0.56, 0.06, 0.12), matDark, 'screw_slot', g);
  slot.position.set(p[0], p[1] + 0.1, p[2]);
  slot.rotation.y = i * 0.7;
  const stem = mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.5, 8), matBlued, 'screw_stem', g);
  stem.position.set(p[0], p[1] - 0.3, p[2]);
  parts.push(g);
  partByName.set(g.name, g);
  scene.add(g);
});

// ---------------------------- phase alignment (teeth really mesh) ----------------------------
// Each wheel group rotates by rotation.y = angle + phase.
const phase: Record<string, number> = {};
function meshPhase(driver: THREE.Object3D, driven: THREE.Object3D) {
  const a = new THREE.Vector3(driver.position.x, 0, driver.position.z);
  const b = new THREE.Vector3(driven.position.x, 0, driven.position.z);
  const d = b.clone().sub(a);
  const phi = Math.atan2(-d.z, d.x);            // world angle of mesh direction (driver -> driven)
  const N = (driven.userData as any).teeth || driven.name.includes('pinion') ? 0 : 0;
  return phi;
}
// compute phases: driver tooth points at partner; driven presents a gap
function setMeshPhases(driver: THREE.Object3D, driven: THREE.Object3D, driverTeeth: number, drivenTeeth: number) {
  const a = new THREE.Vector3(driver.position.x, 0, driver.position.z);
  const b = new THREE.Vector3(driven.position.x, 0, driven.position.z);
  const d = b.clone().sub(a);
  const phi = Math.atan2(-d.z, d.x);
  const pDriven = (Math.PI * 2) / drivenTeeth;
  phase[driven.name] = (phi + Math.PI - pDriven / 2 - phase[driver.name]) * 0 + (phi + Math.PI - pDriven / 2);
  // driver phase: tooth 0 toward partner
  if (phase[driver.name] === undefined) phase[driver.name] = phi;
}
// barrel drives center pinion (use center wheel as the visual driver of the pair)
// We treat each PAIR by the wheel that is visually big:
// pair1: barrel teeth <-> center pinion leaves
// pair2: center wheel <-> third pinion
// pair3: third wheel <-> fourth pinion
// pair4: fourth wheel <-> escape pinion
// pair5: cannon pinion <-> minute wheel
// pair6: minute pinion <-> hour wheel
function pairPhase(drv: THREE.Object3D, drvTeeth: number, drvName: string,
                   drn: THREE.Object3D, drnTeeth: number, drnName: string) {
  const a = new THREE.Vector3(drv.position.x, 0, drv.position.z);
  const b = new THREE.Vector3(drn.position.x, 0, drn.position.z);
  const d = b.clone().sub(a);
  const phi = Math.atan2(-d.z, d.x);
  const pD = (Math.PI * 2) / drvTeeth;
  const pN = (Math.PI * 2) / drnTeeth;
  // driver: tooth pointing at partner (choose nearest tooth to phi)
  phase[drvName] = phi;
  // driven: gap pointing back at driver: angle = phi + PI ; driven tooth j at phase + j*pN
  phase[drnName] = phi + Math.PI - pN / 2;
}
pairPhase(barrelGroup, B.teeth, 'mainspring_barrel', centerPinion, C.pinion, 'center_pinion');
pairPhase(centerWheel, C.teeth, 'center_wheel', thirdPinion, T.pinion, 'third_pinion');
pairPhase(thirdWheel, T.teeth, 'third_wheel', fourthPinion, F.pinion, 'fourth_pinion');
pairPhase(fourthWheel, F.teeth, 'fourth_wheel', escapePinion, E.pinion, 'escape_pinion');
pairPhase(cannonPinion, MOTION.cannon.teeth, 'cannon_pinion', minuteWheelGrp, MOTION.minute.teeth, 'minute_wheel');
pairPhase(minutePinionGrp, MOTION.minutePinion.teeth, 'minute_pinion', hourWheelGrp, MOTION.hour.teeth, 'hour_wheel');
// pinions share the angle of their wheel: give pinions the phase of their shaft wheel
phase['center_pinion'] = phase['center_wheel'] !== undefined ? phase['center_wheel'] : phase['center_pinion'];
// pinion of center shaft meshes barrel: center_pinion phase already set from pair1; but center_wheel pair2 overrode? keep pair1 value:
phase['center_pinion'] = (Math.atan2(-(0 - 0), 4.2 - 0) + Math.PI - (Math.PI * 2) / C.pinion / 2);
phase['third_pinion'] = phase['third_wheel'] = (() => {
  const phi = Math.atan2(-(0 - 0), 4.5 - 0); // center -> third
  return phi + Math.PI - (Math.PI * 2) / T.pinion / 2;
})();
phase['fourth_pinion'] = phase['fourth_wheel'] = (() => {
  const phi = Math.atan2(-(-4.25 - 0), 4.5 - 4.5); // third -> fourth (straight -z)
  return phi + Math.PI - (Math.PI * 2) / F.pinion / 2;
})();
phase['escape_pinion'] = (() => {
  const phi = Math.atan2(-(-4.25 - -4.25), 0.1 - 4.5); // fourth -> escape (-x)
  return phi + Math.PI - (Math.PI * 2) / E.pinion / 2;
})();
phase['minute_wheel'] = (() => {
  const mx = Math.cos(MOTION.minuteArborAngle) * MOTION.minuteArborDist;
  const mz = -Math.sin(MOTION.minuteArborAngle) * MOTION.minuteArborDist;
  const phi = Math.atan2(-(mz - 0), mx - 0);
  return phi + Math.PI - (Math.PI * 2) / MOTION.minute.teeth / 2;
})();
phase['hour_wheel'] = (() => {
  const mx = Math.cos(MOTION.minuteArborAngle) * MOTION.minuteArborDist;
  const mz = -Math.sin(MOTION.minuteArborAngle) * MOTION.minuteArborDist;
  const phi = Math.atan2(-(0 - mz), 0 - mx);
  return phi + Math.PI - (Math.PI * 2) / MOTION.hour.teeth / 2;
})();
// driven wheels' phases (third, fourth, escape wheels are drivers of next pair, keep their pair phase)
phase['third_wheel'] = (() => { const phi = Math.atan2(-(0 - 0), 4.5 - 0); return phi; })();
phase['fourth_wheel'] = (() => { const phi = Math.atan2(-(-4.25 - 0), 4.5 - 4.5); return phi; })();
phase['escape_wheel'] = 0;
phase['mainspring_barrel'] = 0;
phase['center_wheel'] = (() => { const phi = Math.atan2(-(0 - 0), 4.5 - 0); return phi; })();

// ---------------------------- labels ----------------------------
function makeLabel(text: string, parent: THREE.Object3D, x: number, y: number, z: number, size = 34) {
  const div = document.createElement('div');
  div.className = 'part-label';
  div.textContent = text;
  div.style.fontSize = size + 'px';
  const obj = new CSS2DObject(div);
  obj.position.set(x, y, z);
  parent.add(obj);
  return obj;
}
const labelTargets: [string, string, number, number, number][] = [
  ['mainspring_barrel', 'Barrel', 0, 1.6, 0],
  ['center_wheel', 'Center wheel', 0, 1.2, 0],
  ['third_wheel', 'Third wheel', 0, 1.2, 0],
  ['fourth_wheel', 'Fourth wheel', 0, 1.2, 0],
  ['escape_wheel', 'Escape wheel', 0, 1.0, 0],
  ['pallet_fork', 'Pallet fork', 0, 0.9, 0],
  ['balance_wheel', 'Balance', 0, 1.4, 0],
  ['hairspring', 'Hairspring', 0, 0.7, 0],
  ['balance_cock', 'Balance cock', 0, 1.2, 0],
  ['ratchet_wheel', 'Ratchet', 0, 0.8, 0],
  ['crown', 'Crown', 0, 0.9, 0],
  ['minute_wheel', 'Motion work', 0, 1.0, 0],
];
for (const [part, text, x, y, z] of labelTargets) {
  const p = partByName.get(part);
  if (p) makeLabel(text, p, x, y, z);
}
// style for labels
const style = document.createElement('style');
style.textContent = `.part-label{color:#e8e2d4;font-family:Georgia,serif;font-size:13px;letter-spacing:.12em;text-transform:uppercase;opacity:.75;text-shadow:0 1px 3px #000,0 0 8px #000;white-space:nowrap;transform:translateY(-8px);}`;
document.head.appendChild(style);

// ---------------------------- lighting ----------------------------
scene.add(new THREE.AmbientLight(0x303038, 0.6));
const key = new THREE.DirectionalLight(0xfff2e0, 3.2);
key.position.set(14, 26, 10);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -16; key.shadow.camera.right = 16;
key.shadow.camera.top = 16; key.shadow.camera.bottom = -16;
key.shadow.camera.far = 80;
key.shadow.bias = -0.0004;
key.shadow.radius = 4;
scene.add(key);
const fill = new THREE.DirectionalLight(0xbfd0ff, 0.7);
fill.position.set(-18, 12, -6);
scene.add(fill);
const rim = new THREE.DirectionalLight(0xffffff, 1.4);
rim.position.set(-8, 10, -22);
scene.add(rim);
const sparkle = new THREE.PointLight(0xffe6b0, 12, 40, 2);
sparkle.position.set(4, 8, 4);
scene.add(sparkle);

// dark reflective floor (subtle)
{
  const floor = new THREE.Mesh(new THREE.CircleGeometry(60, 48),
    new THREE.MeshPhysicalMaterial({ color: 0x111114, metalness: 0.4, roughness: 0.55 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -1.2;
  floor.receiveShadow = true;
  scene.add(floor);
}

// ---------------------------- post-processing (DOF) ----------------------------
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bokeh = new BokehPass(scene, camera, { focus: 34.0, aperture: 0.00035, maxblur: 0.008 });
composer.addPass(bokeh);

// ---------------------------- the watch API ----------------------------
const watch = {
  parts,
  paused: false,
  t: 0,
  _explodeF: 0,
  _explodeTarget: 0,
  _home: new Map<string, { p: THREE.Vector3; d: THREE.Vector3 }>(),
  _labelBase: new Map<string, number>(),

  reset() {
    this.t = 0;
  },
  step(dt: number) {
    this.t += dt;
  },
  state() {
    const t = this.t;
    const k = Math.floor(BEATS_PER_SEC * t);
    const tau = k / BEATS_PER_SEC;
    const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
    const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
    const escape = -k * (2 * Math.PI / 30);
    const fourth = 2 * Math.PI * tau / 60;
    const third = -fourth * F.pinion / T.teeth;
    const center = 2 * Math.PI * tau / 3600;
    const barrel = -center * C.pinion / B.teeth;
    const second = fourth;
    const minute = center;
    const hour = minute / 12;
    // motion work
    const minuteWheel = minute * MOTION.cannon.teeth / MOTION.minute.teeth;
    const hourWheel = minuteWheel * MOTION.minutePinion.teeth / MOTION.hour.teeth;
    return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour, minuteWheel, hourWheel };
  },
  explode(f: number) {
    this._explodeTarget = f;
    this._explodeF = f;
    this._applyExplode();
  },
  _applyExplode() {
    const f = this._explodeF;
    for (const p of parts) {
      const h = this._home.get(p.name);
      if (!h) continue;
      p.position.copy(h.p).addScaledVector(h.d, f);
    }
  },
  _initHome() {
    const center = new THREE.Vector3(0.6, 1.2, -0.6);
    for (const p of parts) {
      const pos = p.position.clone();
      let dir = pos.clone().sub(center);
      if (dir.lengthSq() < 0.01) dir.set(0, 1, 0);
      dir.normalize();
      // deterministic per-part extra spread so nothing overlaps
      const seed = (p.name.length * 37 + p.name.charCodeAt(0) * 13) % 100 / 100;
      const extra = 6 + seed * 10;
      const dist = pos.distanceTo(center);
      const mag = 14 + dist * 1.6 + extra * 0.4;
      this._home.set(p.name, { p: pos, d: dir.multiplyScalar(mag) });
    }
  },
};
(watch as any).__watch = watch;
(window as any).__watch = watch;

// ---------------------------- animation of the mechanism ----------------------------
const wheelMap: { obj: THREE.Object3D; kind: string }[] = [
  { obj: barrelGroup, kind: 'barrel' },
  { obj: centerWheel, kind: 'center' },
  { obj: centerPinion, kind: 'center' },
  { obj: thirdWheel, kind: 'third' },
  { obj: thirdPinion, kind: 'third' },
  { obj: fourthWheel, kind: 'fourth' },
  { obj: fourthPinion, kind: 'fourth' },
  { obj: escapeWheel, kind: 'escape' },
  { obj: escapePinion, kind: 'escape' },
  { obj: palletFork, kind: 'pallet' },
  { obj: balanceWheel, kind: 'balance' },
  { obj: roller, kind: 'balance' },
  { obj: hairspring, kind: 'hairspring' },
  { obj: secondHand, kind: 'second' },
  { obj: minuteHand, kind: 'minute' },
  { obj: hourHand, kind: 'hour' },
  { obj: minuteWheelGrp, kind: 'minuteWheel' },
  { obj: minutePinionGrp, kind: 'minuteWheel' },
  { obj: hourWheelGrp, kind: 'hourWheel' },
  { obj: cannonPinion, kind: 'center' },
];
// balance staff & cock follow the balance top pivot (they are static in y but rotate with balance)
const rotatingMap: Record<string, THREE.Object3D> = {};
for (const w of wheelMap) rotatingMap[w.obj.name] = w.obj;

const clock = new THREE.Clock();
let explodeAnimating = false;

function animate() {
  const dt = Math.min(clock.getDelta(), 1 / 30);
  if (!watch.paused) watch.step(dt);

  const s = watch.state();
  // rotate every element from exact formulas
  for (const [name, obj] of partByName) {
    const kind = rotatingMap[name] ? rotatingMap[name] : null;
    if (!kind) continue;
    let ang = 0;
    switch (rotatingMap[name]?.userData.angleKind ?? name) {
      default: break;
    }
  }
  // simpler: explicit assignment
  barrelGroup.rotation.y = s.barrel + (phase['mainspring_barrel'] || 0);
  centerWheel.rotation.y = s.center + (phase['center_wheel'] || 0);
  centerPinion.rotation.y = s.center + (phase['center_pinion'] || 0);
  thirdWheel.rotation.y = s.third + (phase['third_wheel'] || 0);
  thirdPinion.rotation.y = s.third + (phase['third_pinion'] || 0);
  fourthWheel.rotation.y = s.fourth + (phase['fourth_wheel'] || 0);
  fourthPinion.rotation.y = s.fourth + (phase['fourth_pinion'] || 0);
  escapeWheel.rotation.y = s.escape + (phase['escape_wheel'] || 0);
  escapePinion.rotation.y = s.escape + (phase['escape_pinion'] || 0);
  palletFork.rotation.y = s.pallet;
  balanceWheel.rotation.y = s.balance;
  roller.rotation.y = s.balance;
  // hairspring breathes: scale coils in/out with balance
  const breathe = 1 + 0.06 * Math.sin(2 * Math.PI * 2.5 * watch.t);
  hairspring.scale.set(breathe, 1, breathe);
  secondHand.rotation.y = s.second;
  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  minuteWheelGrp.rotation.y = s.minuteWheel + (phase['minute_wheel'] || 0);
  minutePinionGrp.rotation.y = s.minuteWheel + (phase['minute_wheel'] || 0);
  hourWheelGrp.rotation.y = s.hourWheel + (phase['hour_wheel'] || 0);
  cannonPinion.rotation.y = s.minute + (phase['cannon_pinion'] || 0);

  // explode animation (E key / button animate; explode() applies instantly)
  if (explodeAnimating) {
    const diff = watch._explodeTarget - watch._explodeF;
    if (Math.abs(diff) < 0.002) { watch._explodeF = watch._explodeTarget; explodeAnimating = false; }
    else { watch._explodeF += diff * Math.min(1, dt * 3.2); watch._applyExplode(); }
  }

  // keep DOF focused on the movement
  bokeh.uniforms['focus'].value = camera.position.distanceTo(controls.target);

  controls.update();
  composer.render();
  labelRenderer.render(scene, camera);
}
renderer.setAnimationLoop(animate);

// ---------------------------- home positions & explode init ----------------------------
watch._initHome();
// note: parts were added at their assembled positions; home = current position
// (positions were set before _initHome; ensure parts added to scene already at final spots)

// ---------------------------- interaction ----------------------------
function toggleExplode() {
  explodeAnimating = true;
  watch._explodeTarget = watch._explodeTarget > 0.5 ? 0 : 1;
}
window.addEventListener('keydown', (e) => {
  if (e.key === 'e' || e.key === 'E') toggleExplode();
  if (e.key === 'r' || e.key === 'R') watch.reset();
  if (e.key === ' ') { watch.paused = !watch.paused; e.preventDefault(); }
});

// minimal UI: explode / pause / reset buttons
const ui = document.createElement('div');
ui.style.cssText = 'position:fixed;left:12px;bottom:12px;display:flex;gap:8px;z-index:10;font-family:Georgia,serif;';
const mkBtn = (txt: string, fn: () => void) => {
  const b = document.createElement('button');
  b.textContent = txt;
  b.style.cssText = 'background:rgba(20,20,24,.75);color:#e8dfc8;border:1px solid #6b5a2e;padding:6px 14px;font-size:12px;letter-spacing:.15em;cursor:pointer;border-radius:2px;';
  b.addEventListener('click', fn);
  ui.appendChild(b);
};
mkBtn('EXPLODE (E)', toggleExplode);
mkBtn('PAUSE (SPACE)', () => { watch.paused = !watch.paused; });
mkBtn('RESET (R)', () => watch.reset());
document.body.appendChild(ui);

// ---------------------------- resize ----------------------------
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
  labelRenderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------------------------- expose & ready ----------------------------
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

// first frame
composer.render();
labelRenderer.render(scene, camera);
(window as any).__ready = true;
```

**Issues to double-check before finalizing:** I wrote the file quickly; there are a few rough spots (unused variables, the `meshPhase`/`setMeshPhases` dead functions, `userData.angleKind` dead code, possible strict-mode unused warnings). Let me clean those up and verify compile-correctness mentally, then produce the final polished version. Key fixes: remove dead functions, ensure all names unique, ensure `watch.parts` is the array, ensure jewels are added to `parts`, and make sure `explode()` before `_initHome` is safe. Also the `pairPhase` function has unused variables under strict mode — must remove. I'll rewrite the final file cleanly now.