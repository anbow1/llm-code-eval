```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#040507';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x040507);

const camera = new THREE.PerspectiveCamera(
  40,
  window.innerWidth / window.innerHeight,
  0.1,
  300
);
camera.position.set(0, 38, -46);

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance'
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 0, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.minDistance = 20;
controls.maxDistance = 120;
controls.maxPolarAngle = Math.PI * 0.48;
controls.minPolarAngle = 0.08;

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

const keyLight = new THREE.DirectionalLight(0xfff1dc, 3.3);
keyLight.position.set(18, 36, -22);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -27;
keyLight.shadow.camera.right = 27;
keyLight.shadow.camera.top = 27;
keyLight.shadow.camera.bottom = -27;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 110;
keyLight.shadow.bias = -0.0004;
keyLight.shadow.normalBias = 0.02;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbfd4ff, 1.25);
fillLight.position.set(-26, 18, 16);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffffff, 2.3);
rimLight.position.set(0, 18, 30);
scene.add(rimLight);

scene.add(new THREE.HemisphereLight(0x8899bb, 0x080808, 0.32));
scene.add(new THREE.AmbientLight(0xffffff, 0.06));

function makePerlageTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 1024;
  const ctx = canvas.getContext('2d')!;
  ctx.fillStyle = '#b08a52';
  ctx.fillRect(0, 0, 1024, 1024);

  for (let y = -24; y < 1048; y += 26) {
    const row = Math.floor(y / 26);
    for (let x = -24; x < 1048; x += 26) {
      const cx = x + (row % 2 === 0 ? 0 : 13);
      const cy = y;
      const g = ctx.createRadialGradient(cx - 6, cy - 6, 2, cx, cy, 20);
      g.addColorStop(0, 'rgba(255,244,210,0.34)');
      g.addColorStop(0.55, 'rgba(255,255,255,0.07)');
      g.addColorStop(1, 'rgba(55,38,18,0.20)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, 20, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = 'rgba(70,48,22,0.16)';
      ctx.lineWidth = 1;
      ctx.stroke();
    }
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function makeGenevaTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 1024;
  const ctx = canvas.getContext('2d')!;
  ctx.fillStyle = '#c9cdd3';
  ctx.fillRect(0, 0, 1024, 1024);

  for (let i = -1024; i < 2048; i += 64) {
    const g = ctx.createLinearGradient(i, 0, i + 64, 1024);
    g.addColorStop(0, 'rgba(255,255,255,0.22)');
    g.addColorStop(0.45, 'rgba(150,160,172,0.08)');
    g.addColorStop(1, 'rgba(38,48,60,0.20)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(i, 0);
    ctx.lineTo(i + 64, 0);
    ctx.lineTo(i + 64 + 1024, 1024);
    ctx.lineTo(i + 1024, 1024);
    ctx.closePath();
    ctx.fill();
  }

  ctx.strokeStyle = 'rgba(255,255,255,0.10)';
  ctx.lineWidth = 1;
  for (let i = -1024; i < 2048; i += 16) {
    ctx.beginPath();
    ctx.moveTo(i, 0);
    ctx.lineTo(i + 1024, 1024);
    ctx.stroke();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(1.35, 1.35);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function makeEngravingTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 256;
  const ctx = canvas.getContext('2d')!;
  ctx.clearRect(0, 0, 1024, 256);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(12,14,18,0.92)';
  ctx.font = 'bold 82px Arial';
  ctx.fillText('UNITAS 6497', 512, 92);
  ctx.font = 'bold 42px Arial';
  ctx.fillText('17 JEWELS   SWISS MADE', 512, 178);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

const perlageTex = makePerlageTexture();
const genevaTex = makeGenevaTexture();
const engravingTex = makeEngravingTexture();

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xd7dde4,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.35,
  clearcoatRoughness: 0.18,
  envMapIntensity: 1.25
});

const polishedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0xe8edf2,
  metalness: 1.0,
  roughness: 0.12,
  clearcoat: 0.6,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.5
});

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xc79a4b,
  metalness: 1.0,
  roughness: 0.28,
  clearcoat: 0.25,
  clearcoatRoughness: 0.2,
  envMapIntensity: 1.2
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xe0b45a,
  metalness: 1.0,
  roughness: 0.18,
  clearcoat: 0.5,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.4
});

const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x1b3f8f,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.9,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.4
});

const springSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0x9aa7b8,
  metalness: 1.0,
  roughness: 0.22,
  clearcoat: 0.3,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.3
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0x9e1024,
  metalness: 0.0,
  roughness: 0.06,
  transmission: 0.55,
  thickness: 0.35,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.04,
  transparent: true,
  opacity: 0.96,
  envMapIntensity: 1.6
});

const blackMat = new THREE.MeshPhysicalMaterial({
  color: 0x050505,
  metalness: 0.2,
  roughness: 0.5
});

const plateMat = new THREE.MeshPhysicalMaterial({
  map: perlageTex,
  color: 0xffffff,
  metalness: 0.95,
  roughness: 0.36,
  clearcoat: 0.2,
  clearcoatRoughness: 0.35,
  envMapIntensity: 1.1
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  map: genevaTex,
  color: 0xffffff,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.45,
  clearcoatRoughness: 0.16,
  envMapIntensity: 1.3
});

const MODULE = 0.1;
const TEETH = {
  barrel: 72,
  center: 80,
  centerPinion: 12,
  third: 75,
  thirdPinion: 10,
  fourth: 80,
  fourthPinion: 10,
  escape: 15,
  escapePinion: 8
};

const radiusOf = (teeth: number): number => (MODULE * teeth) / 2;

const centerPos = new THREE.Vector3(0, 0, 0);
const barrelPos = new THREE.Vector3(0, 0, 4.2);
const fourthPos = new THREE.Vector3(0, 0, -8);

const centerThirdDistance = radiusOf(TEETH.center) + radiusOf(TEETH.centerPinion);
const thirdFourthDistance = radiusOf(TEETH.third) + radiusOf(TEETH.fourthPinion);
const thirdZ =
  (thirdFourthDistance * thirdFourthDistance -
    centerThirdDistance * centerThirdDistance -
    64) /
  16;
const thirdX = Math.sqrt(
  Math.max(0, centerThirdDistance * centerThirdDistance - thirdZ * thirdZ)
);
const thirdPos = new THREE.Vector3(thirdX, 0, thirdZ);

const fourthEscapeDistance = radiusOf(TEETH.fourth) + radiusOf(TEETH.escapePinion);
const escapeAngle = (Math.PI * 5) / 6;
const escapePos = new THREE.Vector3(
  fourthPos.x + Math.cos(escapeAngle) * fourthEscapeDistance,
  0,
  fourthPos.z + Math.sin(escapeAngle) * fourthEscapeDistance
);

const palletPos = new THREE.Vector3(-6.2, 0, -6.6);
const balancePos = new THREE.Vector3(-8.5, 0, -7.5);

const motionModule = 0.08;
const minuteWheelPos = new THREE.Vector3(2.4, 0, 0);

const parts: THREE.Object3D[] = [];

type AngleKey =
  | 'barrel'
  | 'center'
  | 'third'
  | 'fourth'
  | 'escape'
  | 'balance'
  | 'pallet'
  | 'second'
  | 'minute'
  | 'hour';

interface Rotator {
  obj: THREE.Object3D;
  key: AngleKey;
  offset: number;
}

const rotators: Rotator[] = [];

interface LabelEntry {
  sprite: THREE.Sprite;
  target: THREE.Object3D;
  base: THREE.Vector3;
}

const labels: LabelEntry[] = [];

function radialDir(x: number, z: number, up = 0.45): THREE.Vector3 {
  if (Math.abs(x) < 0.0001 && Math.abs(z) < 0.0001) {
    return new THREE.Vector3(0, 1, 0);
  }
  return new THREE.Vector3(x, up, z).normalize();
}

function registerPart(
  obj: THREE.Object3D,
  base: THREE.Vector3,
  dir: THREE.Vector3,
  distance = 7
): void {
  if (!obj.name) obj.name = `part_${parts.length + 1}`;
  obj.position.copy(base);
  obj.userData.basePosition = base.clone();
  obj.userData.explodeDir = dir.clone().normalize();
  obj.userData.explodeDistance = distance;
  scene.add(obj);
  parts.push(obj);
}

function addGearHoles(
  shape: THREE.Shape,
  rootRadius: number,
  spokes: number,
  hubRadius: number
): void {
  if (hubRadius > 0) {
    const centerHole = new THREE.Path();
    centerHole.absarc(0, 0, hubRadius, 0, Math.PI * 2, true);
    shape.holes.push(centerHole);
  }

  if (spokes <= 0) return;

  const innerRadius = Math.max(hubRadius * 1.55, rootRadius * 0.28);
  const outerRadius = rootRadius * 0.82;
  const sector = (Math.PI * 2) / spokes;
  const holeHalf = sector * 0.31;
  const steps = 7;

  for (let s = 0; s < spokes; s++) {
    const center = s * sector + sector * 0.5;
    const a0 = center - holeHalf;
    const a1 = center + holeHalf;
    const path = new THREE.Path();

    path.moveTo(
      outerRadius * Math.cos(a0),
      outerRadius * Math.sin(a0)
    );

    for (let j = 1; j <= steps; j++) {
      const a = a0 + ((a1 - a0) * j) / steps;
      path.lineTo(
        outerRadius * Math.cos(a),
        outerRadius * Math.sin(a)
      );
    }

    for (let j = steps; j >= 0; j--) {
      const a = a0 + ((a1 - a0) * j) / steps;
      path.lineTo(
        innerRadius * Math.cos(a),
        innerRadius * Math.sin(a)
      );
    }

    path.closePath();
    shape.holes.push(path);
  }
}

function createGearGeometry(
  teeth: number,
  module: number,
  thickness: number,
  spokes = 5,
  hubRadius = 0.22
): THREE.ExtrudeGeometry {
  const pitchRadius = (module * teeth) / 2;
  const outerRadius = pitchRadius + module * 0.55;
  const rootRadius = Math.max(pitchRadius - module * 0.65, module * 0.65);
  const pitch = (Math.PI * 2) / teeth;
  const shape = new THREE.Shape();

  for (let i = 0; i < teeth; i++) {
    const c = i * pitch;
    const a0 = c - pitch * 0.32;
    const a1 = c - pitch * 0.22;
    const a2 = c + pitch * 0.22;
    const a3 = c + pitch * 0.32;

    if (i === 0) {
      shape.moveTo(
        rootRadius * Math.cos(a0),
        rootRadius * Math.sin(a0)
      );
    } else {
      shape.lineTo(
        rootRadius * Math.cos(a0),
        rootRadius * Math.sin(a0)
      );
    }

    shape.lineTo(
      outerRadius * Math.cos(a1),
      outerRadius * Math.sin(a1)
    );
    shape.lineTo(
      outerRadius * Math.cos(a2),
      outerRadius * Math.sin(a2)
    );
    shape.lineTo(
      rootRadius * Math.cos(a3),
      rootRadius * Math.sin(a3)
    );
  }

  shape.closePath();
  addGearHoles(shape, rootRadius, spokes, hubRadius);

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: false,
    curveSegments: 2,
    steps: 1
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function createEscapeGearGeometry(
  teeth: number,
  module: number,
  thickness: number,
  spokes = 3,
  hubRadius = 0.18
): THREE.ExtrudeGeometry {
  const pitchRadius = (module * teeth) / 2;
  const outerRadius = pitchRadius + module * 0.58;
  const rootRadius = Math.max(pitchRadius - module * 0.62, module * 0.6);
  const pitch = (Math.PI * 2) / teeth;
  const shape = new THREE.Shape();

  for (let i = 0; i < teeth; i++) {
    const c = i * pitch;
    const a0 = c - pitch * 0.45;
    const a1 = c + pitch * 0.04;
    const a2 = c + pitch * 0.45;

    if (i === 0) {
      shape.moveTo(
        rootRadius * Math.cos(a0),
        rootRadius * Math.sin(a0)
      );
    } else {
      shape.lineTo(
        rootRadius * Math.cos(a0),
        rootRadius * Math.sin(a0)
      );
    }

    shape.lineTo(
      outerRadius * Math.cos(a1),
      outerRadius * Math.sin(a1)
    );
    shape.lineTo(
      rootRadius * Math.cos(a2),
      rootRadius * Math.sin(a2)
    );
  }

  shape.closePath();
  addGearHoles(shape, rootRadius, spokes, hubRadius);

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: false,
    curveSegments: 2,
    steps: 1
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function createSpiralRibbonGeometry(
  innerRadius: number,
  outerRadius: number,
  turns: number,
  width: number,
  height: number
): THREE.ExtrudeGeometry {
  const segments = Math.max(80, Math.floor(turns * 90));
  const outer: THREE.Vector2[] = [];
  const inner: THREE.Vector2[] = [];

  for (let i = 0; i <= segments; i++) {
    const f = i / segments;
    const a = f * turns * Math.PI * 2;
    const r = innerRadius + (outerRadius - innerRadius) * f;
    outer.push(
      new THREE.Vector2(
        Math.cos(a) * (r + width * 0.5),
        Math.sin(a) * (r + width * 0.5)
      )
    );
    inner.push(
      new THREE.Vector2(
        Math.cos(a) * (r - width * 0.5),
        Math.sin(a) * (r - width * 0.5)
      )
    );
  }

  const shape = new THREE.Shape();
  shape.moveTo(outer[0].x, outer[0].y);
  for (let i = 1; i < outer.length; i++) {
    shape.lineTo(outer[i].x, outer[i].y);
  }
  for (let i = inner.length - 1; i >= 0; i--) {
    shape.lineTo(inner[i].x, inner[i].y);
  }
  shape.closePath();

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: height,
    bevelEnabled: false,
    curveSegments: 1,
    steps: 1
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -height / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function roundedRectShapeXZ(
  cx: number,
  cz: number,
  width: number,
  depth: number,
  radius: number
): THREE.Shape {
  const x0 = cx - width / 2;
  const x1 = cx + width / 2;
  const z0 = cz - depth / 2;
  const z1 = cz + depth / 2;
  const y0 = -z1;
  const y1 = -z0;
  const s = new THREE.Shape();

  s.moveTo(x0 + radius, y0);
  s.lineTo(x1 - radius, y0);
  s.quadraticCurveTo(x1, y0, x1, y0 + radius);
  s.lineTo(x1, y1 - radius);
  s.quadraticCurveTo(x1, y1, x1 - radius, y1);
  s.lineTo(x0 + radius, y1);
  s.quadraticCurveTo(x0, y1, x0, y1 - radius);
  s.lineTo(x0, y0 + radius);
  s.quadraticCurveTo(x0, y0, x0 + radius, y0);
  return s;
}

function addHole(shape: THREE.Shape, x: number, z: number, r: number): void {
  const hole = new THREE.Path();
  hole.absarc(x, -z, r, 0, Math.PI * 2, true);
  shape.holes.push(hole);
}

function createBridgeMesh(
  name: string,
  shape: THREE.Shape,
  y: number,
  thickness: number
): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.045,
    bevelSize: 0.045,
    bevelSegments: 2,
    curveSegments: 12,
    steps: 1
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();

  const mesh = new THREE.Mesh(geo, bridgeMat);
  mesh.name = name;
  mesh.position.y = y;
  registerPart(
    mesh,
    new THREE.Vector3(0, y, 0),
    new THREE.Vector3(0, 1, 0),
    7
  );
  return mesh;
}

function makeLabelSprite(text: string): THREE.Sprite {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 128;
  const ctx = canvas.getContext('2d')!;
  ctx.clearRect(0, 0, 512, 128);
  ctx.fillStyle = 'rgba(3,5,8,0.72)';
  ctx.fillRect(8, 8, 496, 112);
  ctx.strokeStyle = 'rgba(255,255,255,0.30)';
  ctx.lineWidth = 2;
  ctx.strokeRect(8, 8, 496, 112);
  ctx.fillStyle = '#ffffff';
  ctx.font = 'bold 42px Arial';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 64);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;

  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthTest: false,
    depthWrite: false
  });

  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(4.2, 1.05, 1);
  sprite.renderOrder = 20;
  return sprite;
}

function addLabel(
  text: string,
  target: THREE.Object3D,
  pos: THREE.Vector3
): void {
  const sprite = makeLabelSprite(text);
  sprite.name = `label_${text.replace(/\s+/g, '_').toLowerCase()}`;
  sprite.position.copy(pos);
  sprite.userData.basePosition = pos.clone();
  scene.add(sprite);
  labels.push({ sprite, target, base: pos.clone() });
}

function phiBetween(a: THREE.Vector3, b: THREE.Vector3): number {
  return Math.atan2(b.z - a.z, b.x - a.x);
}

function toothOffset(a: THREE.Vector3, b: THREE.Vector3): number {
  return -phiBetween(a, b);
}

function gapOffset(
  a: THREE.Vector3,
  b: THREE.Vector3,
  teeth: number
): number {
  return -(phiBetween(a, b) + Math.PI) - Math.PI / teeth;
}

const barrelOffset = toothOffset(barrelPos, centerPos);
const centerPinionOffset = gapOffset(barrelPos, centerPos, TEETH.centerPinion);
const centerWheelOffset = toothOffset(centerPos, thirdPos);
const thirdPinionOffset = gapOffset(centerPos, thirdPos, TEETH.thirdPinion);
const thirdWheelOffset = toothOffset(thirdPos, fourthPos);
const fourthPinionOffset = gapOffset(thirdPos, fourthPos, TEETH.fourthPinion);
const fourthWheelOffset = toothOffset(fourthPos, escapePos);
const escapePinionOffset = gapOffset(fourthPos, escapePos, TEETH.escapePinion);
const escapeWheelOffset = 0;

const cannonOffset = toothOffset(centerPos, minuteWheelPos);
const minuteWheelOffset = gapOffset(centerPos, minuteWheelPos, 48);
const hourWheelOffset = gapOffset(minuteWheelPos, centerPos, 45);

const mainPlate = new THREE.Mesh(
  new THREE.CylinderGeometry(18.5, 18.5, 1.2, 128, 1, false),
  plateMat
);
mainPlate.name = 'main_plate';
registerPart(
  mainPlate,
  new THREE.Vector3(0, -0.6, 0),
  new THREE.Vector3(0, -1, 0),
  6
);

const mainPlateRim = new THREE.Mesh(
  new THREE.TorusGeometry(18.28, 0.24, 12, 128),
  goldMat
);
mainPlateRim.name = 'main_plate_rim';
mainPlateRim.rotation.x = Math.PI / 2;
registerPart(
  mainPlateRim,
  new THREE.Vector3(0, 0.06, 0),
  new THREE.Vector3(0, -0.4, 0),
  6
);

const barrelGroup = new THREE.Group();
barrelGroup.name = 'mainspring_barrel';

const barrelRing = new THREE.Mesh(
  createGearGeometry(TEETH.barrel, MODULE, 0.16, 0, 2.85),
  brassMat
);
barrelRing.name = 'barrel_toothed_ring';
barrelRing.position.y = 0.45;
barrelGroup.add(barrelRing);

const barrelBottom = new THREE.Mesh(
  new THREE.CylinderGeometry(2.85, 2.85, 0.12, 64),
  brassMat
);
barrelBottom.name = 'barrel_bottom';
barrelBottom.position.y = 0.2;
barrelGroup.add(barrelBottom);

barrelGroup.userData = {
  teeth: TEETH.barrel,
  pinion: TEETH.centerPinion,
  radius: radiusOf(TEETH.barrel),
  pinionRadius: radiusOf(TEETH.centerPinion)
};

registerPart(
  barrelGroup,
  new THREE.Vector3(barrelPos.x, 0, barrelPos.z),
  radialDir(barrelPos.x, barrelPos.z, 0.6),
  8
);
rotators.push({ obj: barrelGroup, key: 'barrel', offset: barrelOffset });

const mainspring = new THREE.Mesh(
  createSpiralRibbonGeometry(0.45, 2.65, 5.5, 0.12, 0.55),
  springSteelMat
);
mainspring.name = 'mainspring';
registerPart(
  mainspring,
  new THREE.Vector3(barrelPos.x, 0.55, barrelPos.z),
  radialDir(barrelPos.x, barrelPos.z, 0.7),
  7
);

const arbor = new THREE.Mesh(
  new THREE.CylinderGeometry(0.22, 0.22, 2.2, 16),
  steelMat
);
arbor.name = 'arbor';
registerPart(
  arbor,
  new THREE.Vector3(barrelPos.x, 0.9, barrelPos.z),
  radialDir(barrelPos.x, barrelPos.z, 0.6),
  7
);

const ratchetWheel = new THREE.Mesh(
  createGearGeometry(40, MODULE, 0.14, 5, 0.25),
  steelMat
);
ratchetWheel.name = 'ratchet_wheel';
registerPart(
  ratchetWheel,
  new THREE.Vector3(barrelPos.x, 1.45, barrelPos.z),
  radialDir(barrelPos.x, barrelPos.z, 0.8),
  7
);
rotators.push({ obj: ratchetWheel, key: 'barrel', offset: barrelOffset });

function createWheelAssembly(
  wheelName: string,
  pinionName: string,
  pos: THREE.Vector3,
  teeth: number,
  pinionTeeth: number,
  wheelY: number,
  pinionY: number,
  wheelOffset: number,
  pinionOffset: number,
  spokes = 5,
  escapeWheel = false
): { wheel: THREE.Group; pinion: THREE.Group } {
  const wheelGroup = new THREE.Group();
  wheelGroup.name = wheelName;
  wheelGroup.position.set(pos.x, 0, pos.z);

  const wheelMesh = new THREE.Mesh(
    escapeWheel
      ? createEscapeGearGeometry(teeth, MODULE, 0.12, spokes, 0.18)
      : createGearGeometry(teeth, MODULE, 0.12, spokes, 0.22),
    steelMat
  );
  wheelMesh.name = `${wheelName}_gear`;
  wheelMesh.position.y = wheelY;
  wheelGroup.add(wheelMesh);

  wheelGroup.userData = {
    teeth,
    pinion: pinionTeeth,
    radius: radiusOf(teeth),
    pinionRadius: radiusOf(pinionTeeth)
  };

  registerPart(
    wheelGroup,
    new THREE.Vector3(pos.x, 0, pos.z),
    radialDir(pos.x, pos.z, 0.5),
    7
  );
  rotators.push({ obj: wheelGroup, key: wheelNameToKey(wheelName), offset: wheelOffset });

  const pinionGroup = new THREE.Group();
  pinionGroup.name = pinionName;
  pinionGroup.position.set(pos.x, 0, pos.z);

  const pinionMesh = new THREE.Mesh(
    createGearGeometry(pinionTeeth, MODULE, 0.18, 0, 0.07),
    polishedSteelMat
  );
  pinionMesh.name = `${pinionName}_gear`;
  pinionMesh.position.y = pinionY;
  pinionGroup.add(pinionMesh);

  registerPart(
    pinionGroup,
    new THREE.Vector3(pos.x, 0, pos.z),
    radialDir(pos.x, pos.z, 0.5),
    7
  );
  rotators.push({
    obj: pinionGroup,
    key: wheelNameToKey(wheelName),
    offset: pinionOffset
  });

  const arborMesh = new THREE.Mesh(
    new THREE.CylinderGeometry(0.12, 0.12, 1.8, 12),
    steelMat
  );
  arborMesh.name = `${wheelName}_arbor`;
  registerPart(
    arborMesh,
    new THREE.Vector3(pos.x, 0.9, pos.z),
    radialDir(pos.x, pos.z, 0.5),
    7
  );

  return { wheel: wheelGroup, pinion: pinionGroup };
}

function wheelNameToKey(name: string): AngleKey {
  if (name === 'center_wheel') return 'center';
  if (name === 'third_wheel') return 'third';
  if (name === 'fourth_wheel') return 'fourth';
  if (name === 'escape_wheel') return 'escape';
  return 'center';
}

const centerAssembly = createWheelAssembly(
  'center_wheel',
  'center_pinion',
  centerPos,
  TEETH.center,
  TEETH.centerPinion,
  0.65,
  0.45,
  centerWheelOffset,
  centerPinionOffset
);
const centerWheel = centerAssembly.wheel;
const centerPinion = centerAssembly.pinion;

const thirdAssembly = createWheelAssembly(
  'third_wheel',
  'third_pinion',
  thirdPos,
  TEETH.third,
  TEETH.thirdPinion,
  0.85,
  0.65,
  thirdWheelOffset,
  thirdPinionOffset
);
const thirdWheel = thirdAssembly.wheel;
const thirdPinion = thirdAssembly.pinion;

const fourthAssembly = createWheelAssembly(
  'fourth_wheel',
  'fourth_pinion',
  fourthPos,
  TEETH.fourth,
  TEETH.fourthPinion,
  1.05,
  0.85,
  fourthWheelOffset,
  fourthPinionOffset
);
const fourthWheel = fourthAssembly.wheel;
const fourthPinion = fourthAssembly.pinion;

const escapeAssembly = createWheelAssembly(
  'escape_wheel',
  'escape_pinion',
  escapePos,
  TEETH.escape,
  TEETH.escapePinion,
  1.25,
  1.05,
  escapeWheelOffset,
  escapePinionOffset,
  3,
  true
);
const escapeWheel = escapeAssembly.wheel;
const escapePinion = escapeAssembly.pinion;

const palletFork = new THREE.Group();
palletFork.name = 'pallet_fork';

const palletBody = new THREE.Mesh(
  new THREE.BoxGeometry(1.5, 0.18, 0.42),
  steelMat
);
palletBody.name = 'pallet_fork_body';
palletFork.add(palletBody);

const palletPivot = new THREE.Mesh(
  new THREE.CylinderGeometry(0.14, 0.14, 0.55, 12),
  polishedSteelMat
);
palletPivot.name = 'pallet_fork_pivot';
palletFork.add(palletPivot);

for (let i = 0; i < 2; i++) {
  const arm = new THREE.Mesh(
    new THREE.BoxGeometry(0.72, 0.14, 0.18),
    steelMat
  );
  arm.name = `pallet_fork_arm_${i + 1}`;
  arm.position.set(i === 0 ? -0.72 : 0.72, 0, 0);
  arm.rotation.y = i === 0 ? 0.38 : -0.38;
  palletFork.add(arm);

  const stone = new THREE.Mesh(
    new THREE.BoxGeometry(0.18, 0.18, 0.26),
    rubyMat
  );
  stone.name = `pallet_stone_${i + 1}`;
  stone.position.set(i === 0 ? -1.05 : 1.05, 0, 0);
  palletFork.add(stone);
}

registerPart(
  palletFork,
  new THREE.Vector3(palletPos.x, 1.35, palletPos.z),
  radialDir(palletPos.x, palletPos.z, 0.7),
  7
);
rotators.push({ obj: palletFork, key: 'pallet', offset: 0 });

const balanceWheel = new THREE.Group();
balanceWheel.name = 'balance_wheel';

const balanceRim = new THREE.Mesh(
  new THREE.TorusGeometry(4.8, 0.3, 16, 96),
  steelMat
);
balanceRim.name = 'balance_rim';
balanceRim.rotation.x = Math.PI / 2;
balanceRim.position.y = 0.7;
balanceWheel.add(balanceRim);

const balanceStaff = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 1.4, 16),
  polishedSteelMat
);
balanceStaff.name = 'balance_staff';
balanceStaff.position.y = 0.7;
balanceWheel.add(balanceStaff);

for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2;
  const screw = new THREE.Mesh(
    new THREE.CylinderGeometry(0.16, 0.16, 0.46, 8),
    bluedMat
  );
  screw.name = `balance_screw_${i + 1}`;
  screw.position.set(Math.cos(a) * 4.8, 0.7, Math.sin(a) * 4.8);
  balanceWheel.add(screw);
}

registerPart(
  balanceWheel,
  new THREE.Vector3(balancePos.x, 0, balancePos.z),
  radialDir(balancePos.x, balancePos.z, 0.7),
  8
);
rotators.push({ obj: balanceWheel, key: 'balance', offset: 0 });

const hairspringPoints: THREE.Vector3[] = [];
for (let i = 0; i <= 420; i++) {
  const f = i / 420;
  const a = f * 5.2 * Math.PI * 2;
  const r = 0.32 + (3.0 - 0.32) * f;
  hairspringPoints.push(
    new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r)
  );
}
const hairspringCurve = new THREE.CatmullRomCurve3(hairspringPoints);
const hairspring = new THREE.Mesh(
  new THREE.TubeGeometry(hairspringCurve, 420, 0.018, 4, false),
  bluedMat
);
hairspring.name = 'hairspring';
registerPart(
  hairspring,
  new THREE.Vector3(balancePos.x, 1.15, balancePos.z),
  radialDir(balancePos.x, balancePos.z, 0.7),
  7
);

const studAngle = 0.62;
const studPos = new THREE.Vector3(
  balancePos.x + Math.cos(studAngle) * 3.0,
  1.15,
  balancePos.z + Math.sin(studAngle) * 3.0
);
const stud = new THREE.Mesh(
  new THREE.BoxGeometry(0.42, 0.3, 0.42),
  bluedMat
);
stud.name = 'stud';
registerPart(
  stud,
  studPos,
  radialDir(studPos.x, studPos.z, 0.8),
  6
);

const clickGroup = new THREE.Group();
clickGroup.name = 'click';

const clickBody = new THREE.Mesh(
  new THREE.BoxGeometry(1.5, 0.2, 0.36),
  steelMat
);
clickBody.name = 'click_body';
clickGroup.add(clickBody);

const clickPivot = new THREE.Mesh(
  new THREE.CylinderGeometry(0.12, 0.12, 0.5, 12),
  polishedSteelMat
);
clickPivot.name = 'click_pivot';
clickGroup.add(clickPivot);

const clickSpring = new THREE.Mesh(
  new THREE.BoxGeometry(1.1, 0.06, 0.08),
  bluedMat
);
clickSpring.name = 'click_spring';
clickSpring.position.set(0.65, 0.12, 0.22);
clickSpring.rotation.y = -0.35;
clickGroup.add(clickSpring);

registerPart(
  clickGroup,
  new THREE.Vector3(2.8, 1.55, 4.2),
  radialDir(2.8, 4.2, 0.8),
  6
);

const cannonPinion = new THREE.Group();
cannonPinion.name = 'cannon_pinion';
const cannonMesh = new THREE.Mesh(
  createGearGeometry(12, motionModule, 0.25, 0, 0.06),
  polishedSteelMat
);
cannonMesh.name = 'cannon_pinion_gear';
cannonMesh.position.y = 2.15;
cannonPinion.add(cannonMesh);
registerPart(
  cannonPinion,
  new THREE.Vector3(centerPos.x, 0, centerPos.z),
  new THREE.Vector3(0, 1, 0),
  9
);

const minuteWheel = new THREE.Group();
minuteWheel.name = 'minute_wheel';

const minuteWheelGear = new THREE.Mesh(
  createGearGeometry(48, motionModule, 0.1, 5, 0.18),
  steelMat
);
minuteWheelGear.name = 'minute_wheel_gear';
minuteWheelGear.position.y = 2.15;
minuteWheel.add(minuteWheelGear);

const minuteWheelPinion = new THREE.Mesh(
  createGearGeometry(15, motionModule, 0.16, 0, 0.06),
  polishedSteelMat
);
minuteWheelPinion.name = 'minute_wheel_pinion';
minuteWheelPinion.position.y = 2.35;
minuteWheel.add(minuteWheelPinion);

registerPart(
  minuteWheel,
  new THREE.Vector3(minuteWheelPos.x, 0, minuteWheelPos.z),
  radialDir(minuteWheelPos.x, minuteWheelPos.z, 0.8),
  8
);

const hourWheel = new THREE.Group();
hourWheel.name = 'hour_wheel';

const hourWheelGear = new THREE.Mesh(
  createGearGeometry(45, motionModule, 0.12, 0, 0.55),
  goldMat
);
hourWheelGear.name = 'hour_wheel_gear';
hourWheelGear.position.y = 2.35;
hourWheel.add(hourWheelGear);

registerPart(
  hourWheel,
  new THREE.Vector3(centerPos.x, 0, centerPos.z),
  new THREE.Vector3(0, 1, 0),
  9
);

function createHand(
  name: string,
  pos: THREE.Vector3,
  y: number,
  length: number,
  width: number,
  tail: number,
  mat: THREE.Material
): THREE.Group {
  const shape = new THREE.Shape();
  shape.moveTo(-tail, -width * 0.5);
  shape.lineTo(length * 0.72, -width * 0.5);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.72, width * 0.5);
  shape.lineTo(-tail, width * 0.5);
  shape.closePath();

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.06,
    bevelEnabled: true,
    bevelSize: 0.015,
    bevelThickness: 0.015,
    bevelSegments: 1,
    steps: 1
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -0.03, 0);

  const group = new THREE.Group();
  group.name = name;

  const blade = new THREE.Mesh(geo, mat);
  blade.name = `${name}_blade`;
  group.add(blade);

  if (tail > 0.25) {
    const counterweight = new THREE.Mesh(
      new THREE.CylinderGeometry(width * 0.85, width * 0.85, 0.08, 16),
      mat
    );
    counterweight.name = `${name}_counterweight`;
    counterweight.position.set(-tail, 0, 0);
    group.add(counterweight);
  }

  group.position.set(pos.x, y, pos.z);
  registerPart(
    group,
    new THREE.Vector3(pos.x, y, pos.z),
    new THREE.Vector3(0, 1, 0),
    9
  );
  return group;
}

const minuteHand = createHand(
  'minute_hand',
  centerPos,
  2.75,
  8.0,
  0.42,
  0.9,
  bluedMat
);
rotators.push({ obj: minuteHand, key: 'minute', offset: -Math.PI / 2 });

const hourHand = createHand(
  'hour_hand',
  centerPos,
  2.55,
  5.8,
  0.58,
  0.8,
  bluedMat
);
rotators.push({ obj: hourHand, key: 'hour', offset: -Math.PI / 2 });

const secondHand = createHand(
  'second_hand',
  fourthPos,
  3.0,
  5.5,
  0.2,
  1.1,
  bluedMat
);
rotators.push({ obj: secondHand, key: 'second', offset: -Math.PI / 2 });

const barrelBridgeShape = roundedRectShapeXZ(0, 6.6, 8.5, 1.8, 0.6);
const barrelBridge = createBridgeMesh(
  'barrel_bridge',
  barrelBridgeShape,
  1.95,
  0.35
);

const trainBridgeShape = roundedRectShapeXZ(0.8, -4.0, 2.4, 9.0, 0.8);
addHole(trainBridgeShape, 0, 0, 1.0);
addHole(trainBridgeShape, thirdPos.x, thirdPos.z, 0.55);
addHole(trainBridgeShape, fourthPos.x, fourthPos.z, 0.55);
const trainBridge = createBridgeMesh(
  'train_bridge',
  trainBridgeShape,
  1.75,
  0.35
);

const escapeBridgeShape = roundedRectShapeXZ(
  escapePos.x,
  escapePos.z,
  3.0,
  2.0,
  0.6
);
addHole(escapeBridgeShape, escapePos.x, escapePos.z, 0.45);
const escapeBridge = createBridgeMesh(
  'escape_bridge',
  escapeBridgeShape,
  1.55,
  0.3
);

const palletBridgeShape = roundedRectShapeXZ(
  palletPos.x,
  palletPos.z,
  2.4,
  1.8,
  0.5
);
addHole(palletBridgeShape, palletPos.x, palletPos.z, 0.35);
const palletBridge = createBridgeMesh(
  'pallet_bridge',
  palletBridgeShape,
  1.55,
  0.3
);

const balanceCockShape = roundedRectShapeXZ(-11.0, -7.5, 5.5, 2.2, 0.8);
addHole(balanceCockShape, balancePos.x, balancePos.z, 0.65);
const balanceCock = createBridgeMesh(
  'balance_cock',
  balanceCockShape,
  1.9,
  0.35
);

const engraving = new THREE.Mesh(
  new THREE.PlaneGeometry(7.2, 1.8),
  new THREE.MeshStandardMaterial({
    map: engravingTex,
    transparent: true,
    depthWrite: false,
    roughness: 0.42,
    metalness: 0.65,
    polygonOffset: true,
    polygonOffsetFactor: -1
  })
);
engraving.name = 'engraving_text';
engraving.rotation.x = -Math.PI / 2;
registerPart(
  engraving,
  new THREE.Vector3(0, 2.14, 6.6),
  new THREE.Vector3(0, 1, 0),
  7
);

function createJewel(name: string, pos: THREE.Vector3, radius = 0.28): void {
  const group = new THREE.Group();
  group.name = name;

  const chaton = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 1.65, radius * 1.65, 0.12, 24),
    goldMat
  );
  chaton.name = `${name}_chaton`;
  group.add(chaton);

  const stone = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius, 0.16, 24),
    rubyMat
  );
  stone.name = `${name}_stone`;
  stone.position.y = 0.06;
  group.add(stone);

  registerPart(
    group,
    pos,
    radialDir(pos.x, pos.z, pos.y > 0 ? 0.8 : -0.5),
    4
  );
}

const jewelPositions: THREE.Vector3[] = [
  new THREE.Vector3(barrelPos.x, 2.15, barrelPos.z),
  new THREE.Vector3(barrelPos.x, -1.3, barrelPos.z),
  new THREE.Vector3(centerPos.x, 1.95, centerPos.z),
  new THREE.Vector3(centerPos.x, -1.3, centerPos.z),
  new THREE.Vector3(thirdPos.x, 1.95, thirdPos.z),
  new THREE.Vector3(thirdPos.x, -1.3, thirdPos.z),
  new THREE.Vector3(fourthPos.x, 1.95, fourthPos.z),
  new THREE.Vector3(fourthPos.x, -1.3, fourthPos.z),
  new THREE.Vector3(escapePos.x, 1.75, escapePos.z),
  new THREE.Vector3(escapePos.x, -1.3, escapePos.z),
  new THREE.Vector3(palletPos.x, 1.75, palletPos.z),
  new THREE.Vector3(palletPos.x, -1.3, palletPos.z),
  new THREE.Vector3(balancePos.x, 2.1, balancePos.z),
  new THREE.Vector3(balancePos.x, -1.3, balancePos.z),
  new THREE.Vector3(minuteWheelPos.x, 2.55, minuteWheelPos.z),
  new THREE.Vector3(centerPos.x, 2.55, centerPos.z),
  new THREE.Vector3(13.5, 1.05, 0)
];

for (let i = 0; i < jewelPositions.length; i++) {
  createJewel(`jewel_${i + 1}`, jewelPositions[i], i >= 14 ? 0.22 : 0.28);
}

function createScrew(
  name: string,
  pos: THREE.Vector3,
  radius = 0.38
): void {
  const group = new THREE.Group();
  group.name = name;

  const shaft = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 0.55, radius * 0.55, 0.5, 12),
    bluedMat
  );
  shaft.name = `${name}_shaft`;
  shaft.position.y = -0.15;
  group.add(shaft);

  const head = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius, 0.16, 24),
    bluedMat
  );
  head.name = `${name}_head`;
  group.add(head);

  const slot = new THREE.Mesh(
    new THREE.BoxGeometry(radius * 1.6, 0.03, radius * 0.18),
    blackMat
  );
  slot.name = `${name}_slot`;
  slot.position.y = 0.09;
  group.add(slot);

  registerPart(
    group,
    pos,
    radialDir(pos.x, pos.z, 0.8),
    5
  );
}

const screwPositions: THREE.Vector3[] = [
  new THREE.Vector3(3.6, 2.15, 6.6),
  new THREE.Vector3(-3.6, 2.15, 6.6),
  new THREE.Vector3(1.8, 1.95, -8.3),
  new THREE.Vector3(-0.2, 1.95, -8.3),
  new THREE.Vector3(-3.8, 1.75, -5.0),
  new THREE.Vector3(-6.3, 1.75, -6.0),
  new THREE.Vector3(-13.7, 2.1, -7.5),
  new THREE.Vector3(-9.0, 2.1, -8.5),
  new THREE.Vector3(0, 2.15, 7.2),
  new THREE.Vector3(2.4, 2.15, 5.9)
];

for (let i = 0; i < screwPositions.length; i++) {
  createScrew(`screw_${i + 1}`, screwPositions[i], i < 2 ? 0.42 : 0.34);
}

const crownGroup = new THREE.Group();
crownGroup.name = 'crown';

const crownBody = new THREE.Mesh(
  new THREE.CylinderGeometry(1.5, 1.5, 1.8, 32),
  steelMat
);
crownBody.name = 'crown_body';
crownBody.rotation.z = Math.PI / 2;
crownGroup.add(crownBody);

for (let i = 0; i < 16; i++) {
  const a = (i / 16) * Math.PI * 2;
  const ridge = new THREE.Mesh(
    new THREE.BoxGeometry(1.9, 0.11, 0.11),
    polishedSteelMat
  );
  ridge.name = `crown_ridge_${i + 1}`;
  ridge.position.set(0, Math.cos(a) * 1.55, Math.sin(a) * 1.55);
  ridge.rotation.x = a;
  crownGroup.add(ridge);
}

registerPart(
  crownGroup,
  new THREE.Vector3(20.0, 0.2, 0),
  new THREE.Vector3(1, 0.35, 0),
  10
);

const stem = new THREE.Mesh(
  new THREE.CylinderGeometry(0.25, 0.25, 7.5, 16),
  polishedSteelMat
);
stem.name = 'stem';
stem.rotation.z = Math.PI / 2;
registerPart(
  stem,
  new THREE.Vector3(16.25, 0.2, 0),
  new THREE.Vector3(1, 0.2, 0),
  9
);

const settingLever = new THREE.Mesh(
  new THREE.BoxGeometry(1.7, 0.32, 0.7),
  steelMat
);
settingLever.name = 'setting_lever';
registerPart(
  settingLever,
  new THREE.Vector3(13.5, 0.8, 0),
  new THREE.Vector3(0.8, 0.5, 0),
  7
);

addLabel('MAINSPRING BARREL', barrelGroup, new THREE.Vector3(0, 3.6, 7.9));
addLabel('CENTER WHEEL', centerWheel, new THREE.Vector3(0, 3.6, 0.8));
addLabel('THIRD WHEEL', thirdWheel, new THREE.Vector3(3.8, 3.4, -4.1));
addLabel('FOURTH WHEEL', fourthWheel, new THREE.Vector3(0, 3.4, -9.8));
addLabel('ESCAPE WHEEL', escapeWheel, new THREE.Vector3(-5.8, 3.4, -5.8));
addLabel('PALLET FORK', palletFork, new THREE.Vector3(-7.8, 3.2, -6.8));
addLabel('BALANCE', balanceWheel, new THREE.Vector3(-8.5, 3.4, -11.8));
addLabel('CROWN', crownGroup, new THREE.Vector3(20, 2.8, 0));
addLabel('RATCHET WHEEL', ratchetWheel, new THREE.Vector3(2.8, 3.2, 4.2));
addLabel('MAIN PLATE', mainPlate, new THREE.Vector3(-14.5, 2.5, 1.5));

const floor = new THREE.Mesh(
  new THREE.CircleGeometry(60, 64),
  new THREE.MeshStandardMaterial({
    color: 0x050608,
    roughness: 0.86,
    metalness: 0.1
  })
);
floor.name = 'studio_floor';
floor.rotation.x = -Math.PI / 2;
floor.position.y = -2.4;
floor.receiveShadow = true;
scene.add(floor);

scene.traverse((obj) => {
  const mesh = obj as THREE.Mesh;
  if (mesh.isMesh) {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
  }
});
floor.castShadow = false;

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

function updateTransforms(s: WatchState): void {
  for (const r of rotators) {
    r.obj.rotation.y = s[r.key] + r.offset;
  }

  cannonPinion.rotation.y = s.center + cannonOffset;
  minuteWheel.rotation.y = -s.center * (12 / 48) + minuteWheelOffset;
  hourWheel.rotation.y = s.hour + hourWheelOffset;

  const breathe = 1 + 0.028 * Math.sin(2 * Math.PI * 2.5 * s.t);
  hairspring.scale.set(breathe, 1, breathe);
  hairspring.rotation.y = s.balance * 0.12;
}

class Watch {
  t = 0;
  paused = false;
  parts: THREE.Object3D[];

  constructor(parts: THREE.Object3D[]) {
    this.parts = parts;
  }

  reset(): void {
    this.t = 0;
    updateTransforms(this.state());
  }

  step(dt: number): void {
    this.t += dt;
  }

  state(): WatchState {
    const t = this.t;
    const k = Math.floor(5 * t);
    const tau = k / 5;

    const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
    const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
    const escape = -k * ((2 * Math.PI) / 30);
    const fourth = (2 * Math.PI * tau) / 60;
    const third = -fourth * (TEETH.fourthPinion / TEETH.third);
    const center = (2 * Math.PI * tau) / 3600;
    const barrel = -center * (TEETH.centerPinion / TEETH.barrel);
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

  explode(f: number): void {
    const ff = THREE.MathUtils.clamp(f, 0, 1);

    for (const part of this.parts) {
      const base = part.userData.basePosition as THREE.Vector3;
      const dir = part.userData.explodeDir as THREE.Vector3;
      const distance = part.userData.explodeDistance as number;
      part.position.copy(base).addScaledVector(dir, ff * distance);
    }

    for (const label of labels) {
      const base = label.sprite.userData.basePosition as THREE.Vector3;
      const dir = label.target.userData.explodeDir as THREE.Vector3;
      const distance = label.target.userData.explodeDistance as number;
      label.sprite.position
        .copy(base)
        .addScaledVector(dir, ff * distance);
    }
  }
}

const watch = new Watch(parts);
(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

watch.explode(0);
updateTransforms(watch.state());

let explodeCurrent = 0;
let explodeTarget = 0;

const explodeButton = document.createElement('button');
explodeButton.textContent = 'Explode (E)';
explodeButton.style.cssText =
  'position:fixed;right:16px;bottom:16px;z-index:10;padding:10px 14px;border-radius:8px;border:1px solid rgba(255,255,255,0.25);background:rgba(20,24,30,0.82);color:#fff;font:14px Arial;cursor:pointer;backdrop-filter:blur(6px);';
document.body.appendChild(explodeButton);

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  explodeButton.textContent = explodeTarget > 0.5 ? 'Assemble (E)' : 'Explode (E)';
}

explodeButton.addEventListener('click', toggleExplode);

window.addEventListener('keydown', (event) => {
  if (event.repeat) return;
  if (event.key.toLowerCase() === 'e') {
    toggleExplode();
  }
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
});

let lastTime = performance.now();
let firstFrame = true;

renderer.setAnimationLoop((time) => {
  const dt = Math.min((time - lastTime) / 1000, 1 / 30);
  lastTime = time;

  if (!watch.paused) {
    watch.step(dt);
  }

  if (Math.abs(explodeCurrent - explodeTarget) > 0.0005) {
    explodeCurrent +=
      (explodeTarget - explodeCurrent) * Math.min(1, dt * 8.5);
    watch.explode(explodeCurrent);
  }

  updateTransforms(watch.state());
  controls.update();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```