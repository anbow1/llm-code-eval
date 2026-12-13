```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

document.body.style.margin = '0';
document.body.style.background = '#050505';
document.body.style.overflow = 'hidden';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050505);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 220);
camera.position.set(18, 42, 32);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(2, 1, 1);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 12;
controls.maxDistance = 110;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

const keyLight = new THREE.DirectionalLight(0xfff2e0, 3.2);
keyLight.position.set(18, 30, 20);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -26;
keyLight.shadow.camera.right = 26;
keyLight.shadow.camera.top = 26;
keyLight.shadow.camera.bottom = -26;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 110;
keyLight.shadow.bias = -0.0005;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbfd4ff, 1.2);
fillLight.position.set(-20, 18, -12);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0x9fc4ff, 2.2);
rimLight.position.set(-15, 20, -25);
scene.add(rimLight);

const hemi = new THREE.HemisphereLight(0xffffff, 0x111111, 0.25);
scene.add(hemi);

const ground = new THREE.Mesh(
  new THREE.CircleGeometry(38, 64),
  new THREE.MeshStandardMaterial({ color: 0x050505, roughness: 0.9, metalness: 0.1 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -2.0;
ground.receiveShadow = true;
scene.add(ground);

function makeCanvasTexture(draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void, w = 1024, h = 1024): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeGenevaTexture(): THREE.CanvasTexture {
  const tex = makeCanvasTexture((ctx, w, h) => {
    ctx.fillStyle = '#b08d57';
    ctx.fillRect(0, 0, w, h);
    ctx.save();
    ctx.translate(w / 2, h / 2);
    ctx.rotate(-Math.PI / 4);
    for (let x = -w * 1.5; x < w * 1.5; x += 64) {
      const grad = ctx.createLinearGradient(x, 0, x + 64, 0);
      grad.addColorStop(0, '#8a6a3f');
      grad.addColorStop(0.28, '#c9a86a');
      grad.addColorStop(0.55, '#e0c58c');
      grad.addColorStop(0.78, '#b08d57');
      grad.addColorStop(1, '#7a5a34');
      ctx.fillStyle = grad;
      ctx.fillRect(x, -h * 1.5, 64, h * 3);
    }
    ctx.restore();
    ctx.globalAlpha = 0.08;
    for (let i = 0; i < 2200; i++) {
      ctx.fillStyle = Math.random() > 0.5 ? '#ffffff' : '#000000';
      ctx.fillRect(Math.random() * w, Math.random() * h, 1, 1);
    }
    ctx.globalAlpha = 1;
  });
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2.2, 2.2);
  return tex;
}

function makePerlageTexture(): THREE.CanvasTexture {
  const tex = makeCanvasTexture((ctx, w, h) => {
    ctx.fillStyle = '#b9bcc2';
    ctx.fillRect(0, 0, w, h);
    const step = 58;
    for (let y = -step; y < h + step; y += step * 0.72) {
      for (let x = -step; x < w + step; x += step) {
        const ox = x + ((Math.round(y / (step * 0.72)) % 2) * step * 0.5);
        const grad = ctx.createRadialGradient(ox - 10, y - 10, 2, ox, y, step * 0.62);
        grad.addColorStop(0, '#e2e4e8');
        grad.addColorStop(0.45, '#c7c9ce');
        grad.addColorStop(0.8, '#92969d');
        grad.addColorStop(1, '#b9bcc2');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(ox, y, step * 0.58, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.globalAlpha = 0.06;
    for (let i = 0; i < 2600; i++) {
      ctx.fillStyle = Math.random() > 0.5 ? '#ffffff' : '#000000';
      ctx.fillRect(Math.random() * w, Math.random() * h, 1, 1);
    }
    ctx.globalAlpha = 1;
  });
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(3.2, 3.2);
  return tex;
}

function makeEngravingTexture(): THREE.CanvasTexture {
  return makeCanvasTexture((ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = 'bold 54px Arial, sans-serif';
    ctx.fillStyle = 'rgba(24, 18, 12, 0.92)';
    ctx.fillText('UNITAS 6497 17 JEWELS SWISS MADE', w / 2, h / 2);
    ctx.font = 'bold 20px Arial, sans-serif';
    ctx.fillStyle = 'rgba(255, 240, 210, 0.18)';
    ctx.fillText('UNITAS 6497 17 JEWELS SWISS MADE', w / 2 + 2, h / 2 + 2);
  }, 1024, 256);
}

const genevaTex = makeGenevaTexture();
const perlageTex = makePerlageTexture();
const engravingTex = makeEngravingTexture();

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, map: genevaTex, metalness: 1, roughness: 0.28,
  clearcoat: 0.25, clearcoatRoughness: 0.2, envMapIntensity: 1.2
});
const plateMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, map: perlageTex, metalness: 1, roughness: 0.32,
  clearcoat: 0.1, clearcoatRoughness: 0.3, envMapIntensity: 1.1
});
const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xc9ced6, metalness: 1, roughness: 0.18,
  clearcoat: 0.4, clearcoatRoughness: 0.15, envMapIntensity: 1.4
});
const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xd4af37, metalness: 1, roughness: 0.2,
  clearcoat: 0.4, clearcoatRoughness: 0.15, envMapIntensity: 1.3
});
const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x1b3a7a, metalness: 1, roughness: 0.2,
  clearcoat: 0.5, clearcoatRoughness: 0.15, envMapIntensity: 1.3
});
const hairspringMat = new THREE.MeshPhysicalMaterial({
  color: 0x2a4f8f, metalness: 1, roughness: 0.22,
  side: THREE.DoubleSide, envMapIntensity: 1.4
});
const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0x9b0010, metalness: 0, roughness: 0.08,
  transmission: 0.65, thickness: 0.4, ior: 1.76,
  clearcoat: 1, clearcoatRoughness: 0.05, transparent: true, opacity: 0.95
});
const blackMat = new THREE.MeshStandardMaterial({ color: 0x050505, roughness: 0.8, metalness: 0.2 });
const engravingMat = new THREE.MeshBasicMaterial({
  map: engravingTex, transparent: true, depthWrite: false,
  polygonOffset: true, polygonOffsetFactor: -1
});

const parts: THREE.Object3D[] = [];
const rot: Record<string, THREE.Object3D> = {};

function addPart(obj: THREE.Object3D): void {
  scene.add(obj);
  parts.push(obj);
}

function makeGearGeometry(
  teeth: number,
  pitchRadius: number,
  module: number,
  thickness: number,
  spokes: number,
  bore: number
): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  const rootR = Math.max(0.08, pitchRadius - module * 1.05);
  const tipR = pitchRadius + module * 0.85;
  const step = (Math.PI * 2) / teeth;
  const pts: THREE.Vector2[] = [];

  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    pts.push(new THREE.Vector2(Math.cos(a - step * 0.5) * rootR, Math.sin(a - step * 0.5) * rootR));
    pts.push(new THREE.Vector2(Math.cos(a - step * 0.25) * tipR, Math.sin(a - step * 0.25) * tipR));
    pts.push(new THREE.Vector2(Math.cos(a + step * 0.25) * tipR, Math.sin(a + step * 0.25) * tipR));
  }

  const first = pts[0] as THREE.Vector2;
  shape.moveTo(first.x, first.y);
  for (let i = 1; i < pts.length; i++) {
    const p = pts[i] as THREE.Vector2;
    shape.lineTo(p.x, p.y);
  }
  shape.closePath();

  if (bore > 0) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, bore, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }

  if (spokes > 0 && pitchRadius > 1.0) {
    const holeR = Math.min(pitchRadius * 0.22, (pitchRadius - bore) * 0.35);
    const ringR = pitchRadius * 0.55;
    for (let i = 0; i < spokes; i++) {
      const a = (i / spokes) * Math.PI * 2 + Math.PI / spokes;
      const hole = new THREE.Path();
      hole.absarc(Math.cos(a) * ringR, Math.sin(a) * ringR, holeR, 0, Math.PI * 2, true);
      shape.holes.push(hole);
    }
  }

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.012,
    bevelSize: 0.012,
    bevelSegments: 1,
    curveSegments: 10,
    steps: 1
  });
  geo.rotateX(-Math.PI / 2);
  geo.computeVertexNormals();
  return geo;
}

function addWheelPair(
  name: string,
  teeth: number,
  pinionTeeth: number,
  radius: number,
  pinionRadius: number,
  x: number,
  z: number,
  wheelY: number,
  pinionY: number,
  spokes: number,
  wheelMat: THREE.Material,
  pinionMat: THREE.Material
): { wheel: THREE.Mesh; pinion: THREE.Mesh } {
  const wheel = new THREE.Mesh(makeGearGeometry(teeth, radius, 0.1, 0.28, spokes, 0.12), wheelMat);
  wheel.name = name;
  wheel.position.set(x, wheelY, z);
  wheel.userData = { teeth, pinion: pinionTeeth, radius, pinionRadius };

  const pinion = new THREE.Mesh(makeGearGeometry(pinionTeeth, pinionRadius, 0.1, 0.34, 0, 0.07), pinionMat);
  pinion.name = name.replace('_wheel', '_pinion');
  pinion.position.set(x, pinionY, z);
  pinion.userData = { teeth: pinionTeeth, pinion: 0, radius: pinionRadius, pinionRadius: 0 };

  addPart(wheel);
  addPart(pinion);
  rot[wheel.name] = wheel;
  rot[pinion.name] = pinion;
  return { wheel, pinion };
}

function roundedRectShape(w: number, h: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  const x = -w / 2;
  const y = -h / 2;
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

function addHole(shape: THREE.Shape, x: number, y: number, r: number): void {
  const hole = new THREE.Path();
  hole.absarc(x, y, r, 0, Math.PI * 2, true);
  shape.holes.push(hole);
}

function makeBridge(name: string, shape: THREE.Shape, y: number, mat: THREE.Material): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.45,
    bevelEnabled: true,
    bevelThickness: 0.07,
    bevelSize: 0.07,
    bevelSegments: 2,
    curveSegments: 16,
    steps: 1
  });
  geo.rotateX(-Math.PI / 2);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = name;
  mesh.position.y = y;
  return mesh;
}

function createSpiralRibbon(
  turns: number,
  r0: number,
  r1: number,
  width: number,
  segments: number,
  material: THREE.Material
): { mesh: THREE.Mesh; update: (angle: number) => void } {
  const geo = new THREE.BufferGeometry();
  const count = (segments + 1) * 2;
  const positions = new Float32Array(count * 3);
  const uvs = new Float32Array(count * 2);
  const indices: number[] = [];

  for (let i = 0; i <= segments; i++) {
    const u = i / segments;
    for (let side = 0; side < 2; side++) {
      const idx = i * 2 + side;
      uvs[idx * 2] = u;
      uvs[idx * 2 + 1] = side;
    }
    if (i < segments) {
      const a = i * 2;
      const b = i * 2 + 1;
      const c = (i + 1) * 2;
      const d = (i + 1) * 2 + 1;
      indices.push(a, c, b, b, c, d);
    }
  }

  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  geo.setIndex(indices);

  const mesh = new THREE.Mesh(geo, material);

  const update = (angle: number): void => {
    const attr = geo.getAttribute('position') as THREE.BufferAttribute;
    for (let i = 0; i <= segments; i++) {
      const u = i / segments;
      const theta = turns * Math.PI * 2 * u + angle * (1 - u);
      const radius = r0 + (r1 - r0) * u;
      const w = width * (0.75 + 0.25 * u);
      for (let side = 0; side < 2; side++) {
        const rr = radius + (side === 0 ? -w * 0.5 : w * 0.5);
        attr.setXYZ(i * 2 + side, Math.cos(theta) * rr, 0, Math.sin(theta) * rr);
      }
    }
    attr.needsUpdate = true;
    geo.computeVertexNormals();
    geo.computeBoundingSphere();
  };

  update(0);
  return { mesh, update };
}

function makeHandGeometry(length: number, width: number, tail: number, thickness: number): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  shape.moveTo(-tail, -width * 0.5);
  shape.lineTo(length * 0.72, -width * 0.5);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.72, width * 0.5);
  shape.lineTo(-tail, width * 0.5);
  shape.lineTo(-tail * 0.75, 0);
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled: false });
  geo.rotateX(-Math.PI / 2);
  geo.computeVertexNormals();
  return geo;
}

function makeScrew(name: string, x: number, y: number, z: number, scale = 1): THREE.Group {
  const group = new THREE.Group();
  group.name = name;
  group.position.set(x, y, z);

  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.32 * scale, 0.32 * scale, 0.16 * scale, 20), bluedMat);
  head.name = name + '_head';
  head.position.y = 0.08 * scale;
  group.add(head);

  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.48 * scale, 0.04 * scale, 0.08 * scale), blackMat);
  slot.name = name + '_slot';
  slot.position.y = 0.17 * scale;
  group.add(slot);

  return group;
}

function makeJewel(name: string, x: number, y: number, z: number, scale = 1): THREE.Group {
  const group = new THREE.Group();
  group.name = name;
  group.position.set(x, y, z);

  const chaton = new THREE.Mesh(new THREE.TorusGeometry(0.22 * scale, 0.06 * scale, 8, 20), goldMat);
  chaton.name = name + '_chatons';
  chaton.rotation.x = Math.PI / 2;
  group.add(chaton);

  const ruby = new THREE.Mesh(new THREE.CylinderGeometry(0.16 * scale, 0.16 * scale, 0.08 * scale, 16), rubyMat);
  ruby.name = name + '_ruby';
  ruby.position.y = 0.02;
  group.add(ruby);

  return group;
}

function makeLabelSprite(text: string): THREE.Sprite {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = 'rgba(0, 0, 0, 0.68)';
  ctx.fillRect(8, 22, canvas.width - 16, 84);
  ctx.strokeStyle = 'rgba(230, 200, 140, 0.55)';
  ctx.lineWidth = 3;
  ctx.strokeRect(8, 22, canvas.width - 16, 84);
  ctx.font = 'bold 42px Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = '#f4e6c8';
  ctx.fillText(text, canvas.width / 2, canvas.height / 2 + 2);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.SpriteMaterial({
    map: tex, transparent: true, depthTest: false, depthWrite: false
  });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(4.2, 1.05, 1);
  sprite.center.set(0.5, 0);
  sprite.renderOrder = 20;
  return sprite;
}

const labels: { sprite: THREE.Sprite; target: THREE.Object3D; offset: THREE.Vector3 }[] = [];
function addLabel(text: string, target: THREE.Object3D, offset = new THREE.Vector3(0, 1.45, 0)): void {
  const sprite = makeLabelSprite(text);
  scene.add(sprite);
  labels.push({ sprite, target, offset });
}

const train = {
  barrel: { teeth: 72, pinion: 0, radius: 3.6, pinionRadius: 0 },
  center: { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 },
  third: { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 },
  fourth: { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 },
  escape: { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 }
};

const centerPos = new THREE.Vector2(0, 0);
const barrelPos = new THREE.Vector2(-4.2, 0);
const thirdPos = new THREE.Vector2(0, 4.5);
const fourthPos = new THREE.Vector2(4.25, 4.5);
const escapePos = new THREE.Vector2(8.65, 4.5);
const balancePos = new THREE.Vector2(8.5, -1.0);
const palletPos = new THREE.Vector2(8.7, 1.8);

const mainPlate = new THREE.Mesh(new THREE.CylinderGeometry(18.5, 18.5, 1.2, 128, 1, false), plateMat);
mainPlate.name = 'main_plate';
mainPlate.position.y = -1.2;
addPart(mainPlate);

const mainPlateRim = new THREE.Mesh(new THREE.TorusGeometry(18.2, 0.25, 10, 128), steelMat);
mainPlateRim.name = 'main_plate_rim';
mainPlateRim.rotation.x = Math.PI / 2;
mainPlateRim.position.y = -0.55;
addPart(mainPlateRim);

const barrelBridgeShape = roundedRectShape(9.5, 4.2, 0.8);
addHole(barrelBridgeShape, 0, 0, 0.7);
const barrelBridge = makeBridge('barrel_bridge', barrelBridgeShape, 2.55, brassMat);
barrelBridge.position.x = barrelPos.x;
barrelBridge.position.z = barrelPos.y;
addPart(barrelBridge);

const trainBridgeShape = roundedRectShape(10.5, 4.4, 0.8);
addHole(trainBridgeShape, thirdPos.x - 4.3, -(thirdPos.y - 4.5), 0.55);
addHole(trainBridgeShape, fourthPos.x - 4.3, -(fourthPos.y - 4.5), 0.55);
addHole(trainBridgeShape, escapePos.x - 4.3, -(escapePos.y - 4.5), 0.55);
const trainBridge = makeBridge('train_bridge', trainBridgeShape, 2.75, brassMat);
trainBridge.position.x = 4.3;
trainBridge.position.z = 4.5;
addPart(trainBridge);

const balanceCockShape = roundedRectShape(5.2, 3.2, 0.7);
addHole(balanceCockShape, balancePos.x - 9.2, -(balancePos.y + 1.0), 0.55);
const balanceCock = makeBridge('balance_cock', balanceCockShape, 2.75, brassMat);
balanceCock.position.x = 9.2;
balanceCock.position.z = -1.0;
addPart(balanceCock);

const palletBridgeShape = roundedRectShape(2.8, 2.8, 0.5);
addHole(palletBridgeShape, 0, 0, 0.4);
const palletBridge = makeBridge('pallet_bridge', palletBridgeShape, 2.65, brassMat);
palletBridge.position.x = palletPos.x;
palletBridge.position.z = palletPos.y;
addPart(palletBridge);

const engraving = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 1.5), engravingMat);
engraving.name = 'engraving';
engraving.rotation.x = -Math.PI / 2;
engraving.position.set(4.3, 3.22, 4.5);
addPart(engraving);

const secondsTrack = new THREE.Mesh(new THREE.TorusGeometry(2.8, 0.04, 6, 64), blackMat);
secondsTrack.name = 'seconds_track';
secondsTrack.rotation.x = Math.PI / 2;
secondsTrack.position.set(fourthPos.x, 2.55, fourthPos.y);
addPart(secondsTrack);

const barrel = new THREE.Mesh(makeGearGeometry(72, 3.6, 0.1, 0.35, 6, 0.12), brassMat);
barrel.name = 'mainspring_barrel';
barrel.position.set(barrelPos.x, 0.4, barrelPos.y);
barrel.userData = { teeth: 72, pinion: 0, radius: 3.6, pinionRadius: 0 };
const barrelRim = new THREE.Mesh(new THREE.TorusGeometry(3.35, 0.12, 8, 64), brassMat);
barrelRim.name = 'barrel_rim';
barrelRim.rotation.x = Math.PI / 2;
barrelRim.position.y = 0.2;
barrel.add(barrelRim);
addPart(barrel);
rot.mainspring_barrel = barrel;

const mainspring = createSpiralRibbon(5.5, 0.35, 3.2, 0.07, 260, hairspringMat);
mainspring.mesh.name = 'mainspring';
mainspring.mesh.position.set(barrelPos.x, 0.8, barrelPos.y);
addPart(mainspring.mesh);
rot.mainspring = mainspring.mesh;

const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 3.0, 20), steelMat);
arbor.name = 'arbor';
arbor.position.set(barrelPos.x, 1.5, barrelPos.y);
addPart(arbor);

const ratchet = new THREE.Mesh(makeGearGeometry(40, 2.0, 0.1, 0.3, 5, 0.15), steelMat);
ratchet.name = 'ratchet_wheel';
ratchet.position.set(barrelPos.x, 2.95, barrelPos.y);
addPart(ratchet);

const click = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.18, 0.45), steelMat);
click.name = 'click';
click.position.set(-2.2, 3.05, 1.2);
click.rotation.y = -0.5;
addPart(click);

const centerPair = addWheelPair('center_wheel', 80, 12, 4.0, 0.6, centerPos.x, centerPos.y, 0.9, 0.4, 5, steelMat, steelMat);
const thirdPair = addWheelPair('third_wheel', 75, 10, 3.75, 0.5, thirdPos.x, thirdPos.y, 1.4, 0.9, 5, steelMat, steelMat);
const fourthPair = addWheelPair('fourth_wheel', 80, 10, 4.0, 0.5, fourthPos.x, fourthPos.y, 1.9, 1.4, 5, steelMat, steelMat);
const escapePair = addWheelPair('escape_wheel', 15, 8, 0.75, 0.4, escapePos.x, escapePos.y, 2.3, 1.9, 0, steelMat, steelMat);

const palletGroup = new THREE.Group();
palletGroup.name = 'pallet_fork';
palletGroup.position.set(palletPos.x, 2.3, palletPos.y);
{
  const forkShape = new THREE.Shape();
  forkShape.moveTo(-0.18, -2.2);
  forkShape.lineTo(0.18, -2.2);
  forkShape.lineTo(0.18, -0.35);
  forkShape.lineTo(0.75, -0.35);
  forkShape.lineTo(0.75, 0.35);
  forkShape.lineTo(0.18, 0.35);
  forkShape.lineTo(0.18, 2.2);
  forkShape.lineTo(-0.18, 2.2);
  forkShape.lineTo(-0.18, 0.35);
  forkShape.lineTo(-0.75, 0.35);
  forkShape.lineTo(-0.75, -0.35);
  forkShape.lineTo(-0.18, -0.35);
  forkShape.closePath();
  const forkGeo = new THREE.ExtrudeGeometry(forkShape, { depth: 0.18, bevelEnabled: false });
  forkGeo.rotateX(-Math.PI / 2);
  const forkMesh = new THREE.Mesh(forkGeo, steelMat);
  forkMesh.name = 'pallet_fork_body';
  palletGroup.add(forkMesh);

  const stone1 = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.18, 0.32), rubyMat);
  stone1.name = 'pallet_stone_1';
  stone1.position.set(0, 0.1, -1.8);
  palletGroup.add(stone1);

  const stone2 = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.18, 0.32), rubyMat);
  stone2.name = 'pallet_stone_2';
  stone2.position.set(0, 0.1, 1.8);
  palletGroup.add(stone2);
}
addPart(palletGroup);
rot.pallet_fork = palletGroup;

const balanceGroup = new THREE.Group();
balanceGroup.name = 'balance_wheel';
balanceGroup.position.set(balancePos.x, 0.8, balancePos.y);
{
  const rim = new THREE.Mesh(new THREE.TorusGeometry(2.8, 0.18, 12, 64), steelMat);
  rim.name = 'balance_rim';
  rim.rotation.x = Math.PI / 2;
  balanceGroup.add(rim);

  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.5, 20), steelMat);
  hub.name = 'balance_hub';
  hub.position.y = 0.1;
  balanceGroup.add(hub);

  for (let i = 0; i < 3; i++) {
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.08, 0.12), steelMat);
    spoke.name = 'balance_spoke_' + (i + 1);
    spoke.position.y = 0.05;
    spoke.rotation.y = i * Math.PI / 3;
    balanceGroup.add(spoke);
  }

  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.45, 8), goldMat);
    screw.name = 'balance_screw_' + (i + 1);
    screw.position.set(Math.cos(a) * 2.8, 0, Math.sin(a) * 2.8);
    balanceGroup.add(screw);
  }
}
addPart(balanceGroup);
rot.balance_wheel = balanceGroup;

const hairspring = createSpiralRibbon(4.5, 0.35, 2.2, 0.035, 260, hairspringMat);
hairspring.mesh.name = 'hairspring';
hairspring.mesh.position.set(balancePos.x, 1.2, balancePos.y);
addPart(hairspring.mesh);
let hairspringUpdate: (angle: number) => void = hairspring.update;

const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 1.0, 12), steelMat);
stud.name = 'stud';
stud.position.set(balancePos.x + 2.2, 1.7, balancePos.y);
addPart(stud);

const crownGeo = new THREE.CylinderGeometry(1.1, 1.1, 1.4, 32);
crownGeo.rotateZ(Math.PI / 2);
const crown = new THREE.Mesh(crownGeo, steelMat);
crown.name = 'crown';
crown.position.set(20.0, 1.2, 0);
addPart(crown);

const stemGeo = new THREE.CylinderGeometry(0.22, 0.22, 4.0, 16);
stemGeo.rotateZ(Math.PI / 2);
const stem = new THREE.Mesh(stemGeo, steelMat);
stem.name = 'stem';
stem.position.set(17.8, 1.2, 0);
addPart(stem);

const settingLever = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.25, 0.6), steelMat);
settingLever.name = 'setting_lever';
settingLever.position.set(15.2, 1.2, -1.2);
settingLever.rotation.y = -0.3;
addPart(settingLever);

const cannonPinion = new THREE.Mesh(makeGearGeometry(15, 0.75, 0.1, 0.3, 0, 0.12), steelMat);
cannonPinion.name = 'cannon_pinion';
cannonPinion.position.set(0, 2.8, 0);
addPart(cannonPinion);
rot.cannon_pinion = cannonPinion;

const minuteWheel = new THREE.Mesh(makeGearGeometry(45, 2.25, 0.1, 0.26, 5, 0.12), steelMat);
minuteWheel.name = 'minute_wheel';
minuteWheel.position.set(3.0, 2.8, 0);
addPart(minuteWheel);
rot.minute_wheel = minuteWheel;

const minuteWheelPinion = new THREE.Mesh(makeGearGeometry(12, 0.6, 0.1, 0.32, 0, 0.08), steelMat);
minuteWheelPinion.name = 'minute_wheel_pinion';
minuteWheelPinion.position.set(3.0, 3.2, 0);
addPart(minuteWheelPinion);
rot.minute_wheel_pinion = minuteWheelPinion;

const hourWheel = new THREE.Mesh(makeGearGeometry(48, 2.4, 0.1, 0.24, 0, 1.2), steelMat);
hourWheel.name = 'hour_wheel';
hourWheel.position.set(0, 3.2, 0);
addPart(hourWheel);
rot.hour_wheel = hourWheel;

const minuteHand = new THREE.Mesh(makeHandGeometry(6.2, 0.22, 1.2, 0.08), bluedMat);
minuteHand.name = 'minute_hand';
minuteHand.position.set(0, 3.8, 0);
addPart(minuteHand);
rot.minute_hand = minuteHand;

const hourHand = new THREE.Mesh(makeHandGeometry(4.2, 0.3, 1.0, 0.08), bluedMat);
hourHand.name = 'hour_hand';
hourHand.position.set(0, 3.6, 0);
addPart(hourHand);
rot.hour_hand = hourHand;

const secondHand = new THREE.Mesh(makeHandGeometry(4.2, 0.12, 0.8, 0.06), bluedMat);
secondHand.name = 'second_hand';
secondHand.position.set(fourthPos.x, 2.6, fourthPos.y);
addPart(secondHand);
rot.second_hand = secondHand;

const jewelPositions: [number, number, number, number][] = [
  [barrelPos.x, 3.25, barrelPos.y, 0.9],
  [barrelPos.x, 0.1, barrelPos.y, 0.9],
  [0, 1.25, 0, 1.0],
  [0, 0.15, 0, 0.9],
  [thirdPos.x, 1.75, thirdPos.y, 0.9],
  [thirdPos.x, 0.65, thirdPos.y, 0.8],
  [fourthPos.x, 2.25, fourthPos.y, 1.0],
  [fourthPos.x, 1.15, fourthPos.y, 0.8],
  [escapePos.x, 2.65, escapePos.y, 0.7],
  [escapePos.x, 1.65, escapePos.y, 0.7],
  [palletPos.x, 2.55, palletPos.y, 0.8],
  [balancePos.x, 2.1, balancePos.y, 1.0],
  [balancePos.x, 0.2, balancePos.y, 1.0],
  [0, 3.1, 0, 0.8],
  [3.0, 3.1, 0, 0.8],
  [0, 3.5, 0, 0.8],
  [-2.2, 3.05, 1.2, 0.7]
];

for (let i = 0; i < jewelPositions.length; i++) {
  const p = jewelPositions[i] as [number, number, number, number];
  const jewel = makeJewel('jewel_' + (i + 1), p[0], p[1], p[2], p[3]);
  addPart(jewel);
}

const screwData: [number, number, number, number][] = [
  [-8.0, 3.0, -1.5, 1.0],
  [-0.5, 3.0, 1.5, 1.0],
  [0.0, 3.2, 2.5, 0.9],
  [8.5, 3.2, 6.5, 0.9],
  [11.0, 3.2, -1.0, 1.0],
  [7.5, 3.05, 2.8, 0.8],
  [14.0, -0.45, 8.0, 1.1],
  [-12.0, -0.45, -6.0, 1.1]
];

for (let i = 0; i < screwData.length; i++) {
  const p = screwData[i] as [number, number, number, number];
  const screw = makeScrew('screw_' + (i + 1), p[0], p[1], p[2], p[3]);
  addPart(screw);
}

addLabel('MAINSPRING BARREL', barrel, new THREE.Vector3(-1.8, 1.8, 0));
addLabel('CENTER WHEEL', centerPair.wheel, new THREE.Vector3(0, 1.5, 0));
addLabel('THIRD WHEEL', thirdPair.wheel, new THREE.Vector3(0, 1.5, 0));
addLabel('FOURTH WHEEL', fourthPair.wheel, new THREE.Vector3(0, 1.5, 0));
addLabel('ESCAPE WHEEL', escapePair.wheel, new THREE.Vector3(0, 1.5, 0));
addLabel('PALLET FORK', palletGroup, new THREE.Vector3(0, 1.4, 0));
addLabel('BALANCE', balanceGroup, new THREE.Vector3(0, 1.5, 0));
addLabel('BALANCE COCK', balanceCock, new THREE.Vector3(0, 1.2, 0));
addLabel('CROWN', crown, new THREE.Vector3(0, 1.4, 0));
addLabel('TRAIN BRIDGE', trainBridge, new THREE.Vector3(0, 1.2, 0));
addLabel('MAIN PLATE', mainPlate, new THREE.Vector3(0, 1.2, 0));

let explodeCurrent = 0;
let explodeTarget = 0;

function applyExplode(f: number): void {
  const clamped = Math.max(0, Math.min(1, f));
  explodeCurrent = clamped;
  explodeTarget = clamped;
  for (const part of parts) {
    const assembled = part.userData.assembled as THREE.Vector3;
    const offset = part.userData.explodeOffset as THREE.Vector3;
    part.position.copy(assembled).addScaledVector(offset, clamped);
  }
}

const explodeCenter = new THREE.Vector3(1.5, 0, 0.5);
parts.forEach((part, index) => {
  part.userData.assembled = part.position.clone();
  const radial = new THREE.Vector3(part.position.x - explodeCenter.x, 0, part.position.z - explodeCenter.z);
  if (radial.lengthSq() < 0.04) {
    const a = index * 2.399963;
    radial.set(Math.cos(a), 0, Math.sin(a)).multiplyScalar(0.6);
  }
  radial.normalize();
  const lift = 2.0 + (index % 7) * 1.1;
  const offset = radial.multiplyScalar(7.5 + (index % 4) * 1.2).add(new THREE.Vector3(0, lift, 0));
  part.userData.explodeOffset = offset;
});

applyExplode(0);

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

function reset(): void {
  simTime = 0;
  for (const key of Object.keys(rot)) {
    const obj = rot[key];
    if (obj) obj.rotation.y = 0;
  }
  hairspringUpdate(0);
}

function step(dt: number): void {
  if (Number.isFinite(dt) && dt > 0) simTime += dt;
}

function state(): WatchState {
  const t = simTime;
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * 2 * Math.PI / 30;
  const fourth = 2 * Math.PI * tau / 60;
  const third = -fourth * train.fourth.pinion / train.third.teeth;
  const center = 2 * Math.PI * tau / 3600;
  const barrel = -center * train.center.pinion / train.barrel.teeth;
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

function setRot(name: string, angle: number): void {
  const obj = rot[name];
  if (obj) obj.rotation.y = angle;
}

function applyState(s: WatchState): void {
  setRot('mainspring_barrel', s.barrel);
  setRot('mainspring', s.barrel * 0.1);
  setRot('center_wheel', s.center);
  setRot('center_pinion', s.center);
  setRot('third_wheel', s.third);
  setRot('third_pinion', s.third);
  setRot('fourth_wheel', s.fourth);
  setRot('fourth_pinion', s.fourth);
  setRot('escape_wheel', s.escape);
  setRot('escape_pinion', s.escape);
  setRot('pallet_fork', s.pallet);
  setRot('balance_wheel', s.balance);
  hairspringUpdate(s.balance);
  setRot('cannon_pinion', s.minute);
  setRot('minute_wheel', -s.minute / 3);
  setRot('minute_wheel_pinion', -s.minute / 3);
  setRot('hour_wheel', s.hour);
  setRot('minute_hand', s.minute);
  setRot('hour_hand', s.hour);
  setRot('second_hand', s.second);
}

const watch = {
  parts,
  paused: false,
  reset,
  step,
  state,
  explode: applyExplode
};

(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ready = false;

function updateLabels(): void {
  for (const l of labels) {
    l.sprite.position.copy(l.target.position).add(l.offset);
  }
}

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  explodeButton.textContent = explodeTarget > 0.5 ? 'Assemble (E)' : 'Explode (E)';
}

function updateExplodeAnimation(dt: number): void {
  const diff = explodeTarget - explodeCurrent;
  if (Math.abs(diff) > 0.0001) {
    const dir = Math.sign(diff);
    explodeCurrent += dir * Math.min(Math.abs(diff), dt * 1.8);
    applyExplode(explodeCurrent);
  }
}

const explodeButton = document.createElement('button');
explodeButton.textContent = 'Explode (E)';
explodeButton.style.cssText =
  'position:fixed;top:16px;left:16px;z-index:100;padding:10px 16px;border:1px solid #8a6a3f;' +
  'border-radius:8px;background:rgba(20,18,15,0.88);color:#f4e6c8;font:600 14px Arial,sans-serif;cursor:pointer;';
explodeButton.addEventListener('click', toggleExplode);
document.body.appendChild(explodeButton);

const pauseButton = document.createElement('button');
pauseButton.textContent = 'Pause';
pauseButton.style.cssText =
  'position:fixed;top:16px;left:150px;z-index:100;padding:10px 16px;border:1px solid #8a6a3f;' +
  'border-radius:8px;background:rgba(20,18,15,0.88);color:#f4e6c8;font:600 14px Arial,sans-serif;cursor:pointer;';
pauseButton.addEventListener('click', () => {
  watch.paused = !watch.paused;
  pauseButton.textContent = watch.paused ? 'Resume' : 'Pause';
});
document.body.appendChild(pauseButton);

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === 'e' || event.key === 'E') toggleExplode();
  if (event.key === ' ') {
    event.preventDefault();
    watch.paused = !watch.paused;
    pauseButton.textContent = watch.paused ? 'Resume' : 'Pause';
  }
});

window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
});

scene.traverse((obj) => {
  if ((obj as THREE.Mesh).isMesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bokehPass = new BokehPass(scene, camera, {
  focus: 48,
  aperture: 0.00008,
  maxblur: 0.008
});
composer.addPass(bokehPass);
composer.addPass(new OutputPass());

const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 1 / 30);
  if (!watch.paused) watch.step(dt);

  const s = watch.state();
  applyState(s);
  updateLabels();
  updateExplodeAnimation(dt);
  controls.update();
  composer.render();

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```