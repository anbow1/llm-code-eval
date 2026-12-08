```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87b7d9);

const camera = new THREE.PerspectiveCamera(
  45,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);
camera.position.set(17, 15, 19);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.target.set(0, 0, 0);
controls.minDistance = 5;
controls.maxDistance = 70;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

const ambientLight = new THREE.AmbientLight(0xffffff, 1.15);
scene.add(ambientLight);

const directionalLight = new THREE.DirectionalLight(0xfff4e0, 2.6);
directionalLight.position.set(12, 20, 8);
scene.add(directionalLight);

const GRID_VERTICES = 128;
const TERRAIN_SIZE = 20;
const HALF_SIZE = TERRAIN_SIZE / 2;
const CELL_COUNT = GRID_VERTICES - 1;

const positions: number[] = [];
const colors: number[] = [];
const indices: number[] = [];
const heights: number[] = [];

function terrainHeight(x: number, z: number): number {
  return (
    Math.sin(x * 0.75) * 0.9 +
    Math.cos(z * 1.05) * 0.7 +
    Math.sin((x + z) * 1.65) * 0.45
  );
}

for (let iz = 0; iz < GRID_VERTICES; iz++) {
  const z = -HALF_SIZE + (iz / CELL_COUNT) * TERRAIN_SIZE;

  for (let ix = 0; ix < GRID_VERTICES; ix++) {
    const x = -HALF_SIZE + (ix / CELL_COUNT) * TERRAIN_SIZE;
    const y = terrainHeight(x, z);

    positions.push(x, y, z);
    heights.push(y);
  }
}

let minHeight = Infinity;
let maxHeight = -Infinity;

for (const height of heights) {
  if (height < minHeight) minHeight = height;
  if (height > maxHeight) maxHeight = height;
}

const heightRange = maxHeight - minHeight || 1;
const lowColor = new THREE.Color(0x2f7d32);
const middleColor = new THREE.Color(0x8a5a3b);
const highColor = new THREE.Color(0xffffff);
const tempColor = new THREE.Color();

for (let i = 0; i < heights.length; i++) {
  const t = (heights[i] - minHeight) / heightRange;

  if (t < 0.5) {
    tempColor.copy(lowColor).lerp(middleColor, t * 2);
  } else {
    tempColor.copy(middleColor).lerp(highColor, (t - 0.5) * 2);
  }

  colors.push(tempColor.r, tempColor.g, tempColor.b);
}

for (let iz = 0; iz < CELL_COUNT; iz++) {
  for (let ix = 0; ix < CELL_COUNT; ix++) {
    const a = iz * GRID_VERTICES + ix;
    const b = a + 1;
    const c = a + GRID_VERTICES;
    const d = c + 1;

    indices.push(a, c, b);
    indices.push(b, c, d);
  }
}

const terrainGeometry = new THREE.BufferGeometry();
terrainGeometry.setAttribute(
  'position',
  new THREE.BufferAttribute(new Float32Array(positions), 3)
);
terrainGeometry.setAttribute(
  'color',
  new THREE.BufferAttribute(new Float32Array(colors), 3)
);
terrainGeometry.setIndex(indices);
terrainGeometry.computeVertexNormals();

const terrainMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.92,
  metalness: 0.0
});

const terrain = new THREE.Mesh(terrainGeometry, terrainMaterial);
scene.add(terrain);

function onWindowResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onWindowResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__controls = controls;

let firstFrameRendered = false;

renderer.setAnimationLoop(() => {
  controls.update();
  renderer.render(scene, camera);

  if (!firstFrameRendered) {
    firstFrameRendered = true;
    (window as any).__ready = true;
  }
});
```