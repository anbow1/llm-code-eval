```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// -----------------------------------------------------------------------------
// Basic setup
// -----------------------------------------------------------------------------

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#06070a';

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050608);
(scene as any).environmentIntensity = 1.25;

const camera = new THREE.PerspectiveCamera(
  34,
  window.innerWidth / window.innerHeight,
  4,
  180
);
camera.position.set(8, 44, 35);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(1, 1.2, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.minDistance = 18;
controls.maxDistance = 120;
controls.maxPolarAngle = Math.PI * 0.48;

const pmremGenerator = new THREE.PMREMGenerator(renderer);
const roomEnvironment = new RoomEnvironment();
const envRT = pmremGenerator.fromScene(roomEnvironment, 0.04);
scene.environment = envRT.texture;

// Studio lighting
const keyLight = new THREE.DirectionalLight(0xfff4e1, 3.2);
keyLight.position.set(24, 46, 26);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -40;
keyLight.shadow.camera.right = 40;
keyLight.shadow.camera.top = 40;
keyLight.shadow.camera.bottom = -40;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 160;
keyLight.shadow.bias = -0.00025;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbfd7ff, 1.3);
fillLight.position.set(-28, 18, -22);
scene.add(fillLight);

const rimLight = new THREE.SpotLight(0xffe8d6, 55, 160, Math.PI / 5, 0.75, 1.2);
rimLight.position.set(-22, 42, -36);
rimLight.target.position.set(0, 1, 0);
scene.add(rimLight);
scene.add(rimLight.target);

const softAmbient = new THREE.HemisphereLight(0xcfe0ff, 0x2a1c10, 0.55);
scene.add(softAmbient);

// Post-processing / mild macro depth of field
const composer = new EffectComposer(renderer);
composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
composer.setSize(window.innerWidth, window.innerHeight);

composer.addPass(new RenderPass(scene, camera));

const bokehPass = new BokehPass(scene, camera, {
  focus: 0.42,
  aperture: 0.045,
  maxblur: 0.007
});
composer.addPass(bokehPass);
composer.addPass(new OutputPass());

// -----------------------------------------------------------------------------
// Procedural textures
// -----------------------------------------------------------------------------

function makeCanvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D) => void
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  if (!ctx) {
    throw new Error('2D canvas context unavailable');
  }
  draw(ctx);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  return tex;
}

const perlageTexture = makeCanvasTexture(512, 512, (ctx) => {
  ctx.fillStyle = '#9b6f2c';
  ctx.fillRect(0, 0, 512, 512);

  const step = 66;
  for (let row = -1; row <= 9; row++) {
    for (let col = -1; col <= 9; col++) {
      const x = col * step + (row % 2 === 0 ? 0 : step * 0.5);
      const y = row * step;
      const radius = step * 1.18;

      const grad = ctx.createRadialGradient(
        x - radius * 0.28,
        y - radius * 0.28,
        radius * 0.05,
        x,
        y,
        radius
      );
      grad.addColorStop(0, 'rgba(255,232,176,0.88)');
      grad.addColorStop(0.32, 'rgba(213,170,92,0.62)');
      grad.addColorStop(0.75, 'rgba(126,86,35,0.34)');
      grad.addColorStop(1, 'rgba(72,47,19,0.08)');

      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = 'rgba(255,227,170,0.14)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(x, y, radius * 0.78, 0, Math.PI * 2);
      ctx.stroke();
    }
  }
});
perlageTexture.repeat.set(8, 8);

const genevaTexture = makeCanvasTexture(512, 512, (ctx) => {
  ctx.fillStyle = '#aeb5bd';
  ctx.fillRect(0, 0, 512, 512);

  ctx.save();
  ctx.translate(256, 256);
  ctx.rotate(-Math.PI / 4);

  for (let x = -650; x <= 650; x += 118) {
    const grad = ctx.createLinearGradient(x, 0, x + 118, 0);
    grad.addColorStop(0.0, '#7d8791');
    grad.addColorStop(0.18, '#eef2f7');
    grad.addColorStop(0.46, '#b6bec7');
    grad.addColorStop(0.76, '#858f99');
    grad.addColorStop(1.0, '#606a74');

    ctx.fillStyle = grad;
    ctx.fillRect(x, -700, 118, 1400);

    ctx.strokeStyle = 'rgba(255,255,255,0.20)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(x + 8, -700);
    ctx.lineTo(x + 8, 700);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(40,48,58,0.20)';
    ctx.beginPath();
    ctx.moveTo(x + 110, -700);
    ctx.lineTo(x + 110, 700);
    ctx.stroke();
  }
  ctx.restore();
});
genevaTexture.repeat.set(0.22, 0.22);

function makeEngravingTexture(text: string): THREE.CanvasTexture {
  const tex = makeCanvasTexture(1024, 160, (ctx) => {
    ctx.clearRect(0, 0, 1024, 160);
    ctx.fillStyle = 'rgba(255,255,255,0)';
    ctx.fillRect(0, 0, 1024, 160);

    ctx.font = 'bold 58px Arial, Helvetica, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    ctx.fillStyle = 'rgba(0,0,0,0.55)';
    ctx.fillText(text, 514, 84);
    ctx.fillStyle = 'rgba(230,235,240,0.90)';
    ctx.fillText(text, 510, 80);

    ctx.strokeStyle = 'rgba(255,255,255,0.20)';
    ctx.lineWidth = 1;
    ctx.strokeText(text, 510, 80);
  });
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  return tex;
}

// -----------------------------------------------------------------------------
// Materials
// -----------------------------------------------------------------------------

const bluedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0x173a88,
  metalness: 0.96,
  roughness: 0.18,
  clearcoat: 0.45,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.7
});

const polishedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0xd8dde4,
  metalness: 1.0,
  roughness: 0.15,
  clearcoat: 0.35,
  clearcoatRoughness: 0.10,
  envMapIntensity: 1.55
});

const satinSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0xaeb6c0,
  metalness: 0.96,
  roughness: 0.30,
  clearcoat: 0.15,
  clearcoatRoughness: 0.20,
  envMapIntensity: 1.35
});

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xd2a33f,
  metalness: 0.93,
  roughness: 0.25,
  clearcoat: 0.25,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.35
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xe3bb54,
  metalness: 0.96,
  roughness: 0.18,
  clearcoat: 0.30,
  clearcoatRoughness: 0.10,
  envMapIntensity: 1.5
});

const plateMat = new THREE.MeshPhysicalMaterial({
  map: perlageTexture,
  color: 0xffffff,
  metalness: 0.86,
  roughness: 0.32,
  clearcoat: 0.18,
  clearcoatRoughness: 0.32,
  envMapIntensity: 1.18
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  map: genevaTexture,
  color: 0xffffff,
  metalness: 0.93,
  roughness: 0.23,
  clearcoat: 0.30,
  clearcoatRoughness: 0.16,
  envMapIntensity: 1.48
});

const jewelMat = new THREE.MeshPhysicalMaterial({
  color: 0xb00620,
  roughness: 0.06,
  metalness: 0.0,
  transmission: 0.25,
  thickness: 0.6,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.025,
  transparent: true,
  opacity: 0.88,
  envMapIntensity: 2.0
});

const mainspringMat = new THREE.MeshPhysicalMaterial({
  color: 0x1e4b9d,
  metalness: 0.97,
  roughness: 0.16,
  clearcoat: 0.40,
  clearcoatRoughness: 0.10,
  envMapIntensity: 1.75
});

const darkMat = new THREE.MeshPhysicalMaterial({
  color: 0x0b0e13,
  metalness: 0.65,
  roughness: 0.42,
  envMapIntensity: 0.7
});

// -----------------------------------------------------------------------------
// Geometry helper functions
// -----------------------------------------------------------------------------

interface GearSpec {
  teeth: number;
  module: number;
  thickness: number;
  spokes: number;
  phase?: number;
  hubRadius?: number;
  rimInner?: number;
}

function addArcPoints(
  target: THREE.Vector2[],
  cx: number,
  cy: number,
  radius: number,
  a0: number,
  a1: number,
  segments: number
): void {
  for (let i = 0; i <= segments; i++) {
    const a = a0 + ((a1 - a0) * i) / segments;
    target.push(new THREE.Vector2(cx + Math.cos(a) * radius, cy + Math.sin(a) * radius));
  }
}

function makeAnnularSectorHole(
  rInner: number,
  rOuter: number,
  a0: number,
  a1: number,
  segments: number
): THREE.Path {
  const path = new THREE.Path();
  const outerPoints: THREE.Vector2[] = [];
  addArcPoints(outerPoints, 0, 0, rOuter, a1, a0, segments);

  const innerPoints: THREE.Vector2[] = [];
  addArcPoints(innerPoints, 0, 0, rInner, a0, a1, segments);

  path.moveTo(outerPoints[0].x, outerPoints[0].y);
  for (let i = 1; i < outerPoints.length; i++) {
    path.lineTo(outerPoints[i].x, outerPoints[i].y);
  }
  for (let i = 0; i < innerPoints.length; i++) {
    path.lineTo(innerPoints[i].x, innerPoints[i].y);
  }
  path.closePath();
  return path;
}

function makeGearGeometry(spec: GearSpec): THREE.ExtrudeGeometry {
  const {
    teeth,
    module,
    thickness,
    spokes,
    phase = 0,
    hubRadius,
    rimInner
  } = spec;

  const pitchRadius = (module * teeth) / 2;
  const rootRadius = pitchRadius - module * 0.56;
  const tipRadius = pitchRadius + module * 0.44;
  const midRadius = pitchRadius - module * 0.02;

  const shape = new THREE.Shape();
  const step = (Math.PI * 2) / teeth;
  const points: THREE.Vector2[] = [];

  for (let i = 0; i < teeth; i++) {
    const center = i * step;
    const angles: Array<[number, number]> = [
      [center - 0.30 * step, rootRadius],
      [center - 0.145 * step, midRadius],
      [center - 0.09 * step, tipRadius],
      [center + 0.09 * step, tipRadius],
      [center + 0.145 * step, midRadius],
      [center + 0.30 * step, rootRadius]
    ];
    for (const [a, r] of angles) {
      points.push(new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r));
    }
  }

  if (points.length === 0) {
    throw new Error('Gear has no points');
  }
  shape.moveTo(points[0].x, points[0].y);
  for (let i = 1; i < points.length; i++) {
    shape.lineTo(points[i].x, points[i].y);
  }
  shape.closePath();

  const hub = hubRadius ?? Math.max(0.18, pitchRadius * 0.15);
  const innerRim = rimInner ?? Math.max(hub + module * 1.2, rootRadius - module * 2.4);

  if (spokes > 0 && innerRim > hub + 0.08) {
    const sectorAngle = (Math.PI * 2) / spokes;
    const spokeHalfWidth = Math.min(0.50, Math.max(0.22, sectorAngle * 0.13));
    const holeSegments = Math.max(4, Math.floor(10 + teeth / 12));

    for (let s = 0; s < spokes; s++) {
      const a0 = s * sectorAngle + spokeHalfWidth;
      const a1 = (s + 1) * sectorAngle - spokeHalfWidth;
      if (a1 > a0 + 0.05) {
        shape.holes.push(makeAnnularSectorHole(hub, innerRim, a0, a1, holeSegments));
      }
    }
  }

  const geom = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    steps: 1,
    bevelEnabled: true,
    bevelThickness: Math.min(0.025, thickness * 0.10),
    bevelSize: Math.min(0.018, module * 0.25),
    bevelSegments: 2,
    curveSegments: 8
  });

  geom.rotateX(-Math.PI / 2);
  geom.translate(0, -thickness / 2, 0);

  if (phase !== 0) {
    geom.rotateY(-phase);
  }

  geom.computeVertexNormals();
  return geom;
}

function makeSolidCylinder(
  radius: number,
  height: number,
  material: THREE.Material,
  name: string,
  segments = 48
): THREE.Mesh {
  const geom = new THREE.CylinderGeometry(radius, radius, height, segments, 1, false);
  const mesh = new THREE.Mesh(geom, material);
  mesh.name = name;
  return mesh;
}

function makeRoundedRectShape(width: number, height: number, radius: number): THREE.Shape {
  const r = Math.min(radius, Math.min(width, height) * 0.5);
  const w = width;
  const h = height;
  const x = -w / 2;
  const y = -h / 2;

  const shape = new THREE.Shape();
  shape.moveTo(x + r, y);
  shape.lineTo(x + w - r, y);
  shape.quadraticCurveTo(x + w, y, x + w, y + r);
  shape.lineTo(x + w, y + h - r);
  shape.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  shape.lineTo(x + r, y + h);
  shape.quadraticCurveTo(x, y + h, x, y + h - r);
  shape.lineTo(x, y + r);
  shape.quadraticCurveTo(x, y, x + r, y);
  shape.closePath();
  return shape;
}

function makeBridgeBar(
  name: string,
  x0: number,
  z0: number,
  x1: number,
  z1: number,
  width: number,
  thickness: number,
  y: number,
  material: THREE.Material
): THREE.Mesh {
  const dx = x1 - x0;
  const dz = z1 - z0;
  const length = Math.hypot(dx, dz);
  const shape = makeRoundedRectShape(length + width, width, width * 0.5);

  const geom = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    steps: 1,
    bevelEnabled: true,
    bevelThickness: 0.035,
    bevelSize: 0.035,
    bevelSegments: 3,
    curveSegments: 10
  });

  geom.rotateX(-Math.PI / 2);
  geom.translate(0, -thickness / 2, 0);

  const mesh = new THREE.Mesh(geom, material);
  mesh.name = name;
  mesh.position.set((x0 + x1) / 2, y, (z0 + z1) / 2);
  // Local +X must point along (x1-x0, z1-z0); positive Y rotation maps +X to -Z.
  mesh.rotation.y = -Math.atan2(dz, dx);
  return mesh;
}

function makeRibbonSpiral(
  innerRadius: number,
  outerRadius: number,
  turns: number,
  stripHeight: number,
  stripThickness: number,
  material: THREE.Material,
  name: string,
  startAngle = 0
): THREE.Mesh {
  const samples = Math.max(180, Math.floor(turns * 72));
  const positions: number[] = [];
  const indices: number[] = [];

  const totalAngle = turns * Math.PI * 2;

  for (let i = 0; i <= samples; i++) {
    const u = i / samples;
    const angle = startAngle + totalAngle * u;
    const radius = innerRadius + (outerRadius - innerRadius) * u;

    const radialX = Math.cos(angle);
    const radialZ = Math.sin(angle);

    const inner = radius - stripThickness * 0.5;
    const outer = radius + stripThickness * 0.5;
    const yLow = -stripHeight * 0.5;
    const yHigh = stripHeight * 0.5;

    // 8 vertices around a rectangular strip cross-section:
    // 0 inner-low, 1 outer-low, 2 outer-high, 3 inner-high
    // duplicated for top/bottom surfaces? A closed 4-corner cross-section suffices for a ribbon.
    // Order: bottom-inner, bottom-outer, top-outer, top-inner
    positions.push(
      radialX * inner, yLow, radialZ * inner,
      radialX * outer, yLow, radialZ * outer,
      radialX * outer, yHigh, radialZ * outer,
      radialX * inner, yHigh, radialZ * inner
    );
  }

  for (let i = 0; i < samples; i++) {
    const a = i * 4;
    const b = (i + 1) * 4;

    // outer side
    indices.push(a + 1, b + 1, b + 2, a + 1, b + 2, a + 2);
    // inner side
    indices.push(a + 0, b + 3, b + 0, a + 0, a + 3, b + 3);
    // top
    indices.push(a + 3, b + 2, b + 3, a + 3, a + 2, b + 2);
    // bottom
    indices.push(a + 0, b + 1, b + 0, a + 0, a + 1, b + 1);
  }

  // End caps
  const first = 0;
  const last = samples * 4;

  indices.push(first + 0, first + 1, first + 2, first + 0, first + 2, first + 3);
  indices.push(last + 0, last + 2, last + 1, last + 0, last + 3, last + 2);

  const geom = new THREE.BufferGeometry();
  geom.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geom.setIndex(indices);
  geom.computeVertexNormals();

  const mesh = new THREE.Mesh(geom, material);
  mesh.name = name;
  return mesh;
}

// -----------------------------------------------------------------------------
// Movement data / layout
// -----------------------------------------------------------------------------

const MODULE = 0.1;

const WHEEL_DATA = {
  barrel: { teeth: 72, pinion: 0, radius: (72 * MODULE) / 2, pinionRadius: 0 },
  center: { teeth: 80, pinion: 12, radius: (80 * MODULE) / 2, pinionRadius: (12 * MODULE) / 2 },
  third: { teeth: 75, pinion: 10, radius: (75 * MODULE) / 2, pinionRadius: (10 * MODULE) / 2 },
  fourth: { teeth: 80, pinion: 10, radius: (80 * MODULE) / 2, pinionRadius: (10 * MODULE) / 2 },
  escape: { teeth: 15, pinion: 8, radius: (15 * MODULE) / 2, pinionRadius: (8 * MODULE) / 2 }
};

// Axis positions in the x-z plane (mm)
const POS = {
  barrel: new THREE.Vector2(-4.2, 0),
  center: new THREE.Vector2(0, 0),
  third: new THREE.Vector2(0, 4.5),
  fourth: new THREE.Vector2(4.25, 4.5),
  escape: new THREE.Vector2(8.65, 4.5),
  balance: new THREE.Vector2(8.65, 0),
  pallet: new THREE.Vector2(8.65, 2.28)
};

// Motion works geometry, with a shared centre distance D = 1.92 mm.
const MOTION = {
  cannonTeeth: 12,
  cannonModule: 0.08,
  minuteWheelTeeth: 36,
  minuteWheelModule: 0.08,
  minutePinionLeaves: 10,
  hourWheelTeeth: 40
};
const motionD = (MOTION.cannonModule * (MOTION.cannonTeeth + MOTION.minuteWheelTeeth)) / 2; // 1.92 mm
const minutePinionModule = (motionD * 2) / (MOTION.minutePinionLeaves + MOTION.hourWheelTeeth);
const minutePinionRadius = (minutePinionModule * MOTION.minutePinionLeaves) / 2;
const hourWheelRadius = (minutePinionModule * MOTION.hourWheelTeeth) / 2;
const minuteWheelRadius = (MOTION.minuteWheelModule * MOTION.minuteWheelTeeth) / 2;
const cannonPinionRadius = (MOTION.cannonModule * MOTION.cannonTeeth) / 2;
const minuteAxis = new THREE.Vector2(0, -motionD);

// -----------------------------------------------------------------------------
// Parts registry
// -----------------------------------------------------------------------------

const parts: THREE.Object3D[] = [];
const partNameSet = new Set<string>();

function registerPart(obj: THREE.Object3D, name: string): THREE.Object3D {
  if (!name) {
    throw new Error('Part name must be non-empty');
  }
  if (partNameSet.has(name)) {
    throw new Error(`Duplicate part name: ${name}`);
  }
  partNameSet.add(name);
  obj.name = name;
  parts.push(obj);
  scene.add(obj);
  return obj;
}

function setShadows(obj: THREE.Object3D): void {
  obj.traverse((child) => {
    if ((child as THREE.Mesh).isMesh) {
      child.castShadow = true;
      child.receiveShadow = true;
    }
  });
}

// -----------------------------------------------------------------------------
// Main plate
// -----------------------------------------------------------------------------

const plateGeom = new THREE.CylinderGeometry(18.2, 18.2, 1.25, 96, 1, false);
const mainPlate = new THREE.Mesh(plateGeom, plateMat);
mainPlate.name = 'main_plate';
mainPlate.position.set(0, -0.625, 0);
mainPlate.receiveShadow = true;
mainPlate.castShadow = true;
registerPart(mainPlate, 'main_plate');

// A small raised plate rim / chapter edge for realism
const plateRimGeom = new THREE.TorusGeometry(17.65, 0.18, 10, 96);
plateRimGeom.rotateX(Math.PI / 2);
const plateRim = new THREE.Mesh(plateRimGeom, satinSteelMat);
plateRim.name = 'plate_rim';
plateRim.position.set(0, 0.03, 0);
registerPart(plateRim, 'plate_rim');

// -----------------------------------------------------------------------------
// Barrel, mainspring, arbor, ratchet, click
// -----------------------------------------------------------------------------

const barrelGearGeom = makeGearGeometry({
  teeth: WHEEL_DATA.barrel.teeth,
  module: MODULE,
  thickness: 0.32,
  spokes: 5,
  phase: 0 // tooth centred toward centre wheel (+X)
});
const mainspringBarrel = new THREE.Mesh(barrelGearGeom, brassMat);
mainspringBarrel.position.set(POS.barrel.x, 0.52, POS.barrel.y);
mainspringBarrel.userData = { ...WHEEL_DATA.barrel };
registerPart(mainspringBarrel, 'mainspring_barrel');

const barrelDrumGeom = new THREE.CylinderGeometry(3.36, 3.36, 0.72, 72, 1, true);
const barrelDrum = new THREE.Mesh(barrelDrumGeom, brassMat);
barrelDrum.material = new THREE.MeshPhysicalMaterial({
  color: 0xcc9b3d,
  metalness: 0.94,
  roughness: 0.24,
  side: THREE.DoubleSide,
  clearcoat: 0.25,
  envMapIntensity: 1.35
});
barrelDrum.position.set(POS.barrel.x, 0.90, POS.barrel.y);
registerPart(barrelDrum, 'barrel_drum');

const barrelFloorGeom = new THREE.CylinderGeometry(3.34, 3.34, 0.10, 72);
const barrelFloor = new THREE.Mesh(barrelFloorGeom, brassMat);
barrelFloor.position.set(POS.barrel.x, 0.56, POS.barrel.y);
registerPart(barrelFloor, 'barrel_floor');

const mainspring = makeRibbonSpiral(
  1.05,
  3.22,
  5.6,
  0.36,
  0.035,
  mainspringMat,
  'mainspring',
  0
);
mainspring.position.set(POS.barrel.x, 0.94, POS.barrel.y);
registerPart(mainspring, 'mainspring');

const arbor = makeSolidCylinder(0.26, 1.55, polishedSteelMat, 'arbor', 32);
arbor.position.set(POS.barrel.x, 0.95, POS.barrel.y);
registerPart(arbor, 'arbor');

const ratchetGeom = makeGearGeometry({
  teeth: 36,
  module: 0.115,
  thickness: 0.24,
  spokes: 0,
  phase: Math.PI / 36
});
const ratchetWheel = new THREE.Mesh(ratchetGeom, polishedSteelMat);
ratchetWheel.position.set(POS.barrel.x, 1.56, POS.barrel.y);
registerPart(ratchetWheel, 'ratchet_wheel');

// Click: a small pawl near the ratchet wheel
const clickShape = new THREE.Shape();
clickShape.moveTo(-0.45, -1.15);
clickShape.lineTo(0.48, -0.80);
clickShape.lineTo(0.62, 0.02);
clickShape.lineTo(0.18, 0.78);
clickShape.lineTo(-0.32, 0.35);
clickShape.lineTo(-0.58, -0.48);
clickShape.closePath();
const clickGeom = new THREE.ExtrudeGeometry(clickShape, {
  depth: 0.26,
  bevelEnabled: true,
  bevelThickness: 0.025,
  bevelSize: 0.02,
  bevelSegments: 2
});
clickGeom.rotateX(-Math.PI / 2);
clickGeom.translate(0, -0.13, 0);
const click = new THREE.Mesh(clickGeom, polishedSteelMat);
click.position.set(POS.barrel.x - 2.22, 1.60, POS.barrel.y - 2.35);
click.rotation.y = -0.52;
registerPart(click, 'click');

// -----------------------------------------------------------------------------
// Train wheel positions and phases
// -----------------------------------------------------------------------------

function axisDirection(a: THREE.Vector2, b: THREE.Vector2): number {
  return Math.atan2(b.y - a.y, b.x - a.x);
}

const dirBarrelToCenter = axisDirection(POS.barrel, POS.center);
const dirCenterToThird = axisDirection(POS.center, POS.third);
const dirThirdToFourth = axisDirection(POS.third, POS.fourth);
const dirFourthToEscape = axisDirection(POS.fourth, POS.escape);

const stepCenterPinion = (Math.PI * 2) / WHEEL_DATA.center.pinion;
const stepThirdPinion = (Math.PI * 2) / WHEEL_DATA.third.pinion;
const stepFourthPinion = (Math.PI * 2) / WHEEL_DATA.fourth.pinion;
const stepEscapePinion = (Math.PI * 2) / WHEEL_DATA.escape.pinion;

// Barrel wheel -> centre pinion
const centerPinionPhase = dirBarrelToCenter + Math.PI - 0.5 * stepCenterPinion;
// Centre wheel -> third pinion
const centerWheelPhase = dirCenterToThird;
const thirdPinionPhase = dirCenterToThird + Math.PI - 0.5 * stepThirdPinion;
// Third wheel -> fourth pinion
const thirdWheelPhase = dirThirdToFourth;
const fourthPinionPhase = dirThirdToFourth + Math.PI - 0.5 * stepFourthPinion;
// Fourth wheel -> escape pinion
const fourthWheelPhase = dirFourthToEscape;
const escapePinionPhase = dirFourthToEscape + Math.PI - 0.5 * stepEscapePinion;

// -----------------------------------------------------------------------------
// Center wheel, pinion, arbor
// -----------------------------------------------------------------------------

const centerWheelGeom = makeGearGeometry({
  teeth: WHEEL_DATA.center.teeth,
  module: MODULE,
  thickness: 0.27,
  spokes: 5,
  phase: centerWheelPhase
});
const centerWheel = new THREE.Mesh(centerWheelGeom, polishedSteelMat);
centerWheel.position.set(POS.center.x, 1.55, POS.center.y);
centerWheel.userData = { ...WHEEL_DATA.center };
registerPart(centerWheel, 'center_wheel');

const centerPinionGeom = makeGearGeometry({
  teeth: WHEEL_DATA.center.pinion,
  module: MODULE,
  thickness: 0.44,
  spokes: 0,
  phase: centerPinionPhase,
  hubRadius: 0.20,
  rimInner: 0.42
});
const centerPinion = new THREE.Mesh(centerPinionGeom, satinSteelMat);
centerPinion.position.set(POS.center.x, 0.52, POS.center.y);
centerPinion.userData = { teeth: WHEEL_DATA.center.pinion, pinion: 0, radius: WHEEL_DATA.center.pinionRadius, pinionRadius: 0 };
registerPart(centerPinion, 'center_pinion');

const centerArbor = makeSolidCylinder(0.16, 1.16, polishedSteelMat, 'center_arbor', 24);
centerArbor.position.set(POS.center.x, 1.02, POS.center.y);
registerPart(centerArbor, 'center_arbor');

// -----------------------------------------------------------------------------
// Third wheel, pinion, arbor
// -----------------------------------------------------------------------------

const thirdWheelGeom = makeGearGeometry({
  teeth: WHEEL_DATA.third.teeth,
  module: MODULE,
  thickness: 0.25,
  spokes: 5,
  phase: thirdWheelPhase
});
const thirdWheel = new THREE.Mesh(thirdWheelGeom, polishedSteelMat);
thirdWheel.position.set(POS.third.x, 0.95, POS.third.y);
thirdWheel.userData = { ...WHEEL_DATA.third };
registerPart(thirdWheel, 'third_wheel');

const thirdPinionGeom = makeGearGeometry({
  teeth: WHEEL_DATA.third.pinion,
  module: MODULE,
  thickness: 0.40,
  spokes: 0,
  phase: thirdPinionPhase,
  hubRadius: 0.18,
  rimInner: 0.36
});
const thirdPinion = new THREE.Mesh(thirdPinionGeom, satinSteelMat);
thirdPinion.position.set(POS.third.x, 1.55, POS.third.y);
thirdPinion.userData = { teeth: WHEEL_DATA.third.pinion, pinion: 0, radius: WHEEL_DATA.third.pinionRadius, pinionRadius: 0 };
registerPart(thirdPinion, 'third_pinion');

const thirdArbor = makeSolidCylinder(0.14, 1.05, polishedSteelMat, 'third_arbor', 24);
thirdArbor.position.set(POS.third.x, 1.26, POS.third.y);
registerPart(thirdArbor, 'third_arbor');

// -----------------------------------------------------------------------------
// Fourth wheel, pinion, arbor
// -----------------------------------------------------------------------------

const fourthWheelGeom = makeGearGeometry({
  teeth: WHEEL_DATA.fourth.teeth,
  module: MODULE,
  thickness: 0.27,
  spokes: 5,
  phase: fourthWheelPhase
});
const fourthWheel = new THREE.Mesh(fourthWheelGeom, polishedSteelMat);
fourthWheel.position.set(POS.fourth.x, 1.55, POS.fourth.y);
fourthWheel.userData = { ...WHEEL_DATA.fourth };
registerPart(fourthWheel, 'fourth_wheel');

const fourthPinionGeom = makeGearGeometry({
  teeth: WHEEL_DATA.fourth.pinion,
  module: MODULE,
  thickness: 0.40,
  spokes: 0,
  phase: fourthPinionPhase,
  hubRadius: 0.18,
  rimInner: 0.36
});
const fourthPinion = new THREE.Mesh(fourthPinionGeom, satinSteelMat);
fourthPinion.position.set(POS.fourth.x, 0.95, POS.fourth.y);
fourthPinion.userData = { teeth: WHEEL_DATA.fourth.pinion, pinion: 0, radius: WHEEL_DATA.fourth.pinionRadius, pinionRadius: 0 };
registerPart(fourthPinion, 'fourth_pinion');

const fourthArbor = makeSolidCylinder(0.14, 1.08, polishedSteelMat, 'fourth_arbor', 24);
fourthArbor.position.set(POS.fourth.x, 1.26, POS.fourth.y);
registerPart(fourthArbor, 'fourth_arbor');

// -----------------------------------------------------------------------------
// Escape wheel, pinion, arbor
// -----------------------------------------------------------------------------

const escapeWheelGeom = makeGearGeometry({
  teeth: WHEEL_DATA.escape.teeth,
  module: MODULE,
  thickness: 0.22,
  spokes: 4,
  phase: 0.12,
  hubRadius: 0.12,
  rimInner: 0.48
});
const escapeWheel = new THREE.Mesh(escapeWheelGeom, polishedSteelMat);
escapeWheel.position.set(POS.escape.x, 1.04, POS.escape.y);
escapeWheel.userData = { ...WHEEL_DATA.escape };
registerPart(escapeWheel, 'escape_wheel');

const escapePinionGeom = makeGearGeometry({
  teeth: WHEEL_DATA.escape.pinion,
  module: MODULE,
  thickness: 0.34,
  spokes: 0,
  phase: escapePinionPhase,
  hubRadius: 0.14,
  rimInner: 0.27
});
const escapePinion = new THREE.Mesh(escapePinionGeom, satinSteelMat);
escapePinion.position.set(POS.escape.x, 1.55, POS.escape.y);
escapePinion.userData = { teeth: WHEEL_DATA.escape.pinion, pinion: 0, radius: WHEEL_DATA.escape.pinionRadius, pinionRadius: 0 };
registerPart(escapePinion, 'escape_pinion');

const escapeArbor = makeSolidCylinder(0.11, 0.92, polishedSteelMat, 'escape_arbor', 24);
escapeArbor.position.set(POS.escape.x, 1.26, POS.escape.y);
registerPart(escapeArbor, 'escape_arbor');

// -----------------------------------------------------------------------------
// Pallet fork
// -----------------------------------------------------------------------------

// Build a simplified Swiss lever pallet fork in the local x-z plane.
// +Y in the Shape becomes -Z after rotateX(-PI/2).
// Pivot at origin. The long fork horn points toward -Z (balance), pallets toward +Z (escape).
const palletShape = new THREE.Shape();
palletShape.moveTo(-0.13, 0.62);        // toward balance horn root
palletShape.lineTo(-0.36, 2.18);        // left horn tip
palletShape.lineTo(-0.18, 2.30);
palletShape.lineTo(0.0, 2.06);          // fork mouth centre
palletShape.lineTo(0.18, 2.30);
palletShape.lineTo(0.36, 2.18);
palletShape.lineTo(0.13, 0.62);
palletShape.lineTo(0.42, -0.12);
palletShape.lineTo(0.92, -1.18);
palletShape.lineTo(0.74, -1.52);
palletShape.lineTo(0.27, -0.95);
palletShape.lineTo(0.0, -0.72);
palletShape.lineTo(-0.27, -0.95);
palletShape.lineTo(-0.74, -1.52);
palletShape.lineTo(-0.92, -1.18);
palletShape.lineTo(-0.42, -0.12);
palletShape.closePath();

const palletGeom = new THREE.ExtrudeGeometry(palletShape, {
  depth: 0.22,
  bevelEnabled: true,
  bevelThickness: 0.025,
  bevelSize: 0.018,
  bevelSegments: 2
});
palletGeom.rotateX(-Math.PI / 2);
palletGeom.translate(0, -0.11, 0);

const palletFork = new THREE.Mesh(palletGeom, polishedSteelMat);
palletFork.position.set(POS.pallet.x, 1.05, POS.pallet.y);
registerPart(palletFork, 'pallet_fork');

// Small red pallet stones attached to the pallet fork arms
const palletStone1Geom = new THREE.BoxGeometry(0.16, 0.12, 0.22);
const palletStone1 = new THREE.Mesh(palletStone1Geom, jewelMat);
palletStone1.name = 'pallet_stone_1';
palletStone1.position.set(0.82, 0.0, 1.20);
palletStone1.rotation.y = 0.40;
palletFork.add(palletStone1);

const palletStone2 = new THREE.Mesh(palletStone1Geom.clone(), jewelMat);
palletStone2.name = 'pallet_stone_2';
palletStone2.position.set(-0.82, 0.0, 1.20);
palletStone2.rotation.y = -0.40;
palletFork.add(palletStone2);

// -----------------------------------------------------------------------------
// Balance wheel, staff, impulse jewel, hairspring
// -----------------------------------------------------------------------------

const balanceShape = new THREE.Shape();
const balanceOuter = 3.15;
const balanceHoleOuter = 2.64;
const balanceHoleInner = 0.68;
const balanceHoleCount = 3;

balanceShape.moveTo(balanceOuter, 0);
balanceShape.absarc(0, 0, balanceOuter, 0, Math.PI * 2, false);

for (let s = 0; s < balanceHoleCount; s++) {
  const sector = (Math.PI * 2) / balanceHoleCount;
  const a0 = s * sector + 0.38;
  const a1 = (s + 1) * sector - 0.38;
  if (a1 > a0 + 0.05) {
    balanceShape.holes.push(
      makeAnnularSectorHole(balanceHoleInner, balanceHoleOuter, a0, a1, 18)
    );
  }
}

const balanceGeom = new THREE.ExtrudeGeometry(balanceShape, {
  depth: 0.34,
  bevelEnabled: true,
  bevelThickness: 0.035,
  bevelSize: 0.03,
  bevelSegments: 3,
  curveSegments: 18
});
balanceGeom.rotateX(-Math.PI / 2);
balanceGeom.translate(0, -0.17, 0);

const balanceWheel = new THREE.Mesh(balanceGeom, polishedSteelMat);
balanceWheel.position.set(POS.balance.x, 2.52, POS.balance.y);
registerPart(balanceWheel, 'balance_wheel');

// Balance rim screws
for (let i = 0; i < 12; i++) {
  const a = (i / 12) * Math.PI * 2;
  const screwGeom = new THREE.CylinderGeometry(0.105, 0.105, 0.16, 12);
  const screw = new THREE.Mesh(screwGeom, goldMat);
  screw.name = `balance_screw_${i + 1}`;
  screw.position.set(Math.cos(a) * 3.02, 0.02, Math.sin(a) * 3.02);
  screw.rotation.z = Math.PI / 2;
  screw.rotation.y = a;
  balanceWheel.add(screw);
}

const balanceStaff = makeSolidCylinder(0.16, 2.15, polishedSteelMat, 'balance_staff', 24);
balanceStaff.position.set(POS.balance.x, 1.90, POS.balance.y);
registerPart(balanceStaff, 'balance_staff');

const impulseJewelGeom = new THREE.CylinderGeometry(0.10, 0.10, 0.16, 16);
const impulseJewel = new THREE.Mesh(impulseJewelGeom, jewelMat);
impulseJewel.name = 'impulse_jewel';
impulseJewel.position.set(0.44, -0.86, 0.0);
balanceStaff.add(impulseJewel);

const hairspring = makeRibbonSpiral(
  0.42,
  2.62,
  7.0,
  0.10,
  0.016,
  mainspringMat,
  'hairspring',
  0
);
hairspring.position.set(POS.balance.x, 3.05, POS.balance.y);
registerPart(hairspring, 'hairspring');

// Stud on the balance cock, attached at the outer hairspring end (+X)
const studGeom = new THREE.CylinderGeometry(0.12, 0.16, 0.42, 18);
const stud = new THREE.Mesh(studGeom, bluedSteelMat);
stud.position.set(POS.balance.x + 2.58, 3.25, POS.balance.y);
registerPart(stud, 'stud');

// -----------------------------------------------------------------------------
// Motion works
// -----------------------------------------------------------------------------

const dirCenterToMinute = axisDirection(POS.center, minuteAxis);
const stepCannon = (Math.PI * 2) / MOTION.cannonTeeth;
const stepMinuteWheel = (Math.PI * 2) / MOTION.minuteWheelTeeth;
const stepMinutePinion = (Math.PI * 2) / MOTION.minutePinionLeaves;
const stepHourWheel = (Math.PI * 2) / MOTION.hourWheelTeeth;

const cannonPhase = dirCenterToMinute;
const minuteWheelPhase = dirCenterToMinute + Math.PI - 0.5 * stepMinuteWheel;
const minutePinionPhase = dirCenterToMinute + Math.PI; // tooth toward hour wheel (at centre)
const hourWheelPhase = dirCenterToMinute - 0.5 * stepHourWheel; // gap toward minute wheel

const cannonPinion = new THREE.Mesh(
  makeGearGeometry({
    teeth: MOTION.cannonTeeth,
    module: MOTION.cannonModule,
    thickness: 0.30,
    spokes: 0,
    phase: cannonPhase,
    hubRadius: 0.18,
    rimInner: 0.38
  }),
  polishedSteelMat
);
cannonPinion.position.set(POS.center.x, 2.10, POS.center.y);
registerPart(cannonPinion, 'cannon_pinion');

const minuteWheel = new THREE.Mesh(
  makeGearGeometry({
    teeth: MOTION.minuteWheelTeeth,
    module: MOTION.minuteWheelModule,
    thickness: 0.22,
    spokes: 5,
    phase: minuteWheelPhase,
    hubRadius: 0.22,
    rimInner: 1.02
  }),
  brassMat
);
minuteWheel.position.set(minuteAxis.x, 2.10, minuteAxis.y);
registerPart(minuteWheel, 'minute_wheel');

const minutePinion = new THREE.Mesh(
  makeGearGeometry({
    teeth: MOTION.minutePinionLeaves,
    module: minutePinionModule,
    thickness: 0.32,
    spokes: 0,
    phase: minutePinionPhase,
    hubRadius: 0.13,
    rimInner: 0.28
  }),
  satinSteelMat
);
minutePinion.position.set(minuteAxis.x, 2.48, minuteAxis.y);
registerPart(minutePinion, 'minute_pinion');

const hourWheel = new THREE.Mesh(
  makeGearGeometry({
    teeth: MOTION.hourWheelTeeth,
    module: minutePinionModule,
    thickness: 0.23,
    spokes: 5,
    phase: hourWheelPhase,
    hubRadius: 0.28,
    rimInner: 1.06
  }),
  brassMat
);
hourWheel.position.set(POS.center.x, 2.48, POS.center.y);
registerPart(hourWheel, 'hour_wheel');

// -----------------------------------------------------------------------------
// Hands
// -----------------------------------------------------------------------------

function makeHandGeometry(length: number, width: number, tail: number, thickness: number): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  shape.moveTo(-tail, -width * 0.42);
  shape.lineTo(0.0, -width * 0.70);
  shape.lineTo(length * 0.88, -width * 0.18);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.88, width * 0.18);
  shape.lineTo(0.0, width * 0.70);
  shape.lineTo(-tail, width * 0.42);
  shape.lineTo(-tail * 1.15, 0);
  shape.closePath();

  const geom = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.02,
    bevelSize: 0.02,
    bevelSegments: 2
  });
  geom.rotateX(-Math.PI / 2);
  geom.translate(0, -thickness / 2, 0);
  // Shape +X maps to local +X after the rotation; hands rotate around Y.
  return geom;
}

const hourHandGeom = makeHandGeometry(5.7, 0.74, 1.2, 0.16);
const hourHand = new THREE.Mesh(hourHandGeom, bluedSteelMat);
hourHand.position.set(POS.center.x, 3.67, POS.center.y);
registerPart(hourHand, 'hour_hand');

const minuteHandGeom = makeHandGeometry(9.0, 0.58, 1.55, 0.16);
const minuteHand = new THREE.Mesh(minuteHandGeom, bluedSteelMat);
minuteHand.position.set(POS.center.x, 3.84, POS.center.y);
registerPart(minuteHand, 'minute_hand');

const secondHandGeom = makeHandGeometry(3.2, 0.32, 1.05, 0.12);
const secondHand = new THREE.Mesh(secondHandGeom, bluedSteelMat);
secondHand.position.set(POS.fourth.x, 3.42, POS.fourth.y);
registerPart(secondHand, 'second_hand');

// -----------------------------------------------------------------------------
// Bridges, cock, engraving
// -----------------------------------------------------------------------------

const barrelBridge = makeBridgeBar(
  'barrel_bridge',
  POS.barrel.x,
  POS.barrel.y,
  -10.6,
  -2.6,
  2.15,
  0.42,
  1.82,
  bridgeMat
);
registerPart(barrelBridge, 'barrel_bridge');

const trainBridge = makeBridgeBar(
  'train_bridge',
  POS.center.x,
  POS.center.y,
  POS.third.x,
  POS.third.y,
  2.15,
  0.40,
  1.95,
  bridgeMat
);
registerPart(trainBridge, 'train_bridge');

const fourthBridge = makeBridgeBar(
  'fourth_bridge',
  POS.fourth.x,
  POS.fourth.y,
  6.15,
  7.0,
  2.05,
  0.38,
  1.96,
  bridgeMat
);
registerPart(fourthBridge, 'fourth_bridge');

const palletBridge = makeBridgeBar(
  'pallet_bridge',
  POS.pallet.x,
  POS.pallet.y,
  POS.escape.x,
  POS.escape.y,
  1.55,
  0.32,
  1.62,
  bridgeMat
);
registerPart(palletBridge, 'pallet_bridge');

const balanceCock = makeBridgeBar(
  'balance_cock',
  POS.balance.x,
  POS.balance.y,
  14.4,
  0.0,
  2.55,
  0.44,
  3.66,
  bridgeMat
);
registerPart(balanceCock, 'balance_cock');

// Engraved plaque on the barrel/train bridge area
const engravingTexture = makeEngravingTexture('UNITAS 6497  17 JEWELS  SWISS MADE');
const engravingMat = new THREE.MeshPhysicalMaterial({
  map: engravingTexture,
  transparent: true,
  color: 0xffffff,
  metalness: 0.95,
  roughness: 0.20,
  clearcoat: 0.4,
  envMapIntensity: 1.5,
  depthWrite: false
});
const engravingPlaneGeom = new THREE.PlaneGeometry(11.5, 1.55);
const engravingPlane = new THREE.Mesh(engravingPlaneGeom, engravingMat);
engravingPlane.name = 'engraved_text';
engravingPlane.position.set(-4.8, 1.96, 2.55);
engravingPlane.rotation.x = -Math.PI / 2;
registerPart(engravingPlane, 'engraved_text');

// -----------------------------------------------------------------------------
// Crown, stem, setting lever
// -----------------------------------------------------------------------------

const stemGeom = new THREE.CylinderGeometry(0.42, 0.42, 8.2, 24);
const stem = new THREE.Mesh(stemGeom, polishedSteelMat);
stem.position.set(21.1, 0.68, 0);
stem.rotation.z = Math.PI / 2;
registerPart(stem, 'stem');

const crownGeom = makeGearGeometry({
  teeth: 34,
  module: 0.12,
  thickness: 2.1,
  spokes: 0,
  phase: 0,
  hubRadius: 0.8,
  rimInner: 1.0
});
crownGeom.rotateZ(Math.PI / 2);
const crown = new THREE.Mesh(crownGeom, polishedSteelMat);
crown.position.set(26.0, 0.68, 0);
registerPart(crown, 'crown');

// A winding stem setting lever near the stem inside the movement
const leverShape = new THREE.Shape();
leverShape.moveTo(-0.45, -1.15);
leverShape.lineTo(0.25, -0.92);
leverShape.lineTo(0.58, 0.16);
leverShape.lineTo(0.20, 1.02);
leverShape.lineTo(-0.25, 0.54);
leverShape.lineTo(-0.58, -0.35);
leverShape.closePath();
const leverGeom = new THREE.ExtrudeGeometry(leverShape, {
  depth: 0.22,
  bevelEnabled: true,
  bevelThickness: 0.02,
  bevelSize: 0.018,
  bevelSegments: 2
});
leverGeom.rotateX(-Math.PI / 2);
leverGeom.translate(0, -0.11, 0);
const settingLever = new THREE.Mesh(leverGeom, polishedSteelMat);
settingLever.position.set(14.95, 1.40, 1.55);
settingLever.rotation.y = 0.40;
registerPart(settingLever, 'setting_lever');

// -----------------------------------------------------------------------------
// Jewels and golden chatons (17 jewels)
// -----------------------------------------------------------------------------

interface JewelPlacement {
  x: number;
  z: number;
  y: number;
  scale: number;
}

const jewelPlacements: JewelPlacement[] = [
  // barrel, lower/upper
  { x: POS.barrel.x, z: POS.barrel.y, y: 0.10, scale: 1.10 },
  { x: POS.barrel.x, z: POS.barrel.y, y: 1.90, scale: 1.10 },
  // centre, lower/upper
  { x: POS.center.x, z: POS.center.y, y: 0.10, scale: 1.05 },
  { x: POS.center.x, z: POS.center.y, y: 2.06, scale: 1.00 },
  // third, lower/upper
  { x: POS.third.x, z: POS.third.y, y: 0.10, scale: 1.00 },
  { x: POS.third.x, z: POS.third.y, y: 2.08, scale: 1.00 },
  // fourth, lower/upper
  { x: POS.fourth.x, z: POS.fourth.y, y: 0.10, scale: 1.00 },
  { x: POS.fourth.x, z: POS.fourth.y, y: 2.08, scale: 1.00 },
  // escape, lower/upper-ish
  { x: POS.escape.x, z: POS.escape.y, y: 0.10, scale: 0.88 },
  { x: POS.escape.x, z: POS.escape.y, y: 1.78, scale: 0.88 },
  // pallet, lower/upper
  { x: POS.pallet.x, z: POS.pallet.y, y: 0.10, scale: 0.86 },
  { x: POS.pallet.x, z: POS.pallet.y, y: 1.78, scale: 0.86 },
  // balance, lower/upper
  { x: POS.balance.x, z: POS.balance.y, y: 0.10, scale: 1.12 },
  { x: POS.balance.x, z: POS.balance.y, y: 3.88, scale: 1.12 },
  // minute wheel / hour wheel / cannon pinion
  { x: minuteAxis.x, z: minuteAxis.y, y: 2.68, scale: 0.92 },
  { x: POS.center.x, z: POS.center.y, y: 2.78, scale: 1.00 },
  { x: POS.center.x, z: POS.center.y, y: 2.34, scale: 0.78 }
];

for (let i = 0; i < 17; i++) {
  const p = jewelPlacements[i];

  const jGeom = new THREE.CylinderGeometry(0.34 * p.scale, 0.34 * p.scale, 0.16, 28);
  const jewel = new THREE.Mesh(jGeom, jewelMat);
  jewel.name = `jewel_${i + 1}`;
  jewel.position.set(p.x, p.y, p.z);
  registerPart(jewel, `jewel_${i + 1}`);

  const chatonGeom = new THREE.TorusGeometry(0.38 * p.scale, 0.075 * p.scale, 10, 32);
  chatonGeom.rotateX(Math.PI / 2);
  const chaton = new THREE.Mesh(chatonGeom, goldMat);
  chaton.name = `chaton_${i + 1}`;
  chaton.position.set(0, 0.08, 0);
  jewel.add(chaton);

  // Small centre dot / pivot
  const pivotDotGeom = new THREE.CylinderGeometry(0.055 * p.scale, 0.055 * p.scale, 0.10, 12);
  const pivotDot = new THREE.Mesh(pivotDotGeom, polishedSteelMat);
  pivotDot.name = `pivot_dot_${i + 1}`;
  pivotDot.position.set(0, 0.11, 0);
  jewel.add(pivotDot);
}

// -----------------------------------------------------------------------------
// Screws: heat-blued, slotted heads
// -----------------------------------------------------------------------------

interface ScrewPlacement {
  x: number;
  z: number;
  y: number;
  rot: number;
  scale: number;
}

const screwPlacements: ScrewPlacement[] = [
  // bridge screws / cock screws
  { x: -10.6, z: -2.6, y: 2.03, rot: 0.4, scale: 1.0 },
  { x: -6.70, z: -1.10, y: 2.03, rot: 1.2, scale: 0.90 },
  { x: 0.0, z: 2.30, y: 2.16, rot: 0.7, scale: 0.90 },
  { x: 0.0, z: 4.5, y: 2.12, rot: 2.0, scale: 0.88 },
  { x: 6.15, z: 7.0, y: 2.15, rot: 1.0, scale: 0.92 },
  { x: 6.15, z: 4.5, y: 2.12, rot: 0.2, scale: 0.82 },
  { x: 8.65, z: 4.5, y: 1.78, rot: 1.5, scale: 0.78 },
  { x: 8.65, z: 2.28, y: 1.78, rot: 2.4, scale: 0.76 },
  { x: 14.4, z: 0.0, y: 3.88, rot: 0.9, scale: 0.95 },
  { x: 11.2, z: 0.0, y: 3.88, rot: 2.2, scale: 0.75 },
  { x: 0.0, z: -3.5, y: 2.80, rot: 0.3, scale: 0.75 },
  { x: -11.6, z: 0.9, y: 0.22, rot: 1.4, scale: 0.80 }
];

for (let i = 0; i < screwPlacements.length; i++) {
  const s = screwPlacements[i];

  const headGeom = new THREE.CylinderGeometry(0.38 * s.scale, 0.42 * s.scale, 0.18, 28);
  const screw = new THREE.Mesh(headGeom, bluedSteelMat);
  screw.name = `screw_${i + 1}`;
  screw.position.set(s.x, s.y, s.z);
  screw.rotation.y = s.rot;
  registerPart(screw, `screw_${i + 1}`);

  const slotGeom = new THREE.BoxGeometry(0.60 * s.scale, 0.035, 0.11 * s.scale);
  const slot = new THREE.Mesh(slotGeom, darkMat);
  slot.name = `screw_slot_${i + 1}`;
  slot.position.set(0, 0.095, 0);
  screw.add(slot);
}

// -----------------------------------------------------------------------------
// Labels near main parts
// -----------------------------------------------------------------------------

const labelGroup = new THREE.Group();
labelGroup.name = 'labels';
scene.add(labelGroup);

function makeLabelSprite(name: string, text: string, x: number, y: number, z: number): void {
  const canvas = document.createElement('canvas');
  canvas.width = 768;
  canvas.height = 160;
  const ctx = canvas.getContext('2d');
  if (!ctx) {
    throw new Error('Label canvas unavailable');
  }

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.font = 'bold 48px Arial, Helvetica, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  ctx.fillStyle = 'rgba(0,0,0,0.62)';
  ctx.fillText(text, canvas.width / 2 + 3, canvas.height / 2 + 4);
  ctx.fillStyle = 'rgba(235,244,255,0.95)';
  ctx.fillText(text, canvas.width / 2, canvas.height / 2);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;

  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthTest: false,
    depthWrite: false
  });
  const sprite = new THREE.Sprite(mat);
  sprite.name = name;
  sprite.position.set(x, y, z);
  sprite.scale.set(6.2, 1.35, 1);
  labelGroup.add(sprite);
}

makeLabelSprite('label_barrel', 'mainspring barrel', -5.2, 4.8, -4.8);
makeLabelSprite('label_center', 'centre wheel / minute', 1.3, 5.3, 0.2);
makeLabelSprite('label_third', 'third wheel', 0.0, 5.2, 5.3);
makeLabelSprite('label_fourth', 'fourth wheel / seconds', 4.2, 5.2, 8.0);
makeLabelSprite('label_escape', 'escape wheel', 8.8, 4.5, 6.6);
makeLabelSprite('label_pallet', 'pallet fork', 8.8, 3.5, 3.4);
makeLabelSprite('label_balance', 'balance wheel', 8.8, 6.0, -3.2);
makeLabelSprite('label_motion', 'motion works 12:1', 0.0, 5.0, -4.4);
makeLabelSprite('label_crown', 'crown / stem', 21.5, 3.6, 0.0);

// -----------------------------------------------------------------------------
// Hand-wound crown gear and winding train visual details
// -----------------------------------------------------------------------------

// A small winding pinion under the crown/stem area
const windingPinion = new THREE.Mesh(
  makeGearGeometry({
    teeth: 12,
    module: 0.10,
    thickness: 0.28,
    spokes: 0,
    phase: 0.2,
    hubRadius: 0.16,
    rimInner: 0.32
  }),
  satinSteelMat
);
windingPinion.position.set(13.45, 1.05, 0.0);
registerPart(windingPinion, 'winding_pinion');

// -----------------------------------------------------------------------------
// Explode setup
// -----------------------------------------------------------------------------

const assembledCenter = new THREE.Vector3(0, 1.3, 1.5);

interface PartHome {
  obj: THREE.Object3D;
  home: THREE.Vector3;
  explodeDir: THREE.Vector3;
  explodeDistance: number;
}

const partHomes: PartHome[] = [];

function initializeExplode(): void {
  partHomes.length = 0;

  for (let i = 0; i < parts.length; i++) {
    const obj = parts[i];
    const home = obj.position.clone();

    const dir = new THREE.Vector3(
      home.x - assembledCenter.x,
      (home.y - assembledCenter.y) * 1.35,
      home.z - assembledCenter.z
    );

    const radialLength = Math.hypot(home.x, home.z);
    if (radialLength < 2.0) {
      // Coaxial parts share a direction; fan them deterministically so they separate.
      const golden = i * 2.399963229728653;
      const fan = 1.8 + (i % 5) * 0.28;
      dir.x += Math.cos(golden) * fan;
      dir.z += Math.sin(golden) * fan;
      dir.y += ((i % 7) - 3) * 0.34;
    } else {
      // Tiny deterministic tangential component prevents exact coincidence.
      const angle = i * 1.618033988749895;
      dir.x += Math.cos(angle) * 0.38;
      dir.z += Math.sin(angle) * 0.38;
      dir.y += ((i % 5) - 2) * 0.16;
    }

    if (dir.lengthSq() < 1e-5) {
      dir.set(0.3, 1.0, 0.2);
    }
    dir.normalize();

    const distance = 15.5 + (i % 7) * 1.35;
    partHomes.push({ obj, home, explodeDir: dir, explodeDistance: distance });
  }
}

let explodeFactor = 0;
let explodeTarget = 0;
let explodeAnimating = false;

function applyExplode(f: number): void {
  explodeFactor = Math.min(1, Math.max(0, f));
  for (const ph of partHomes) {
    ph.obj.position.copy(ph.home).addScaledVector(ph.explodeDir, explodeFactor * ph.explodeDistance);
  }
}

function setExplodeInstant(f: number): void {
  explodeAnimating = false;
  explodeTarget = Math.min(1, Math.max(0, f));
  applyExplode(explodeTarget);
}

function startExplodeAnimation(target: number): void {
  explodeTarget = Math.min(1, Math.max(0, target));
  explodeAnimating = true;
}

// -----------------------------------------------------------------------------
// Simulation / state
// -----------------------------------------------------------------------------

const TAU = Math.PI * 2;
const BEATS_PER_SECOND = 5;
const BALANCE_FREQ = 2.5;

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

let simTime = 0;
let paused = false;

function computeState(t: number): WatchState {
  const k = Math.floor(BEATS_PER_SECOND * t);
  const tau = k / BEATS_PER_SECOND;

  const balance = 1.2 * Math.PI * Math.sin(TAU * BALANCE_FREQ * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (TAU / 30);

  const fourth = (TAU * tau) / 60;
  const third = -fourth * (WHEEL_DATA.fourth.pinion / WHEEL_DATA.third.teeth);
  const center = (TAU * tau) / 3600;
  const barrel = -center * (WHEEL_DATA.center.pinion / WHEEL_DATA.barrel.teeth);

  const second = fourth;
  const minute = center;
  const hour = minute / 12;

  return {
    t,
    balance,
    pallet,
    escape,
    fourth,
    third,
    center,
    barrel,
    second,
    minute,
    hour
  };
}

function applyStateVisuals(t: number, zeroAll = false): void {
  const s = computeState(t);

  const barrelAngle = zeroAll ? 0 : s.barrel;
  const centerAngle = zeroAll ? 0 : s.center;
  const thirdAngle = zeroAll ? 0 : s.third;
  const fourthAngle = zeroAll ? 0 : s.fourth;
  const escapeAngle = zeroAll ? 0 : s.escape;
  const balanceAngle = zeroAll ? 0 : s.balance;
  const palletAngle = zeroAll ? 0 : s.pallet;
  const minuteAngle = zeroAll ? 0 : s.minute;
  const hourAngle = zeroAll ? 0 : s.hour;
  const secondAngle = zeroAll ? 0 : s.second;

  const minuteWheelAngle = -centerAngle / 3;
  const minutePinionAngle = minuteWheelAngle;

  mainspringBarrel.rotation.y = barrelAngle;
  centerWheel.rotation.y = centerAngle;
  centerPinion.rotation.y = centerAngle;
  thirdWheel.rotation.y = thirdAngle;
  thirdPinion.rotation.y = thirdAngle;
  fourthWheel.rotation.y = fourthAngle;
  fourthPinion.rotation.y = fourthAngle;
  escapeWheel.rotation.y = escapeAngle;
  escapePinion.rotation.y = escapeAngle;

  palletFork.rotation.y = palletAngle;
  balanceWheel.rotation.y = balanceAngle;
  balanceStaff.rotation.y = balanceAngle;

  cannonPinion.rotation.y = centerAngle;
  minuteWheel.rotation.y = minuteWheelAngle;
  minutePinion.rotation.y = minutePinionAngle;
  hourWheel.rotation.y = hourAngle;

  minuteHand.rotation.y = minuteAngle;
  hourHand.rotation.y = hourAngle;
  secondHand.rotation.y = secondAngle;

  // Hairspring breathing with the balance motion.
  const breathing = zeroAll ? 1.0 : 1.0 + 0.032 * Math.sin(TAU * BALANCE_FREQ * t);
  hairspring.scale.set(breathing, 1, breathing);
}

// -----------------------------------------------------------------------------
// Expose API
// -----------------------------------------------------------------------------

initializeExplode();
applyExplode(0);
applyStateVisuals(0, true);

if (typeof window !== 'undefined') {
  (window as any).__scene = scene;
  (window as any).__camera = camera;
  (window as any).__renderer = renderer;
  (window as any).__watch = {
    parts,
    reset: () => {
      simTime = 0;
      // Requirement: reset time to 0 and every angle to 0.
      applyStateVisuals(0, true);
    },
    step: (dt: number) => {
      if (!Number.isFinite(dt)) {
        return;
      }
      simTime += Math.max(0, dt);
      applyStateVisuals(simTime, false);
    },
    state: () => computeState(simTime),
    get paused() {
      return paused;
    },
    set paused(v: boolean) {
      paused = !!v;
    },
    explode: (f: number) => {
      setExplodeInstant(f);
    },
    get explodeFactor() {
      return explodeFactor;
    },
    get explodeTarget() {
      return explodeTarget;
    },
    animateExplode: (target: number) => {
      startExplodeAnimation(target);
    }
  };
}

// -----------------------------------------------------------------------------
// UI button + keyboard
// -----------------------------------------------------------------------------

const uiButton = document.createElement('button');
uiButton.textContent = 'Exploded view';
uiButton.style.position = 'absolute';
uiButton.style.left = '18px';
uiButton.style.top = '18px';
uiButton.style.zIndex = '20';
uiButton.style.padding = '10px 15px';
uiButton.style.border = '1px solid rgba(190,210,235,0.55)';
uiButton.style.borderRadius = '8px';
uiButton.style.background = 'rgba(10,15,24,0.72)';
uiButton.style.color = 'rgba(230,240,255,0.94)';
uiButton.style.font = '600 14px Arial, Helvetica, sans-serif';
uiButton.style.letterSpacing = '0.04em';
uiButton.style.backdropFilter = 'blur(7px)';
uiButton.style.cursor = 'pointer';
document.body.appendChild(uiButton);

uiButton.addEventListener('click', () => {
  startExplodeAnimation(explodeTarget > 0.5 ? 0 : 1);
  uiButton.textContent = explodeTarget > 0.5 ? 'Assembled view' : 'Exploded view';
});

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.code === 'KeyE') {
    startExplodeAnimation(explodeTarget > 0.5 ? 0 : 1);
    uiButton.textContent = explodeTarget > 0.5 ? 'Assembled view' : 'Exploded view';
  }
});

// -----------------------------------------------------------------------------
// Animation loop
// -----------------------------------------------------------------------------

let lastFrameTime = performance.now();
let firstFrameRendered = false;

function updateDepthOfField(): void {
  const distance = camera.position.distanceTo(controls.target);
  const normalized =
    (distance - camera.near) / Math.max(1e-5, camera.far - camera.near);
  const uniforms = (bokehPass as any).uniforms;
  if (uniforms && uniforms.focus) {
    uniforms.focus.value = Math.min(0.95, Math.max(0.02, normalized));
  }
}

renderer.setAnimationLoop(() => {
  const now = performance.now();
  const rawDelta = (now - lastFrameTime) / 1000;
  lastFrameTime = now;

  const delta = Math.min(Math.max(rawDelta, 0), 1 / 30);

  if (!paused) {
    simTime += delta;
    applyStateVisuals(simTime, false);
  }

  if (explodeAnimating) {
    const speed = 0.9;
    const change = delta * speed;
    if (explodeFactor < explodeTarget) {
      explodeFactor = Math.min(explodeTarget, explodeFactor + change);
    } else if (explodeFactor > explodeTarget) {
      explodeFactor = Math.max(explodeTarget, explodeFactor - change);
    }
    applyExplode(explodeFactor);

    const t = explodeFactor;
    const eased = t * t * (3 - 2 * t);
    applyExplode(eased);

    if (Math.abs(explodeFactor - explodeTarget) < 0.0005) {
      explodeFactor = explodeTarget;
      applyExplode(explodeFactor);
      explodeAnimating = false;
    }
  }

  controls.update();
  updateDepthOfField();

  composer.render();

  if (!firstFrameRendered) {
    firstFrameRendered = true;
    (window as any).__ready = true;
  }
});

// -----------------------------------------------------------------------------
// Resize handling
// -----------------------------------------------------------------------------

window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;

  camera.aspect = w / h;
  camera.updateProjectionMatrix();

  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(w, h);

  composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  composer.setSize(w, h);
});
```