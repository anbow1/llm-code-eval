```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* ------------------------------------------------------------------ */
/*  Renderer / scene / camera                                          */
/* ------------------------------------------------------------------ */

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080b);
scene.fog = new THREE.Fog(0x07080b, 70, 160);

const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.4, 600);
camera.position.set(2.5, 25.5, 15.0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#07080b';
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.target.set(4.5, 0.7, -1.6);
controls.minDistance = 8;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

/* ------------------------------------------------------------------ */
/*  Environment + lights (studio macro look)                           */
/* ------------------------------------------------------------------ */

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.045);
scene.environment = envRT.texture;
pmrem.dispose();

const keyLight = new THREE.DirectionalLight(0xfff1dc, 3.4);
keyLight.position.set(14, 26, 12);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -22;
keyLight.shadow.camera.right = 22;
keyLight.shadow.camera.top = 22;
keyLight.shadow.camera.bottom = -22;
keyLight.shadow.camera.near = 2;
keyLight.shadow.camera.far = 70;
keyLight.shadow.bias = -0.0008;
keyLight.shadow.normalBias = 0.02;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xa8c6ff, 1.3);
fillLight.position.set(-18, 12, -14);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffffff, 2.2);
rimLight.position.set(-8, 10, -26);
scene.add(rimLight);

const hemi = new THREE.HemisphereLight(0xbfd4ff, 0x1a1410, 0.35);
scene.add(hemi);

/* ------------------------------------------------------------------ */
/*  Procedural textures (canvas, no external assets)                   */
/* ------------------------------------------------------------------ */

function makeCanvas(w: number, h: number): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const ctx = c.getContext('2d');
  if (!ctx) throw new Error('no 2d context');
  return [c, ctx];
}

/** Côtes de Genève – parallel wavy stripes */
function genevaStripesTexture(): THREE.Texture {
  const [c, g] = makeCanvas(1024, 1024);
  g.fillStyle = '#8c8c8c';
  g.fillRect(0, 0, 1024, 1024);

  const stripes = 22;
  const sw = 1024 / stripes;
  for (let i = 0; i < stripes; i++) {
    const cx = sw * (i + 0.5);
    const half = sw * 0.42;
    const grad = g.createLinearGradient(cx - half, 0, cx + half, 0);
    grad.addColorStop(0.0, '#3a3a3a');
    grad.addColorStop(0.35, '#c9c9c9');
    grad.addColorStop(0.55, '#f0f0f0');
    grad.addColorStop(1.0, '#3a3a3a');

    g.beginPath();
    const N = 64;
    for (let j = 0; j <= N; j++) {
      const y = (1024 * j) / N;
      const wave = Math.sin(y * 0.0102 + i * 1.7) * 7.0;
      g.lineTo(cx - half + wave, y);
    }
    for (let j = N; j >= 0; j--) {
      const y = (1024 * j) / N;
      const wave = Math.sin(y * 0.0102 + i * 1.7) * 7.0;
      g.lineTo(cx + half + wave, y);
    }
    g.closePath();
    g.fillStyle = grad;
    g.fill();
  }

  // subtle scratches
  for (let i = 0; i < 900; i++) {
    const x = Math.random() * 1024;
    const y = Math.random() * 1024;
    g.strokeStyle = Math.random() > 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.06)';
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + (Math.random() - 0.5) * 40, y + (Math.random() - 0.5) * 4);
    g.stroke();
  }

  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(1, 1);
  return tex;
}

/** Perlage – overlapping circular grain */
function perlageTexture(): THREE.Texture {
  const [c, g] = makeCanvas(1024, 1024);
  g.fillStyle = '#9a9a9a';
  g.fillRect(0, 0, 1024, 1024);

  const r = 17;
  for (let i = 0; i < 2600; i++) {
    const x = Math.random() * 1024;
    const y = Math.random() * 1024;
    const grad = g.createRadialGradient(x, y, 0, x, y, r);
    grad.addColorStop(0.0, 'rgba(235,235,235,0.55)');
    grad.addColorStop(0.55, 'rgba(150,150,150,0.20)');
    grad.addColorStop(0.90, 'rgba(40,40,40,0.45)');
    grad.addColorStop(1.0, 'rgba(40,40,40,0.0)');
    g.fillStyle = grad;
    g.beginPath();
    g.arc(x, y, r, 0, Math.PI * 2);
    g.fill();
  }

  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  return tex;
}

/** Engraved text on the bridge */
function engravingTexture(text: string): THREE.Texture {
  const [c, g] = makeCanvas(1024, 160);
  g.clearRect(0, 0, 1024, 160);
  g.font = 'bold 62px "Times New Roman", serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillStyle = 'rgba(0,0,0,0.0)';
  g.fillRect(0, 0, 1024, 160);

  // engraved (dark) lettering with a tiny highlight offset
  g.fillStyle = 'rgba(255,250,225,0.35)';
  g.fillText(text, 513, 82);
  g.fillStyle = 'rgba(20,14,6,0.95)';
  g.fillText(text, 512, 80);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

const stripeTex = genevaStripesTexture();
const perlageTex = perlageTexture();

/* ------------------------------------------------------------------ */
/*  Materials                                                          */
/* ------------------------------------------------------------------ */

const matBrassStriped = new THREE.MeshPhysicalMaterial({
  color: 0xd9b25c,
  metalness: 1.0,
  roughness: 0.9,
  roughnessMap: stripeTex,
  bumpMap: stripeTex,
  bumpScale: 0.0035,
  envMapIntensity: 1.45,
  clearcoat: 0.3,
  clearcoatRoughness: 0.25,
});

const matPlate = new THREE.MeshPhysicalMaterial({
  color: 0xcf9f45,
  metalness: 1.0,
  roughness: 0.85,
  roughnessMap: perlageTex,
  bumpMap: perlageTex,
  bumpScale: 0.003,
  envMapIntensity: 1.3,
  clearcoat: 0.2,
  clearcoatRoughness: 0.4,
});

const matSteel = new THREE.MeshPhysicalMaterial({
  color: 0xd5dade,
  metalness: 1.0,
  roughness: 0.17,
  envMapIntensity: 1.7,
  clearcoat: 0.35,
  clearcoatRoughness: 0.12,
});

const matSteelWheel = new THREE.MeshPhysicalMaterial({
  color: 0xc6ccd2,
  metalness: 1.0,
  roughness: 0.22,
  envMapIntensity: 1.6,
  clearcoat: 0.25,
  clearcoatRoughness: 0.15,
});

const matBlued = new THREE.MeshPhysicalMaterial({
  color: 0x2b4b93,
  metalness: 1.0,
  roughness: 0.22,
  envMapIntensity: 1.5,
  clearcoat: 0.5,
  clearcoatRoughness: 0.1,
});

const matGold = new THREE.MeshPhysicalMaterial({
  color: 0xf0c163,
  metalness: 1.0,
  roughness: 0.2,
  envMapIntensity: 1.6,
  clearcoat: 0.3,
  clearcoatRoughness: 0.15,
});

const matRuby = new THREE.MeshPhysicalMaterial({
  color: 0xa01028,
  metalness: 0.0,
  roughness: 0.05,
  transmission: 0.6,
  thickness: 0.45,
  ior: 1.77,
  clearcoat: 1.0,
  clearcoatRoughness: 0.04,
  envMapIntensity: 1.2,
  transparent: true,
  side: THREE.DoubleSide,
});

/* ------------------------------------------------------------------ */
/*  Geometry helpers                                                   */
/* ------------------------------------------------------------------ */

const MODULE = 0.1; // one tooth size per mesh
const TWO_PI = Math.PI * 2;

function pitchRadius(teeth: number): number {
  return (MODULE * teeth) / 2;
}

function gearShape(teeth: number, addendum = 0.9, dedendum = 1.25): THREE.Shape {
  const r = pitchRadius(teeth);
  const rOut = r + MODULE * addendum;
  const rRoot = Math.max(0.04, r - MODULE * dedendum);
  const step = TWO_PI / teeth;
  const pts: THREE.Vector2[] = [];

  for (let i = 0; i < teeth; i++) {
    const base = i * step;
    const add = (frac: number, rad: number): void => {
      const a = base + frac * step;
      pts.push(new THREE.Vector2(rad * Math.cos(a), rad * Math.sin(a)));
    };
    add(0.0, rRoot);
    add(0.08, rOut);
    add(0.17, rOut);
    add(0.33, rOut);
    add(0.42, rRoot);
    add(0.62, rRoot);
    add(0.85, rRoot);
  }

  const shape = new THREE.Shape();
  shape.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) shape.lineTo(pts[i].x, pts[i].y);
  shape.closePath();
  return shape;
}

function addCrossings(shape: THREE.Shape, rInner: number, rHub: number, count: number): void {
  const step = TWO_PI / count;
  const frac = 0.62;
  for (let i = 0; i < count; i++) {
    const a0 = i * step + step * 0.08;
    const a1 = a0 + step * frac;
    const path = new THREE.Path();
    const N = 12;
    for (let j = 0; j <= N; j++) {
      const a = a0 + (a1 - a0) * (j / N);
      const x = rInner * Math.cos(a);
      const y = rInner * Math.sin(a);
      if (j === 0) path.moveTo(x, y);
      else path.lineTo(x, y);
    }
    for (let j = N; j >= 0; j--) {
      const a = a0 + (a1 - a0) * (j / N);
      path.lineTo(rHub * Math.cos(a), rHub * Math.sin(a));
    }
    path.closePath();
    shape.holes.push(path);
  }
}

/** Extrude a shape into a horizontal, vertically centred solid (flat part). */
function extrudeFlat(shape: THREE.Shape, depth: number, bevel = 0.015): THREE.BufferGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 2,
    curveSegments: 28,
  });
  geo.rotateX(-Math.PI / 2);
  geo.computeBoundingBox();
  const bb = geo.boundingBox;
  if (bb) geo.translate(0, -(bb.min.y + bb.max.y) / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function wheelGeometry(teeth: number, depth: number, crossings: number): THREE.BufferGeometry {
  const r = pitchRadius(teeth);
  const shape = gearShape(teeth, 0.9, 1.25);
  const rInner = r - MODULE * 1.7;
  const rHub = Math.max(0.22, r * 0.22);
  if (crossings > 0 && rInner > rHub + 0.14) addCrossings(shape, rInner, rHub, crossings);
  return extrudeFlat(shape, depth, 0.012);
}

function pinionGeometry(leaves: number, depth: number): THREE.BufferGeometry {
  const shape = gearShape(leaves, 1.15, 1.55);
  return extrudeFlat(shape, depth, 0.008);
}

/** Ring (annulus) shape centred at origin – used for barrel drum / jewels / chatons. */
function ringShape(rOuter: number, rInner: number): THREE.Shape {
  const s = new THREE.Shape();
  s.absarc(0, 0, rOuter, 0, TWO_PI, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0, rInner, 0, TWO_PI, true);
  s.holes.push(hole);
  return s;
}

/** Rounded rectangle centred at origin (shape space x -> world x, shape y -> world -z). */
function roundedRectShape(w: number, h: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  const hw = w / 2;
  const hh = h / 2;
  s.moveTo(-hw + r, -hh);
  s.lineTo(hw - r, -hh);
  s.quadraticCurveTo(hw, -hh, hw, -hh + r);
  s.lineTo(hw, hh - r);
  s.quadraticCurveTo(hw, hh, hw - r, hh);
  s.lineTo(-hw + r, hh);
  s.quadraticCurveTo(-hw, hh, -hw, hh - r);
  s.lineTo(-hw, -hh + r);
  s.quadraticCurveTo(-hw, -hh, -hw + r, -hh);
  s.closePath();
  return s;
}

/** Ribbon (thick polyline) from world-space (x,z) points; shape y = -z. */
function ribbonShape(pts: [number, number][], width: number): THREE.Shape {
  const half = width / 2;
  const left: THREE.Vector2[] = [];
  const right: THREE.Vector2[] = [];
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i];
    const prev = pts[Math.max(0, i - 1)];
    const next = pts[Math.min(pts.length - 1, i + 1)];
    let dx = next[0] - prev[0];
    let dz = next[1] - prev[1];
    const len = Math.hypot(dx, dz) || 1;
    dx /= len;
    dz /= len;
    const nx = -dz;
    const nz = dx;
    left.push(new THREE.Vector2(p[0] + nx * half, -(p[1] + nz * half)));
    right.push(new THREE.Vector2(p[0] - nx * half, -(p[1] - nz * half)));
  }
  const s = new THREE.Shape();
  s.moveTo(left[0].x, left[0].y);
  for (let i = 1; i < left.length; i++) s.lineTo(left[i].x, left[i].y);
  for (let i = right.length - 1; i >= 0; i--) s.lineTo(right[i].x, right[i].y);
  s.closePath();
  return s;
}

/* ------------------------------------------------------------------ */
/*  Part registry                                                      */
/* ------------------------------------------------------------------ */

const parts: THREE.Object3D[] = [];

function addPart(obj: THREE.Object3D, name: string): THREE.Object3D {
  obj.name = name;
  parts.push(obj);
  scene.add(obj);
  return obj;
}

function meshOf(geo: THREE.BufferGeometry, mat: THREE.Material, name: string): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = true;
  m.receiveShadow = true;
  addPart(m, name);
  return m;
}

/* ------------------------------------------------------------------ */
/*  Train layout (module 0.1 -> exact meshing distances)               */
/* ------------------------------------------------------------------ */

const teeth = {
  barrel: 72,
  center: 80,
  centerPinion: 12,
  third: 75,
  thirdPinion: 10,
  fourth: 80,
  fourthPinion: 10,
  escape: 15,
  escapePinion: 8,
};

const radius = {
  barrel: pitchRadius(teeth.barrel),
  center: pitchRadius(teeth.center),
  centerPinion: pitchRadius(teeth.centerPinion),
  third: pitchRadius(teeth.third),
  thirdPinion: pitchRadius(teeth.thirdPinion),
  fourth: pitchRadius(teeth.fourth),
  fourthPinion: pitchRadius(teeth.fourthPinion),
  escape: pitchRadius(teeth.escape),
  escapePinion: pitchRadius(teeth.escapePinion),
};

function placeAt(from: { x: number; z: number }, dist: number, angleDeg: number): THREE.Vector3 {
  const a = (angleDeg * Math.PI) / 180;
  return new THREE.Vector3(from.x + dist * Math.cos(a), 0, from.z + dist * Math.sin(a));
}

const posBarrel = new THREE.Vector3(0, 0, 0);
const posCenter = placeAt(posBarrel, radius.barrel + radius.centerPinion, 0);
const posThird = placeAt(posCenter, radius.center + radius.thirdPinion, 40);
const posFourth = placeAt(posThird, radius.third + radius.fourthPinion, -75);
const posEscape = placeAt(posFourth, radius.fourth + radius.escapePinion, -90);

const posPallet = new THREE.Vector3(posEscape.x + 0.9, 0, posEscape.z - 1.6);
const posBalance = new THREE.Vector3(posPallet.x - 4.2, 0, posPallet.z);

/* ------------------------------------------------------------------ */
/*  Main plate                                                         */
/* ------------------------------------------------------------------ */

const PLATE_X = 4.5;
const PLATE_Z = -2.0;
const PLATE_W = 18.0;
const PLATE_H = 17.0;

const plateGeo = extrudeFlat(roundedRectShape(PLATE_W, PLATE_H, 2.4), 0.85, 0.05);
const mainPlate = meshOf(plateGeo, matPlate, 'main_plate');
mainPlate.position.set(PLATE_X, -0.425, PLATE_Z);

const plateTop = 0.0;

/* ------------------------------------------------------------------ */
/*  Barrel + mainspring + arbor + ratchet + click                      */
/* ------------------------------------------------------------------ */

// Barrel drum: toothed rim with an open top so the mainspring is visible.
const barrelShape = gearShape(teeth.barrel, 0.9, 1.25);
const barrelInnerHole = new THREE.Path();
barrelInnerHole.absarc(0, 0, radius.barrel - 0.75, 0, TWO_PI, true);
barrelShape.holes.push(barrelInnerHole);

const barrelMesh = meshOf(extrudeFlat(barrelShape, 1.25, 0.02), matBrassStriped, 'mainspring_barrel');
barrelMesh.position.set(posBarrel.x, 0.62, posBarrel.z);
barrelMesh.userData = {
  teeth: teeth.barrel,
  pinion: 0,
  radius: radius.barrel,
  pinionRadius: 0,
};

// Mainspring: flat spiral inside the barrel
function spiralGeometry(r0: number, r1: number, turns: number, tubeRadius: number, yFlat: number): THREE.BufferGeometry {
  const pts: THREE.Vector3[] = [];
  const N = 220;
  for (let i = 0; i <= N; i++) {
    const f = i / N;
    const a = f * turns * TWO_PI;
    const r = r0 + (r1 - r0) * f;
    pts.push(new THREE.Vector3(r * Math.cos(a), 0, r * Math.sin(a)));
  }
  const curve = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.05);
  const geo = new THREE.TubeGeometry(curve, Math.max(64, Math.floor(N * 2)), tubeRadius, 7, false);
  geo.translate(0, yFlat, 0);
  return geo;
}

const mainspring = meshOf(spiralGeometry(0.95, radius.barrel - 1.0, 7.5, 0.075, 0), matBlued, 'mainspring');
mainspring.position.set(posBarrel.x, 0.55, posBarrel.z);

const arborMesh = meshOf(new THREE.CylinderGeometry(0.33, 0.33, 1.6, 24, 1, false), matSteel, 'arbor');
arborMesh.position.set(posBarrel.x, 0.8, posBarrel.z);
arborMesh.userData = { barrelAxis: true };

// Ratchet wheel (on the barrel arbor) + click
const ratchetShape = gearShape(36, 0.85, 1.2);
const ratchetMesh = meshOf(extrudeFlat(ratchetShape, 0.16, 0.012), matBlued, 'ratchet_wheel');
ratchetMesh.position.set(posBarrel.x, 1.42, posBarrel.z);

const clickShape = ribbonShape(
  [
    [posBarrel.x + 2.1, posBarrel.z - 1.5],
    [posBarrel.x + 1.25, posBarrel.z - 0.75],
    [posBarrel.x + 0.72, posBarrel.z - 0.18],
  ],
  0.34
);
const clickMesh = meshOf(extrudeFlat(clickShape, 0.2, 0.01), matBlued, 'click');
clickMesh.position.set(0, 1.5, 0);

/* ------------------------------------------------------------------ */
/*  Going train wheels and their pinions                               */
/* ------------------------------------------------------------------ */

const WHEEL_DEPTH = 0.18;
const PINION_DEPTH = 1.15;

type TrainData = { teeth: number; pinion: number; radius: number; pinionRadius: number };

function buildStage(
  wheelName: string,
  pinionName: string,
  pos: THREE.Vector3,
  wheelTeeth: number,
  wheelRadius: number,
  pinionLeaves: number,
  pinionRadiusValue: number,
  wheelCrossings: number,
  wheelMat: THREE.Material
): { wheel: THREE.Mesh; pinion: THREE.Mesh } {
  const wheel = meshOf(wheelGeometry(wheelTeeth, WHEEL_DEPTH, wheelCrossings), wheelMat, wheelName);
  wheel.position.set(pos.x, 0.36, pos.z);
  const data: TrainData = {
    teeth: wheelTeeth,
    pinion: pinionLeaves,
    radius: wheelRadius,
    pinionRadius: pinionRadiusValue,
  };
  wheel.userData = data;

  const pinion = meshOf(pinionGeometry(pinionLeaves, PINION_DEPTH), matSteel, pinionName);
  pinion.position.set(pos.x, 0.72, pos.z);
  pinion.userData = data;

  return { wheel, pinion };
}

const centerStage = buildStage(
  'center_wheel', 'center_pinion', posCenter,
  teeth.center, radius.center, teeth.centerPinion, radius.centerPinion, 5, matSteelWheel
);

const thirdStage = buildStage(
  'third_wheel', 'third_pinion', posThird,
  teeth.third, radius.third, teeth.thirdPinion, radius.thirdPinion, 5, matSteelWheel
);

const fourthStage = buildStage(
  'fourth_wheel', 'fourth_pinion', posFourth,
  teeth.fourth, radius.fourth, teeth.fourthPinion, radius.fourthPinion, 5, matSteelWheel
);

const escapeStage = buildStage(
  'escape_wheel', 'escape_pinion', posEscape,
  teeth.escape, radius.escape, teeth.escapePinion, radius.escapePinion, 4, matSteelWheel
);

/* ------------------------------------------------------------------ */
/*  Escapement: pallet fork + balance + hairspring + cock + stud       */
/* ------------------------------------------------------------------ */

// Pallet fork (local +x points at the escape wheel)
const forkShapePoints: [number, number][] = [
  [-0.45, -0.34],
  [-0.45, 0.34],
  [1.10, 0.44],
  [1.62, 0.92],
  [1.86, 0.74],
  [1.48, 0.24],
  [1.48, -0.24],
  [1.86, -0.74],
  [1.62, -0.92],
  [1.10, -0.44],
];
const forkShape = new THREE.Shape();
// shape space: x -> world x, y -> world -z (we want the fork drawn in the horizontal plane)
forkShape.moveTo(forkShapePoints[0][0], forkShapePoints[0][1]);
for (let i = 1; i < forkShapePoints.length; i++) forkShape.lineTo(forkShapePoints[i][0], forkShapePoints[i][1]);
forkShape.closePath();

const palletFork = meshOf(extrudeFlat(forkShape, 0.2, 0.012), matSteel, 'pallet_fork');
palletFork.position.set(posPallet.x, 0.5, posPallet.z);

const forkBaseAngle =
  Math.atan2(-(posEscape.z - posPallet.z), posEscape.x - posPallet.x);
palletFork.rotation.y = forkBaseAngle;

// Balance wheel: rim + crossings (screwed rim look via small screws)
const balanceRadius = 3.2;
const balanceShape = ringShape(balanceRadius, balanceRadius - 0.42);
const balanceMesh = meshOf(extrudeFlat(balanceShape, 0.35, 0.02), matSteelWheel, 'balance_wheel');
balanceMesh.position.set(posBalance.x, 0.98, posBalance.z);

// Balance screws around the rim
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * TWO_PI;
  const screw = meshOf(new THREE.CylinderGeometry(0.14, 0.14, 0.22, 12, 1, false), matBlued, `balance_screw_${i + 1}`);
  screw.position.set(
    posBalance.x + Math.cos(a) * (balanceRadius - 0.21),
    0.98,
    posBalance.z + Math.sin(a) * (balanceRadius - 0.21)
  );
}

// Hairspring: flat blued spiral
const hairspring = meshOf(spiralGeometry(0.75, 2.35, 6, 0.035, 0), matBlued, 'hairspring');
hairspring.position.set(posBalance.x, 1.26, posBalance.z);

// Stud: outer terminal of the hairspring, fixed to the cock
const stud = meshOf(new THREE.CylinderGeometry(0.18, 0.18, 0.4, 14, 1, false), matBlued, 'stud');
stud.position.set(posBalance.x + 2.35, 1.26, posBalance.z);

// Balance cock
const cockShape = ribbonShape(
  [
    [posBalance.x + 4.6, posBalance.z - 2.7],
    [posBalance.x + 2.0, posBalance.z - 1.0],
    [posBalance.x, posBalance.z],
  ],
  1.5
);
const balanceCock = meshOf(extrudeFlat(cockShape, 0.28, 0.04), matBrassStriped, 'balance_cock');
balanceCock.position.set(0, 1.55, 0);

/* ------------------------------------------------------------------ */
/*  Bridges                                                            */
/* ------------------------------------------------------------------ */

const barrelBridgeShape = ribbonShape(
  [
    [posBarrel.x - 2.6, posBarrel.z + 2.7],
    [posBarrel.x, posBarrel.z],
    [posBarrel.x + 1.6, posBarrel.z - 2.4],
  ],
  1.35
);
const bridgeBarrel = meshOf(extrudeFlat(barrelBridgeShape, 0.22, 0.04), matBrassStriped, 'bridge_barrel');
bridgeBarrel.position.set(0, 1.1, 0);

const trainBridgeShape = ribbonShape(
  [
    [posThird.x, posThird.z],
    [posFourth.x, posFourth.z],
    [posEscape.x, posEscape.z],
  ],
  1.0
);
const bridgeTrain = meshOf(extrudeFlat(trainBridgeShape, 0.22, 0.04), matBrassStriped, 'bridge_train');
bridgeTrain.position.set(0, 1.1, 0);

// Engraving on the barrel bridge
const engrTex = engravingTexture('UNITAS 6497  17 JEWELS  SWISS MADE');
const engraving = new THREE.Mesh(
  new THREE.PlaneGeometry(6.4, 1.0),
  new THREE.MeshBasicMaterial({ map: engrTex, transparent: true, depthWrite: false })
);
engraving.name = 'engraving';
engraving.rotation.x = -Math.PI / 2;
engraving.rotation.z = 0;
engraving.position.set(posBarrel.x - 0.4, 1.115, posBarrel.z + 1.15);
parts.push(engraving);
scene.add(engraving);

/* ------------------------------------------------------------------ */
/*  Jewels (17) + gold chatons                                         */
/* ------------------------------------------------------------------ */

type JewelSpec = { x: number; z: number; rPivot: number };

const jewelSpecs: JewelSpec[] = [
  { x: posBarrel.x, z: posBarrel.z, rPivot: 0.33 },              // 1 barrel arbor
  { x: posCenter.x, z: posCenter.z, rPivot: radius.centerPinion }, // 2 center
  { x: posCenter.x, z: posCenter.z, rPivot: radius.centerPinion }, // 3 center
  { x: posThird.x, z: posThird.z, rPivot: radius.thirdPinion },    // 4 third
  { x: posThird.x, z: posThird.z, rPivot: radius.thirdPinion },    // 5 third
  { x: posFourth.x, z: posFourth.z, rPivot: radius.fourthPinion }, // 6 fourth
  { x: posFourth.x, z: posFourth.z, rPivot: radius.fourthPinion }, // 7 fourth
  { x: posEscape.x, z: posEscape.z, rPivot: radius.escapePinion }, // 8 escape
  { x: posEscape.x, z: posEscape.z, rPivot: radius.escapePinion }, // 9 escape
  { x: posPallet.x, z: posPallet.z, rPivot: 0.25 },                // 10 pallet
  { x: posPallet.x, z: posPallet.z, rPivot: 0.25 },                // 11 pallet
  { x: posBalance.x, z: posBalance.z, rPivot: 0.25 },              // 12 balance
  { x: posBalance.x, z: posBalance.z, rPivot: 0.25 },              // 13 balance
  { x: posBarrel.x - 1.9, z: posBarrel.z + 1.9, rPivot: 0.25 },    // 14 extra (bridge)
  { x: posThird.x + 1.5, z: posThird.z + 1.4, rPivot: 0.25 },      // 15 extra
  { x: posFourth.x + 1.4, z: posFourth.z + 1.5, rPivot: 0.25 },    // 16 extra
  { x: posEscape.x - 1.6, z: posEscape.z + 1.1, rPivot: 0.25 },    // 17 extra
];

for (let i = 0; i < jewelSpecs.length; i++) {
  const spec = jewelSpecs[i];
  const rOut = spec.rPivot + 0.26;
  const rIn = spec.rPivot + 0.04;

  const jewel = meshOf(extrudeFlat(ringShape(rOut, rIn), 0.13, 0.01), matRuby, `jewel_${i + 1}`);
  jewel.position.set(spec.x, 1.31, spec.z);

  const chaton = meshOf(extrudeFlat(ringShape(rOut + 0.18, rOut - 0.02), 0.1, 0.012), matGold, `chaton_${i + 1}`);
  chaton.position.set(spec.x, 1.24, spec.z);
}

/* ------------------------------------------------------------------ */
/*  Screws                                                             */
/* ------------------------------------------------------------------ */

function screwGeometry(scale: number): THREE.BufferGeometry {
  const rHead = 0.52 * scale;
  const s = new THREE.Shape();
  s.absarc(0, 0, rHead, 0, TWO_PI, false);
  const slot = new THREE.Path();
  const sl = rHead * 0.82;
  const sw = rHead * 0.16;
  slot.moveTo(-sl, -sw);
  slot.lineTo(sl, -sw);
  slot.lineTo(sl, sw);
  slot.lineTo(-sl, sw);
  slot.closePath();
  s.holes.push(slot);
  return extrudeFlat(s, 0.18, 0.02);
}

const screwPositions: [number, number, number][] = [
  [posBarrel.x - 2.6, 1.22, posBarrel.z + 2.7],
  [posBarrel.x - 1.9, 1.22, posBarrel.z + 1.9],
  [posCenter.x + 2.9, 1.22, posCenter.z - 2.6],
  [posThird.x + 1.5, 1.22, posThird.z + 1.4],
  [posFourth.x + 1.4, 1.22, posFourth.z + 1.5],
  [posEscape.x - 1.6, 1.22, posEscape.z + 1.1],
  [posBalance.x + 4.6, 1.68, posBalance.z - 2.7],
  [PLATE_X + PLATE_W / 2 - 1.6, 1.22, PLATE_Z - PLATE_H / 2 + 1.8],
];

for (let i = 0; i < screwPositions.length; i++) {
  const p = screwPositions[i];
  const screw = meshOf(screwGeometry(i === 6 ? 1.35 : 1.0), matBlued, `screw_${i + 1}`);
  screw.position.set(p[0], p[1], p[2]);
}

/* ------------------------------------------------------------------ */
/*  Motion works: cannon pinion, minute wheel, hour wheel              */
/* ------------------------------------------------------------------ */

const motionZ = posCenter.z - 2.0;

const cannonShape = gearShape(10, 1.1, 1.5);
const cannonPinion = meshOf(extrudeFlat(cannonShape, 0.55, 0.01), matSteelWheel, 'cannon_pinion');
cannonPinion.position.set(posCenter.x, 1.45, posCenter.z);
cannonPinion.userData = { teeth: 10, pinion: 0, radius: pitchRadius(10), pinionRadius: 0 };

const minuteWheelShape = gearShape(30, 0.9, 1.25);
addCrossings(minuteWheelShape, pitchRadius(30) - MODULE * 1.7, 0.24, 4);
const minuteWheel = meshOf(extrudeFlat(minuteWheelShape, 0.16, 0.012), matBrassStriped, 'minute_wheel');
minuteWheel.position.set(posCenter.x, 1.05, motionZ);
minuteWheel.userData = { teeth: 30, pinion: 8, radius: pitchRadius(30), pinionRadius: pitchRadius(8) };

const minuteWheelPinion = meshOf(pinionGeometry(8, 0.7), matSteel, 'minute_wheel_pinion');
minuteWheelPinion.position.set(posCenter.x, 1.3, motionZ);
minuteWheelPinion.userData = { teeth: 30, pinion: 8, radius: pitchRadius(30), pinionRadius: pitchRadius(8) };

const hourWheelShape = gearShape(32, 0.9, 1.25);
addCrossings(hourWheelShape, pitchRadius(32) - MODULE * 1.7, 0.26, 4);
const hourWheel = meshOf(extrudeFlat(hourWheelShape, 0.16, 0.012), matBrassStriped, 'hour_wheel');
hourWheel.position.set(posCenter.x, 0.86, posCenter.z);
hourWheel.userData = { teeth: 32, pinion: 0, radius: pitchRadius(32), pinionRadius: 0 };

/* ------------------------------------------------------------------ */
/*  Hands                                                              */
/* ------------------------------------------------------------------ */

function handShape(length: number, width: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-0.55, width * 0.55);
  s.lineTo(length * 0.55, width * 0.5);
  s.lineTo(length, 0.03);
  s.lineTo(length, -0.03);
  s.lineTo(length * 0.55, -width * 0.5);
  s.lineTo(-0.55, -width * 0.55);
  s.closePath();
  return s;
}

function makeHand(name: string, length: number, width: number, y: number, pos: THREE.Vector3, mat: THREE.Material): THREE.Mesh {
  const h = meshOf(extrudeFlat(handShape(length, width), 0.05, 0.008), mat, name);
  h.position.set(pos.x, y, pos.z);
  return h;
}

const hourHand = makeHand('hour_hand', 2.3, 0.42, 1.72, posCenter, matBlued);
const minuteHand = makeHand('minute_hand', 3.6, 0.34, 2.0, posCenter, matBlued);
const secondsHand = makeHand('second_hand', 2.7, 0.16, 2.28, posFourth, matGold);

/* ------------------------------------------------------------------ */
/*  Crown + stem + setting lever                                       */
/* ------------------------------------------------------------------ */

const stemGeo = new THREE.CylinderGeometry(0.24, 0.24, 5.2, 16, 1, false);
stemGeo.rotateZ(Math.PI / 2);
const stem = meshOf(stemGeo, matSteel, 'stem');
stem.position.set(PLATE_X + PLATE_W / 2 + 2.6, 0.55, -2.0);

const crownShape = gearShape(24, 0.95, 1.3);
const crownGeo = extrudeFlat(crownShape, 1.5, 0.03);
crownGeo.rotateY(Math.PI / 2); // crown axis along +x (on the stem)
const crown = meshOf(crownGeo, matSteel, 'crown');
crown.position.set(PLATE_X + PLATE_W / 2 + 5.2, 0.55, -2.0);

const settingLeverShape = ribbonShape(
  [
    [PLATE_X + PLATE_W / 2 - 0.4, -2.4],
    [PLATE_X + PLATE_W / 2 - 1.9, -1.2],
  ],
  0.4
);
const settingLever = meshOf(extrudeFlat(settingLeverShape, 0.2, 0.01), matBlued, 'setting_lever');
settingLever.position.set(0, 1.28, 0);

/* ------------------------------------------------------------------ */
/*  Labels (canvas sprites)                                            */
/* ------------------------------------------------------------------ */

type LabelEntry = { sprite: THREE.Sprite; part: THREE.Object3D; dy: number };

const labels: LabelEntry[] = [];

function makeLabel(text: string): THREE.Sprite {
  const [canvasEl, g] = makeCanvas(640, 128);
  g.clearRect(0, 0, 640, 128);
  g.font = 'bold 58px sans-serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillStyle = 'rgba(190,215,255,0.22)';
  g.fillText(text, 322, 68);
  g.fillStyle = '#e7f1ff';
  g.fillText(text, 320, 64);

  const tex = new THREE.CanvasTexture(canvasEl);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(5.0, 1.0, 1);
  return sprite;
}

function addLabel(text: string, part: THREE.Object3D, dy: number): void {
  const s = makeLabel(text);
  scene.add(s);
  labels.push({ sprite: s, part, dy });
}

addLabel('mainspring barrel', barrelMesh, 2.6);
addLabel('center wheel 80 / pinion 12', centerStage.wheel, 2.2);
addLabel('third wheel 75 / pinion 10', thirdStage.wheel, 2.2);
addLabel('fourth wheel 80 / pinion 10', fourthStage.wheel, 2.2);
addLabel('escape wheel 15', escapeStage.wheel, 2.2);
addLabel('pallet fork', palletFork, 2.0);
addLabel('balance wheel', balanceMesh, 2.2);
addLabel('hairspring', hairspring, 2.0);
addLabel('crown', crown, 2.2);
addLabel('minute hand', minuteHand, 1.2);
addLabel('hour hand', hourHand, 1.2);
addLabel('seconds hand', secondsHand, 1.2);

/* ------------------------------------------------------------------ */
/*  Explode                                                            */
/* ------------------------------------------------------------------ */

const CENTRE = new THREE.Vector3(4.4, 0.75, -2.0);
const assembledPos: THREE.Vector3[] = parts.map((p) => p.position.clone());
const explodeDir: THREE.Vector3[] = parts.map((p, i) => {
  const d = new THREE.Vector3(
    p.position.x - CENTRE.x,
    (p.position.y - CENTRE.y) * 2.2,
    p.position.z - CENTRE.z
  );
  if (d.length() < 0.001) {
    d.set(Math.cos(i * 2.399), 0.5, Math.sin(i * 2.399));
  }
  return d.normalize();
});
const EXPLODE_DISTANCE = 15.0;

let explodeFactor = 0;

function applyExplode(f: number): void {
  explodeFactor = THREE.MathUtils.clamp(f, 0, 1);
  for (let i = 0; i < parts.length; i++) {
    const p = parts[i];
    p.position.copy(assembledPos[i]).addScaledVector(explodeDir[i], EXPLODE_DISTANCE * explodeFactor);
  }
}

/* ------------------------------------------------------------------ */
/*  Simulation                                                         */
/* ------------------------------------------------------------------ */

interface WatchState {
  t: number;
  balance: number;
  pallet: number;
  escape: number;
  fourth: number;
  third: number;
  center: number;
  barrel: number;
  second: number;
  minute: number;
  hour: number;
}

const watch = {
  parts,
  paused: false,
  t: 0,
  reset(): void {
    watch.t = 0;
    applyAngles(watch.state());
  },
  step(dt: number): void {
    if (!Number.isFinite(dt) || dt <= 0) return;
    watch.t += dt;
  },
  state(): WatchState {
    const t = watch.t;
    const k = Math.floor(5 * t);
    const tau = k / 5;

    const balance = 1.2 * Math.PI * Math.sin(TWO_PI * 2.5 * t);
    const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
    const escape = -k * (TWO_PI / 30);
    const fourth = (TWO_PI * tau) / 60;
    const third = (-fourth * teeth.fourthPinion) / teeth.third;
    const center = (TWO_PI * tau) / 3600;
    const barrel = (-center * teeth.centerPinion) / teeth.barrel;
    const second = fourth;
    const minute = center;
    const hour = minute / 12;

    return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
  },
  explode(f: number): void {
    applyExplode(f);
  },
};

(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

function applyAngles(s: WatchState): void {
  // going train (wheel + its pinion share the angle)
  barrelMesh.rotation.y = s.barrel;
  arborMesh.rotation.y = s.barrel;
  ratchetMesh.rotation.y = s.barrel;

  centerStage.wheel.rotation.y = s.center;
  centerStage.pinion.rotation.y = s.center;

  thirdStage.wheel.rotation.y = s.third;
  thirdStage.pinion.rotation.y = s.third;

  fourthStage.wheel.rotation.y = s.fourth;
  fourthStage.pinion.rotation.y = s.fourth;

  escapeStage.wheel.rotation.y = s.escape;
  escapeStage.pinion.rotation.y = s.escape;

  // escapement
  palletFork.rotation.y = forkBaseAngle + s.pallet;
  balanceMesh.rotation.y = s.balance;
  for (const child of scene.children) {
    if (child.name.startsWith('balance_screw_')) {
      const idx = parseInt(child.name.slice('balance_screw_'.length), 10) - 1;
      const a = (idx / 8) * TWO_PI + s.balance;
      child.position.x = posBalance.x + Math.cos(a) * (balanceRadius - 0.21);
      child.position.z = posBalance.z + Math.sin(a) * (balanceRadius - 0.21);
    }
  }

  // hairspring breathes and turns with the balance
  const breathe = 1 + 0.055 * (s.balance / (1.2 * Math.PI));
  hairspring.scale.set(breathe, 1, breathe);
  hairspring.rotation.y = s.balance;

  // motion works
  cannonPinion.rotation.y = s.minute;
  minuteWheel.rotation.y = -s.minute * (10 / 30);
  minuteWheelPinion.rotation.y = -s.minute * (10 / 30);
  hourWheel.rotation.y = s.hour;

  // hands
  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondsHand.rotation.y = s.second;
}

applyExplode(0);
applyAngles(watch.state());

/* ------------------------------------------------------------------ */
/*  Animation loop                                                     */
/* ------------------------------------------------------------------ */

const clock = new THREE.Clock();
let firstFrame = true;
let explodeAnimFrom = 0;
let explodeAnimTo = 0;
let explodeAnimT = 1;

function startExplodeAnimation(to: number): void {
  explodeAnimFrom = explodeFactor;
  explodeAnimTo = to;
  explodeAnimT = 0;
}

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === 'e' || e.key === 'E') {
    startExplodeAnimation(explodeAnimTo > 0.5 || explodeAnimTo === 1 ? 0 : 1);
    if (explodeAnimT >= 1) {
      startExplodeAnimation(explodeFactor > 0.5 ? 0 : 1);
    }
  }
});

// Small HTML button (no external assets)
const button = document.createElement('button');
button.textContent = 'Explode / Assemble (E)';
button.style.position = 'fixed';
button.style.left = '16px';
button.style.bottom = '16px';
button.style.padding = '8px 14px';
button.style.borderRadius = '8px';
button.style.border = '1px solid rgba(180,200,230,0.45)';
button.style.background = 'rgba(20,24,32,0.75)';
button.style.color = '#dbe8ff';
button.style.font = '14px sans-serif';
button.style.cursor = 'pointer';
button.addEventListener('click', () => {
  startExplodeAnimation(explodeFactor > 0.5 ? 0 : 1);
});
document.body.appendChild(button);

renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 1 / 30);

  if (!watch.paused) {
    watch.step(delta);
  }

  // explode animation (only the key / button animate it)
  if (explodeAnimT < 1) {
    explodeAnimT = Math.min(1, explodeAnimT + delta / 0.9);
    const e = explodeAnimT * explodeAnimT * (3 - 2 * explodeAnimT);
    applyExplode(explodeAnimFrom + (explodeAnimTo - explodeAnimFrom) * e);
  }

  applyAngles(watch.state());

  // labels follow their parts
  for (const l of labels) {
    l.sprite.position.set(l.part.position.x, l.part.position.y + l.dy, l.part.position.z);
  }

  controls.update();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```