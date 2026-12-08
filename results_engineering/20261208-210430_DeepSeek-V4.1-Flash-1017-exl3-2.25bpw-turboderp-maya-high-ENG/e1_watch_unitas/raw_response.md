```ts
import * as THREE from 'three';
// @ts-ignore
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
// @ts-ignore
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
// @ts-ignore
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
// @ts-ignore
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
// @ts-ignore
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';

/* -------------------------------------------------------------------------------------------------
   Renderer / scene / camera
------------------------------------------------------------------------------------------------- */

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0px';
document.body.style.overflow = 'hidden';
document.body.style.background = '#050608';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050608);

const camera = new THREE.PerspectiveCamera(
  42,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);
camera.position.set(12, 15, 14);
camera.lookAt(0.5, 2.4, 0);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0.5, 2.4, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 8;
controls.maxDistance = 60;
controls.maxPolarAngle = Math.PI * 0.56;
controls.update();

/* -------------------------------------------------------------------------------------------------
   Environment, lights, depth of field
------------------------------------------------------------------------------------------------- */

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

const hemi = new THREE.HemisphereLight(0xb8cbff, 0x120f0a, 0.55);
scene.add(hemi);

const keyLight = new THREE.DirectionalLight(0xfff0dc, 4.2);
keyLight.position.set(12, 20, 10);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 70;
keyLight.shadow.camera.left = -18;
keyLight.shadow.camera.right = 18;
keyLight.shadow.camera.top = 18;
keyLight.shadow.camera.bottom = -18;
keyLight.shadow.bias = -0.00035;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xc2d8ff, 1.65);
fillLight.position.set(-14, 9, -9);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffd8a0, 3.1);
rimLight.position.set(-6, 8, 16);
scene.add(rimLight);

const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(60, 60),
  new THREE.MeshPhysicalMaterial({
    color: 0x050608,
    metalness: 0.2,
    roughness: 0.88,
    envMapIntensity: 0.35
  })
);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -1.3;
floor.receiveShadow = true;
scene.add(floor);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bokehPass = new BokehPass(scene, camera, {
  focus: 22.0,
  aperture: 0.00055,
  maxblur: 0.009
});
bokehPass.renderToScreen = true;
composer.addPass(bokehPass);

/* -------------------------------------------------------------------------------------------------
   Procedural textures / materials
------------------------------------------------------------------------------------------------- */

function canvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas context unavailable');
  draw(ctx, width, height);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  return tex;
}

const perlageTexture = canvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#81632f';
  ctx.fillRect(0, 0, w, h);
  const step = 32;
  for (let gy = 0; gy < h / step; gy++) {
    for (let gx = 0; gx < w / step; gx++) {
      const cx = gx * step + (gy % 2) * 16 + 8;
      const cy = gy * step + 8;
      const r = 10 + Math.random() * 7;
      const grad = ctx.createRadialGradient(
        cx - r * 0.35,
        cy - r * 0.35,
        r * 0.12,
        cx,
        cy,
        r
      );
      grad.addColorStop(0, 'rgba(245, 216, 155, 0.58)');
      grad.addColorStop(0.48, 'rgba(165, 121, 54, 0.34)');
      grad.addColorStop(1, 'rgba(45, 32, 14, 0.0)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  for (let i = 0; i < 1800; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    ctx.fillStyle = Math.random() > 0.5 ? 'rgba(255,235,180,0.10)' : 'rgba(20,15,8,0.12)';
    ctx.beginPath();
    ctx.arc(x, y, 0.6 + Math.random() * 1.3, 0, Math.PI * 2);
    ctx.fill();
  }
});
perlageTexture.repeat.set(0.27, 0.27);

const genevaTexture = canvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#aab0b8';
  ctx.fillRect(0, 0, w, h);
  ctx.save();
  ctx.translate(w / 2, h / 2);
  ctx.rotate(-Math.PI / 4);
  for (let x = -w; x < w; x += 18) {
    const grad = ctx.createLinearGradient(x, 0, x + 18, 0);
    grad.addColorStop(0, '#616873');
    grad.addColorStop(0.32, '#f3f5f7');
    grad.addColorStop(0.68, '#b2b8c0');
    grad.addColorStop(1, '#555b64');
    ctx.fillStyle = grad;
    ctx.fillRect(x, -h, 18, 2 * h);
  }
  ctx.restore();
  ctx.strokeStyle = 'rgba(35,40,46,0.18)';
  ctx.lineWidth = 1;
  for (let x = 0; x < w; x += 24) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
});
genevaTexture.repeat.set(0.24, 0.24);

const engravingTexture = canvasTexture(1024, 180, (ctx, w, h) => {
  ctx.clearRect(0, 0, w, h);
  ctx.font = '600 54px Georgia, "Times New Roman", serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.shadowColor = 'rgba(0,0,0,0.85)';
  ctx.shadowBlur = 6;
  ctx.shadowOffsetY = 2;
  ctx.fillStyle = 'rgba(255,235,190,0.96)';
  ctx.fillText('UNITAS 6497   17 JEWELS   SWISS MADE', w / 2, h / 2);
});

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xd9dde2,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.38,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.45
});

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xd2a44f,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.25,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.25
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xf0c15a,
  metalness: 1.0,
  roughness: 0.15,
  clearcoat: 0.45,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.5
});

const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x183a86,
  metalness: 0.96,
  roughness: 0.18,
  clearcoat: 0.7,
  clearcoatRoughness: 0.07,
  envMapIntensity: 1.35
});

const darkMat = new THREE.MeshPhysicalMaterial({
  color: 0x05070b,
  metalness: 0.55,
  roughness: 0.55,
  envMapIntensity: 0.8
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0xa00822,
  metalness: 0.0,
  roughness: 0.12,
  transmission: 0.58,
  thickness: 0.65,
  ior: 1.77,
  clearcoat: 1.0,
  clearcoatRoughness: 0.04,
  transparent: true,
  opacity: 0.92,
  envMapIntensity: 1.35
});

const plateMat = new THREE.MeshPhysicalMaterial({
  map: perlageTexture,
  color: 0xffffff,
  metalness: 0.78,
  roughness: 0.38,
  clearcoat: 0.2,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.0
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  map: genevaTexture,
  color: 0xffffff,
  metalness: 0.95,
  roughness: 0.2,
  clearcoat: 0.42,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.3
});

const handMat = new THREE.MeshPhysicalMaterial({
  color: 0x17377c,
  metalness: 0.95,
  roughness: 0.14,
  clearcoat: 0.8,
  clearcoatRoughness: 0.06,
  envMapIntensity: 1.4
});

/* -------------------------------------------------------------------------------------------------
   Geometry helpers
------------------------------------------------------------------------------------------------- */

function polar(r: number, a: number): THREE.Vector2 {
  return new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r);
}

function roundedRectShape(w: number, h: number, r: number): THREE.Shape {
  const x = -w / 2;
  const y = -h / 2;
  const s = new THREE.Shape();
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  s.closePath();
  return s;
}

function addCircleHole(shape: THREE.Shape, cx: number, cy: number, radius: number): void {
  const hole = new THREE.Path();
  hole.absarc(cx, cy, radius, 0, Math.PI * 2, true);
  shape.holes.push(hole);
}

function makeGearGeometry(
  teeth: number,
  module: number,
  thickness: number,
  spokes: number
): THREE.BufferGeometry {
  const pitch = (module * teeth) / 2;
  const root = pitch - module * 0.65;
  const tip = pitch + module * 0.65;
  const step = (Math.PI * 2) / teeth;

  const shape = new THREE.Shape();
  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    const pts = [
      polar(root, a),
      polar(root, a + 0.18 * step),
      polar(tip, a + 0.38 * step),
      polar(tip, a + 0.62 * step),
      polar(root, a + 0.82 * step),
      polar(root, a + step)
    ];
    if (i === 0) {
      shape.moveTo(pts[0].x, pts[0].y);
    } else {
      shape.lineTo(pts[0].x, pts[0].y);
    }
    for (let j = 1; j < pts.length; j++) {
      shape.lineTo(pts[j].x, pts[j].y);
    }
  }
  shape.closePath();

  if (spokes > 0 && root > module * 1.5) {
    const holeInner = Math.max(module * 2.0, pitch * 0.18);
    const holeOuter = root - module * 0.8;
    if (holeOuter > holeInner + module * 0.6) {
      const spokeStep = (Math.PI * 2) / spokes;
      for (let s = 0; s < spokes; s++) {
        const a0 = s * spokeStep + spokeStep * 0.16;
        const a1 = (s + 1) * spokeStep - spokeStep * 0.16;
        const pts: THREE.Vector2[] = [];
        pts.push(polar(holeInner, a0));
        pts.push(polar(holeOuter, a0));
        for (let k = 1; k <= 8; k++) {
          pts.push(polar(holeOuter, a0 + (a1 - a0) * (k / 8)));
        }
        pts.push(polar(holeInner, a1));
        for (let k = 7; k >= 1; k--) {
          pts.push(polar(holeInner, a0 + (a1 - a0) * (k / 8)));
        }
        const rev = pts.slice().reverse();
        const hole = new THREE.Path();
        hole.moveTo(rev[0].x, rev[0].y);
        for (let k = 1; k < rev.length; k++) {
          hole.lineTo(rev[k].x, rev[k].y);
        }
        hole.closePath();
        shape.holes.push(hole);
      }
    }
  }

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: thickness * 0.13,
    bevelSize: module * 0.18,
    bevelSegments: 2,
    curveSegments: 16
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function extrudeShapeMesh(
  shape: THREE.Shape,
  thickness: number,
  material: THREE.Material
): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: thickness * 0.14,
    bevelSize: 0.035,
    bevelSegments: 2,
    curveSegments: 20
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, material);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function makeGearMesh(
  name: string,
  teeth: number,
  module: number,
  thickness: number,
  material: THREE.Material,
  spokes: number
): THREE.Mesh {
  const mesh = new THREE.Mesh(makeGearGeometry(teeth, module, thickness, spokes), material);
  mesh.name = name;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function makePlateMesh(
  name: string,
  shape: THREE.Shape,
  thickness: number,
  material: THREE.Material,
  x: number,
  y: number,
  z: number
): THREE.Mesh {
  const mesh = extrudeShapeMesh(shape, thickness, material);
  mesh.name = name;
  mesh.position.set(x, y, z);
  return mesh;
}

function makeSpiralTube(
  r0: number,
  r1: number,
  turns: number,
  tubeRadius: number,
  material: THREE.Material
): THREE.Mesh {
  const points: THREE.Vector3[] = [];
  const segments = Math.max(64, Math.ceil(turns * 48));
  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const a = t * turns * Math.PI * 2;
    const r = r0 + (r1 - r0) * t;
    points.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(points);
  const geo = new THREE.TubeGeometry(curve, Math.max(128, segments * 2), tubeRadius, 6, false);
  const mesh = new THREE.Mesh(geo, material);
  mesh.castShadow = true;
  return mesh;
}

function makeHandMesh(
  name: string,
  length: number,
  width: number,
  material: THREE.Material
): THREE.Mesh {
  const s = new THREE.Shape();
  s.moveTo(-width * 0.8, -width * 0.55);
  s.lineTo(length * 0.78, -width * 0.28);
  s.lineTo(length, 0);
  s.lineTo(length * 0.78, width * 0.28);
  s.lineTo(-width * 0.8, width * 0.55);
  s.closePath();
  const mesh = extrudeShapeMesh(s, 0.12, material);
  mesh.name = name;
  return mesh;
}

function makePalletForkShape(): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-0.25, -0.22);
  s.lineTo(0.65, -0.22);
  s.lineTo(1.35, -0.10);
  s.lineTo(1.55, 0.10);
  s.lineTo(1.35, 0.30);
  s.lineTo(0.55, 0.20);
  s.lineTo(-0.25, 0.22);
  s.closePath();
  return s;
}

/* -------------------------------------------------------------------------------------------------
   Gear data and exact train placement
------------------------------------------------------------------------------------------------- */

interface GearData {
  teeth: number;
  pinion: number;
  radius: number;
  pinionRadius: number;
}

const MODULE = 0.1;

const barrelData: GearData = {
  teeth: 72,
  pinion: 8,
  radius: (MODULE * 72) / 2,
  pinionRadius: (MODULE * 8) / 2
};

const centerData: GearData = {
  teeth: 80,
  pinion: 12,
  radius: (MODULE * 80) / 2,
  pinionRadius: (MODULE * 12) / 2
};

const thirdData: GearData = {
  teeth: 75,
  pinion: 10,
  radius: (MODULE * 75) / 2,
  pinionRadius: (MODULE * 10) / 2
};

const fourthData: GearData = {
  teeth: 80,
  pinion: 10,
  radius: (MODULE * 80) / 2,
  pinionRadius: (MODULE * 10) / 2
};

const escapeData: GearData = {
  teeth: 15,
  pinion: 8,
  radius: (MODULE * 15) / 2,
  pinionRadius: (MODULE * 8) / 2
};

function deg(d: number): number {
  return (d * Math.PI) / 180;
}

const dBarrelCenter = barrelData.radius + centerData.pinionRadius;
const dCenterThird = centerData.radius + thirdData.pinionRadius;
const dThirdFourth = thirdData.radius + fourthData.pinionRadius;
const dFourthEscape = fourthData.radius + escapeData.pinionRadius;

const barrelAxis0 = new THREE.Vector2(0, 0);
const centerAxis0 = barrelAxis0
  .clone()
  .add(new THREE.Vector2(Math.cos(deg(10)) * dBarrelCenter, Math.sin(deg(10)) * dBarrelCenter));
const thirdAxis0 = centerAxis0
  .clone()
  .add(new THREE.Vector2(Math.cos(deg(160)) * dCenterThird, Math.sin(deg(160)) * dCenterThird));
const fourthAxis0 = thirdAxis0
  .clone()
  .add(new THREE.Vector2(Math.cos(deg(280)) * dThirdFourth, Math.sin(deg(280)) * dThirdFourth));
const escapeAxis0 = fourthAxis0
  .clone()
  .add(new THREE.Vector2(Math.cos(deg(190)) * dFourthEscape, Math.sin(deg(190)) * dFourthEscape));

const chainAxes = [barrelAxis0, centerAxis0, thirdAxis0, fourthAxis0, escapeAxis0];
const chainMean = new THREE.Vector2();
for (const p of chainAxes) chainMean.add(p);
chainMean.multiplyScalar(1 / chainAxes.length);

const AXIS: Record<'barrel' | 'center' | 'third' | 'fourth' | 'escape', THREE.Vector2> = {
  barrel: chainAxes[0].clone().sub(chainMean),
  center: chainAxes[1].clone().sub(chainMean),
  third: chainAxes[2].clone().sub(chainMean),
  fourth: chainAxes[3].clone().sub(chainMean),
  escape: chainAxes[4].clone().sub(chainMean)
};

const palletAxis = AXIS.escape.clone().add(new THREE.Vector2(1.2, 0.8));
const balanceAxis = new THREE.Vector2(1.3, -3.4);

const cannonAxis = AXIS.center.clone();
const minuteAxis = AXIS.center
  .clone()
  .add(new THREE.Vector2(Math.cos(deg(-70)) * 2.4, Math.sin(deg(-70)) * 2.4));
const hourAxis = minuteAxis
  .clone()
  .add(new THREE.Vector2(Math.cos(deg(-160)) * 2.5, Math.sin(deg(-160)) * 2.5));

/* -------------------------------------------------------------------------------------------------
   Part registry
------------------------------------------------------------------------------------------------- */

const parts: THREE.Object3D[] = [];
const basePositions = new Map<THREE.Object3D, THREE.Vector3>();
const usedNames = new Set<string>();

function addPart(obj: THREE.Object3D, name: string): void {
  if (!name) throw new Error('Part name must be non-empty');
  if (usedNames.has(name)) throw new Error('Duplicate part name: ' + name);
  usedNames.add(name);
  obj.name = name;
  scene.add(obj);
  parts.push(obj);
  basePositions.set(obj, obj.position.clone());
}

function placeOnAxis(obj: THREE.Object3D, axis: THREE.Vector2, y: number): void {
  obj.position.set(axis.x, y, axis.y);
}

/* -------------------------------------------------------------------------------------------------
   Plates, bridges, engraving
------------------------------------------------------------------------------------------------- */

const mainPlateShape = roundedRectShape(14.5, 11.5, 2.2);
const mainPlate = makePlateMesh('main_plate', mainPlateShape, 0.75, plateMat, 0, 0.18, -0.1);
addPart(mainPlate, 'main_plate');

const barrelBridgeShape = roundedRectShape(10.0, 3.2, 1.4);
addCircleHole(
  barrelBridgeShape,
  AXIS.barrel.x - (-1.2),
  -(AXIS.barrel.y - 1.6),
  0.85
);
addCircleHole(
  barrelBridgeShape,
  AXIS.center.x - (-1.2),
  -(AXIS.center.y - 1.6),
  0.9
);
const barrelBridge = makePlateMesh(
  'barrel_bridge',
  barrelBridgeShape,
  0.32,
  bridgeMat,
  -1.2,
  4.65,
  1.6
);
addPart(barrelBridge, 'barrel_bridge');

const trainBridgeShape = roundedRectShape(9.5, 5.2, 2.0);
addCircleHole(
  trainBridgeShape,
  AXIS.third.x - (-1.5),
  -(AXIS.third.y - 0.2),
  0.72
);
addCircleHole(
  trainBridgeShape,
  AXIS.fourth.x - (-1.5),
  -(AXIS.fourth.y - 0.2),
  0.78
);
addCircleHole(
  trainBridgeShape,
  AXIS.escape.x - (-1.5),
  -(AXIS.escape.y - 0.2),
  0.62
);
const trainBridge = makePlateMesh(
  'train_bridge',
  trainBridgeShape,
  0.32,
  bridgeMat,
  -1.5,
  4.9,
  0.2
);
addPart(trainBridge, 'train_bridge');

const palletBridgeShape = roundedRectShape(3.2, 2.2, 1.0);
addCircleHole(
  palletBridgeShape,
  palletAxis.x - (-2.7),
  -(palletAxis.y - (-1.5)),
  0.45
);
const palletBridge = makePlateMesh(
  'pallet_bridge',
  palletBridgeShape,
  0.25,
  bridgeMat,
  -2.7,
  4.45,
  -1.5
);
addPart(palletBridge, 'pallet_bridge');

const balanceCockShape = roundedRectShape(6.5, 6.0, 2.2);
addCircleHole(balanceCockShape, 0, 0, 2.3);
const balanceCock = makePlateMesh(
  'balance_cock',
  balanceCockShape,
  0.3,
  bridgeMat,
  balanceAxis.x,
  6.35,
  balanceAxis.y
);
addPart(balanceCock, 'balance_cock');

const engravingMaterial = new THREE.MeshBasicMaterial({
  map: engravingTexture,
  transparent: true,
  depthWrite: false,
  side: THREE.DoubleSide
});
const engraving = new THREE.Mesh(new THREE.PlaneGeometry(6.0, 0.9), engravingMaterial);
engraving.name = 'bridge_engraving';
engraving.rotation.x = -Math.PI / 2;
engraving.position.set(0.5, 0.19, 0.4);
trainBridge.add(engraving);

/* -------------------------------------------------------------------------------------------------
   Going train
------------------------------------------------------------------------------------------------- */

const mainspringBarrel = makeGearMesh(
  'mainspring_barrel',
  barrelData.teeth,
  MODULE,
  0.9,
  brassMat,
  0
);
mainspringBarrel.userData = barrelData;
placeOnAxis(mainspringBarrel, AXIS.barrel, 1.2);
addPart(mainspringBarrel, 'mainspring_barrel');

const barrelDrum = new THREE.Mesh(
  new THREE.CylinderGeometry(3.15, 3.15, 0.9, 64, 1, true),
  brassMat
);
barrelDrum.name = 'barrel_drum';
barrelDrum.position.set(AXIS.barrel.x, 1.35, AXIS.barrel.y);
barrelDrum.castShadow = true;
addPart(barrelDrum, 'barrel_drum');

const mainspring = makeSpiralTube(0.8, 3.15, 9, 0.05, steelMat);
mainspring.name = 'mainspring';
mainspring.position.set(AXIS.barrel.x, 1.55, AXIS.barrel.y);
addPart(mainspring, 'mainspring');

const arbor = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 4.4, 16),
  steelMat
);
arbor.name = 'arbor';
arbor.position.set(AXIS.barrel.x, 3.2, AXIS.barrel.y);
arbor.castShadow = true;
addPart(arbor, 'arbor');

const centerWheel = makeGearMesh(
  'center_wheel',
  centerData.teeth,
  MODULE,
  0.55,
  steelMat,
  5
);
centerWheel.userData = centerData;
placeOnAxis(centerWheel, AXIS.center, 2.0);
addPart(centerWheel, 'center_wheel');

const centerPinion = makeGearMesh(
  'center_pinion',
  centerData.pinion,
  MODULE,
  0.6,
  steelMat,
  0
);
placeOnAxis(centerPinion, AXIS.center, 1.2);
addPart(centerPinion, 'center_pinion');

const thirdWheel = makeGearMesh(
  'third_wheel',
  thirdData.teeth,
  MODULE,
  0.55,
  steelMat,
  5
);
thirdWheel.userData = thirdData;
placeOnAxis(thirdWheel, AXIS.third, 2.8);
addPart(thirdWheel, 'third_wheel');

const thirdPinion = makeGearMesh(
  'third_pinion',
  thirdData.pinion,
  MODULE,
  0.6,
  steelMat,
  0
);
placeOnAxis(thirdPinion, AXIS.third, 2.0);
addPart(thirdPinion, 'third_pinion');

const fourthWheel = makeGearMesh(
  'fourth_wheel',
  fourthData.teeth,
  MODULE,
  0.55,
  steelMat,
  5
);
fourthWheel.userData = fourthData;
placeOnAxis(fourthWheel, AXIS.fourth, 3.6);
addPart(fourthWheel, 'fourth_wheel');

const fourthPinion = makeGearMesh(
  'fourth_pinion',
  fourthData.pinion,
  MODULE,
  0.6,
  steelMat,
  0
);
placeOnAxis(fourthPinion, AXIS.fourth, 2.8);
addPart(fourthPinion, 'fourth_pinion');

const escapeWheel = makeGearMesh(
  'escape_wheel',
  escapeData.teeth,
  MODULE,
  0.3,
  steelMat,
  5
);
escapeWheel.userData = escapeData;
placeOnAxis(escapeWheel, AXIS.escape, 4.2);
addPart(escapeWheel, 'escape_wheel');

const escapePinion = makeGearMesh(
  'escape_pinion',
  escapeData.pinion,
  MODULE,
  0.45,
  steelMat,
  0
);
placeOnAxis(escapePinion, AXIS.escape, 3.6);
addPart(escapePinion, 'escape_pinion');

/* -------------------------------------------------------------------------------------------------
   Escapement / balance
------------------------------------------------------------------------------------------------- */

const palletFork = extrudeShapeMesh(makePalletForkShape(), 0.25, steelMat);
palletFork.name = 'pallet_fork';
palletFork.position.set(palletAxis.x, 4.2, palletAxis.y);
const palletBaseAngle = Math.atan2(
  -(AXIS.escape.y - palletAxis.y),
  AXIS.escape.x - palletAxis.x
);
palletFork.rotation.y = palletBaseAngle;

const palletStone1 = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.12, 0.14), rubyMat);
palletStone1.name = 'pallet_stone_1';
palletStone1.position.set(1.15, 0.03, 0.25);
palletFork.add(palletStone1);

const palletStone2 = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.12, 0.14), rubyMat);
palletStone2.name = 'pallet_stone_2';
palletStone2.position.set(1.15, 0.03, -0.25);
palletFork.add(palletStone2);

addPart(palletFork, 'pallet_fork');

const balanceGeometry = new THREE.TorusGeometry(3.0, 0.22, 16, 96);
balanceGeometry.rotateX(-Math.PI / 2);
const balanceWheel = new THREE.Mesh(balanceGeometry, steelMat);
balanceWheel.name = 'balance_wheel';
balanceWheel.position.set(balanceAxis.x, 5.5, balanceAxis.y);
balanceWheel.castShadow = true;
balanceWheel.receiveShadow = true;

for (let i = 0; i < 4; i++) {
  const a = (i * Math.PI) / 2;
  const screw = new THREE.Mesh(
    new THREE.CylinderGeometry(0.16, 0.16, 0.32, 12),
    bluedMat
  );
  screw.name = 'balance_screw_' + (i + 1);
  screw.position.set(Math.cos(a) * 2.85, 0.15, Math.sin(a) * 2.85);
  screw.castShadow = true;
  balanceWheel.add(screw);
}
addPart(balanceWheel, 'balance_wheel');

const hairspring = makeSpiralTube(0.45, 3.15, 7, 0.025, bluedMat);
hairspring.name = 'hairspring';
hairspring.position.set(balanceAxis.x, 5.95, balanceAxis.y);
addPart(hairspring, 'hairspring');

const stud = new THREE.Mesh(
  new THREE.CylinderGeometry(0.16, 0.16, 0.36, 12),
  steelMat
);
stud.name = 'stud';
stud.position.set(balanceAxis.x + 3.05, 5.95, balanceAxis.y);
stud.castShadow = true;
addPart(stud, 'stud');

/* -------------------------------------------------------------------------------------------------
   Motion works and hands
------------------------------------------------------------------------------------------------- */

const cannonPinion = makeGearMesh(
  'cannon_pinion',
  12,
  MODULE,
  0.55,
  brassMat,
  0
);
placeOnAxis(cannonPinion, cannonAxis, 2.4);
addPart(cannonPinion, 'cannon_pinion');

const minuteWheel = makeGearMesh(
  'minute_wheel',
  36,
  MODULE,
  0.45,
  brassMat,
  5
);
placeOnAxis(minuteWheel, minuteAxis, 2.4);
addPart(minuteWheel, 'minute_wheel');

const minutePinion = makeGearMesh(
  'minute_pinion',
  10,
  MODULE,
  0.45,
  brassMat,
  0
);
placeOnAxis(minutePinion, minuteAxis, 3.1);
addPart(minutePinion, 'minute_pinion');

const hourWheel = makeGearMesh(
  'hour_wheel',
  40,
  MODULE,
  0.45,
  brassMat,
  5
);
placeOnAxis(hourWheel, hourAxis, 3.1);
addPart(hourWheel, 'hour_wheel');

const hourHand = makeHandMesh('hour_hand', 3.6, 0.7, handMat);
placeOnAxis(hourHand, AXIS.center, 6.82);
addPart(hourHand, 'hour_hand');

const minuteHand = makeHandMesh('minute_hand', 4.8, 0.5, handMat);
placeOnAxis(minuteHand, AXIS.center, 6.88);
addPart(minuteHand, 'minute_hand');

const secondsHand = makeHandMesh('seconds_hand', 2.2, 0.32, handMat);
placeOnAxis(secondsHand, AXIS.fourth, 6.78);
addPart(secondsHand, 'seconds_hand');

/* -------------------------------------------------------------------------------------------------
   Winding mechanism
------------------------------------------------------------------------------------------------- */

const ratchetWheel = makeGearMesh(
  'ratchet_wheel',
  24,
  MODULE,
  0.35,
  bluedMat,
  0
);
ratchetWheel.position.set(AXIS.barrel.x, 5.2, AXIS.barrel.y);
addPart(ratchetWheel, 'ratchet_wheel');

const click = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.18, 0.36), steelMat);
click.name = 'click';
click.position.set(AXIS.barrel.x + 1.0, 5.2, AXIS.barrel.y + 0.7);
click.rotation.y = 0.42;
click.castShadow = true;
addPart(click, 'click');

const stem = new THREE.Mesh(
  new THREE.CylinderGeometry(0.28, 0.28, 3.2, 18),
  steelMat
);
stem.name = 'stem';
stem.rotation.z = Math.PI / 2;
stem.position.set(5.9, 1.55, -0.2);
stem.castShadow = true;
addPart(stem, 'stem');

const crown = new THREE.Mesh(
  new THREE.CylinderGeometry(1.05, 1.05, 0.9, 32),
  steelMat
);
crown.name = 'crown';
crown.rotation.z = Math.PI / 2;
crown.position.set(8.0, 1.55, -0.2);
crown.castShadow = true;
addPart(crown, 'crown');

const settingLever = new THREE.Mesh(
  new THREE.BoxGeometry(1.4, 0.18, 0.35),
  steelMat
);
settingLever.name = 'setting_lever';
settingLever.position.set(4.2, 1.85, -0.5);
settingLever.rotation.y = -0.28;
settingLever.castShadow = true;
addPart(settingLever, 'setting_lever');

/* -------------------------------------------------------------------------------------------------
   17 ruby jewels and golden chatons
------------------------------------------------------------------------------------------------- */

interface JewelDef {
  axis: THREE.Vector2;
  y: number;
}

const jewelDefs: JewelDef[] = [
  { axis: AXIS.barrel, y: 0.85 },
  { axis: AXIS.center, y: 1.05 },
  { axis: AXIS.center, y: 4.70 },
  { axis: AXIS.third, y: 1.90 },
  { axis: AXIS.third, y: 4.95 },
  { axis: AXIS.fourth, y: 2.65 },
  { axis: AXIS.fourth, y: 4.95 },
  { axis: AXIS.escape, y: 3.45 },
  { axis: AXIS.escape, y: 4.35 },
  { axis: palletAxis, y: 4.00 },
  { axis: palletAxis, y: 4.55 },
  { axis: balanceAxis, y: 5.15 },
  { axis: balanceAxis, y: 6.45 },
  { axis: cannonAxis, y: 2.40 },
  { axis: minuteAxis, y: 2.40 },
  { axis: hourAxis, y: 3.10 },
  { axis: AXIS.barrel, y: 5.20 }
];

for (let i = 0; i < jewelDefs.length; i++) {
  const def = jewelDefs[i];
  const jewel = new THREE.Mesh(
    new THREE.CylinderGeometry(0.38, 0.34, 0.2, 24),
    rubyMat
  );
  jewel.name = 'jewel_' + (i + 1);
  jewel.position.set(def.axis.x, def.y, def.axis.y);
  jewel.castShadow = true;
  addPart(jewel, jewel.name);

  const chaton = new THREE.Mesh(
    new THREE.TorusGeometry(0.55, 0.12, 8, 24),
    goldMat
  );
  chaton.name = 'chaton_' + (i + 1);
  chaton.rotation.x = -Math.PI / 2;
  chaton.position.set(def.axis.x, def.y - 0.02, def.axis.y);
  chaton.castShadow = true;
  addPart(chaton, chaton.name);
}

/* -------------------------------------------------------------------------------------------------
   Screws
------------------------------------------------------------------------------------------------- */

function addScrew(name: string, x: number, y: number, z: number): void {
  const screw = new THREE.Mesh(
    new THREE.CylinderGeometry(0.32, 0.32, 0.12, 24),
    bluedMat
  );
  screw.name = name;
  screw.position.set(x, y, z);
  screw.castShadow = true;

  const slot = new THREE.Mesh(
    new THREE.BoxGeometry(0.52, 0.035, 0.065),
    darkMat
  );
  slot.name = name + '_slot';
  slot.position.y = 0.065;
  screw.add(slot);

  addPart(screw, name);
}

addScrew('screw_1', -4.0, 4.82, 2.0);
addScrew('screw_2', 0.0, 5.08, 1.0);
addScrew('screw_3', 2.2, 5.08, -0.4);
addScrew('screw_4', balanceAxis.x + 2.3, 6.52, balanceAxis.y + 1.4);
addScrew('screw_5', -3.0, 4.62, -1.8);
addScrew('screw_6', 4.2, 3.22, -1.2);

/* -------------------------------------------------------------------------------------------------
   Labels
------------------------------------------------------------------------------------------------- */

interface LabelEntry {
  sprite: THREE.Sprite;
  target: THREE.Object3D;
  offset: THREE.Vector3;
}

const labels: LabelEntry[] = [];

function createLabelSprite(text: string): THREE.Sprite {
  const tex = canvasTexture(512, 128, (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = 'rgba(8,10,14,0.78)';
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = 'rgba(235,222,190,0.45)';
    ctx.lineWidth = 4;
    ctx.strokeRect(2, 2, w - 4, h - 4);
    ctx.font = '600 42px Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#f5e6c8';
    ctx.fillText(text, w / 2, h / 2);
  });
  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthTest: false,
    depthWrite: false
  });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(3.8, 0.95, 1);
  return sprite;
}

function addLabel(text: string, target: THREE.Object3D, offset: THREE.Vector3): void {
  const sprite = createLabelSprite(text);
  sprite.position.copy(target.position).add(offset);
  scene.add(sprite);
  labels.push({
    sprite,
    target,
    offset: offset.clone()
  });
}

addLabel('Barrel', mainspringBarrel, new THREE.Vector3(0, 1.2, 0));
addLabel('Center wheel', centerWheel, new THREE.Vector3(0, 1.2, 0));
addLabel('Third wheel', thirdWheel, new THREE.Vector3(0, 1.2, 0));
addLabel('Fourth wheel', fourthWheel, new THREE.Vector3(0, 1.2, 0));
addLabel('Escape wheel', escapeWheel, new THREE.Vector3(0, 1.2, 0));
addLabel('Pallet fork', palletFork, new THREE.Vector3(0, 1.1, 0));
addLabel('Balance', balanceWheel, new THREE.Vector3(0, 1.4, 0));
addLabel('Crown / stem', crown, new THREE.Vector3(0, 1.2, 0));
addLabel('Motion works', cannonPinion, new THREE.Vector3(0, 1.3, 0));

function updateLabels(): void {
  const wp = new THREE.Vector3();
  for (const label of labels) {
    label.target.getWorldPosition(wp);
    label.sprite.position.copy(wp).add(label.offset);
  }
}

/* -------------------------------------------------------------------------------------------------
   Simulated watch clock
------------------------------------------------------------------------------------------------- */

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

interface WatchAPI {
  parts: THREE.Object3D[];
  paused: boolean;
  reset(): void;
  step(dt: number): void;
  state(): WatchState;
  explode(f: number): void;
}

const ZERO_STATE: WatchState = {
  t: 0,
  balance: 0,
  pallet: 0,
  escape: 0,
  fourth: 0,
  third: 0,
  center: 0,
  barrel: 0,
  second: 0,
  minute: 0,
  hour: 0
};

let simTime = 0;
let zeroUntilNextStep = false;

let currentExplode = 0;
let targetExplode = 0;

const explodeButton = document.createElement('button');
explodeButton.textContent = 'Explode';
explodeButton.style.cssText =
  'position:fixed;right:20px;bottom:20px;padding:12px 18px;border-radius:10px;' +
  'border:1px solid rgba(235,222,190,0.45);background:rgba(12,14,18,0.82);' +
  'color:#f5e6c8;font:600 15px Arial,sans-serif;cursor:pointer;z-index:10;' +
  'box-shadow:0 8px 30px rgba(0,0,0,0.45);';
document.body.appendChild(explodeButton);

function applyExplode(f: number): void {
  const clamped = THREE.MathUtils.clamp(f, 0, 1);
  for (let i = 0; i < parts.length; i++) {
    const obj = parts[i];
    const base = basePositions.get(obj);
    if (!base) continue;

    const dx = base.x;
    const dz = base.z;
    const dir = new THREE.Vector3(dx, 0.35, dz);

    if (dx * dx + dz * dz < 0.01) {
      const a = i * 2.399963229728653;
      dir.set(Math.cos(a), 0.6, Math.sin(a));
    }

    dir.normalize();
    const dist = 4.2 + (i % 5) * 0.55;
    obj.position.copy(base).addScaledVector(dir, dist * clamped);
  }
}

function applyAngles(st: WatchState): void {
  mainspringBarrel.rotation.y = st.barrel;
  barrelDrum.rotation.y = st.barrel;
  mainspring.rotation.y = st.barrel;
  arbor.rotation.y = st.barrel;

  centerWheel.rotation.y = st.center;
  centerPinion.rotation.y = st.center;

  thirdWheel.rotation.y = st.third;
  thirdPinion.rotation.y = st.third;

  fourthWheel.rotation.y = st.fourth;
  fourthPinion.rotation.y = st.fourth;

  escapeWheel.rotation.y = st.escape;
  escapePinion.rotation.y = st.escape;

  palletFork.rotation.y = palletBaseAngle + st.pallet;
  balanceWheel.rotation.y = st.balance;

  const breathe = 1 + 0.045 * Math.sin(2 * Math.PI * 2.5 * st.t);
  hairspring.scale.set(breathe, 1, breathe);

  cannonPinion.rotation.y = st.minute;
  minuteWheel.rotation.y = -st.minute / 3;
  minutePinion.rotation.y = -st.minute / 3;
  hourWheel.rotation.y = st.hour;

  minuteHand.rotation.y = st.minute;
  hourHand.rotation.y = st.hour;
  secondsHand.rotation.y = st.second;

  ratchetWheel.rotation.y = st.barrel;
}

const watch: WatchAPI = {
  parts,
  paused: false,

  reset(): void {
    simTime = 0;
    zeroUntilNextStep = true;
    applyAngles(ZERO_STATE);
  },

  step(dt: number): void {
    if (Number.isFinite(dt)) simTime += dt;
    zeroUntilNextStep = false;
  },

  state(): WatchState {
    const t = simTime;
    const k = Math.floor(5 * t);
    const tau = k / 5;

    const balanceAngle = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
    const palletAngle = 0.2 * (k % 2 === 0 ? 1 : -1);
    const escapeAngle = -k * ((2 * Math.PI) / 30);

    const fourthAngle = (2 * Math.PI * tau) / 60;
    const thirdAngle = -fourthAngle * (fourthData.pinion / thirdData.teeth);
    const centerAngle = (2 * Math.PI * tau) / 3600;
    const barrelAngle = -centerAngle * (centerData.pinion / barrelData.teeth);

    return {
      t,
      balance: balanceAngle,
      pallet: palletAngle,
      escape: escapeAngle,
      fourth: fourthAngle,
      third: thirdAngle,
      center: centerAngle,
      barrel: barrelAngle,
      second: fourthAngle,
      minute: centerAngle,
      hour: centerAngle / 12
    };
  },

  explode(f: number): void {
    const v = THREE.MathUtils.clamp(f, 0, 1);
    currentExplode = v;
    targetExplode = v;
    explodeButton.textContent = v > 0.5 ? 'Assemble' : 'Explode';
    applyExplode(v);
  }
};

function toggleExplode(): void {
  targetExplode = targetExplode > 0.5 ? 0 : 1;
  explodeButton.textContent = targetExplode > 0.5 ? 'Assemble' : 'Explode';
}

explodeButton.addEventListener('click', toggleExplode);

window.addEventListener('keydown', (event: KeyboardEvent) => {
  const key = event.key.toLowerCase();
  if (key === 'e') {
    toggleExplode();
  } else if (key === 'p') {
    watch.paused = !watch.paused;
  }
});

/* -------------------------------------------------------------------------------------------------
   Resize / initial state / render loop
------------------------------------------------------------------------------------------------- */

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
}

window.addEventListener('resize', onResize);

applyExplode(0);
applyAngles(watch.state());

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;
(window as any).__ready = false;

let lastTime: number | null = null;
let firstFrame = true;

renderer.setAnimationLoop((time: number) => {
  const delta = lastTime === null ? 0 : Math.min((time - lastTime) / 1000, 1 / 30);
  lastTime = time;

  if (!watch.paused) {
    watch.step(delta);
    zeroUntilNextStep = false;
  }

  const st = zeroUntilNextStep ? ZERO_STATE : watch.state();
  applyAngles(st);

  if (Math.abs(currentExplode - targetExplode) > 0.0005) {
    const alpha = 1 - Math.exp(-7 * Math.max(delta, 0.001));
    currentExplode += (targetExplode - currentExplode) * alpha;
    if (Math.abs(currentExplode - targetExplode) < 0.001) {
      currentExplode = targetExplode;
    }
    applyExplode(currentExplode);
  }

  controls.update();
  scene.updateMatrixWorld(true);
  updateLabels();

  composer.render();

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```