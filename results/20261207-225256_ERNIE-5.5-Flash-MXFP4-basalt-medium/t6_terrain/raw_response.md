```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87b7d8);

const camera = new THREE.PerspectiveCamera(
  45,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);
camera.position.set(20, 18, 22);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.target.set(0, 0, 0);
controls.minDistance = 8;
controls.maxDistance = 70;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

const ambientLight = new THREE.AmbientLight(0xffffff, 0.85);
scene.add(ambientLight);

const directionalLight = new THREE.DirectionalLight(0xffffff, 2.2);
directionalLight.position.set(12, 20, 8);
scene.add(directionalLight);

const GRID_SIZE = 128;
const TERRAIN_SIZE = 20;
const HALF_SIZE = TERRAIN_SIZE * 0.5;

function terrainHeight(x: number, z: number): number {
  return (
    Math.sin(x * 0.7) * Math.cos(z * 0.6) * 1.0 +
    Math.sin((x + z) * 1.25) * 0.6 +
    Math.cos(x * 2.1 - z * 1.7) * 0.4
  );
}

const positions: number[] = [];
const heights: number[] = [];
const indices: number[] = [];

for (let row = 0; row < GRID_SIZE; row++) {
  const z = -HALF_SIZE + (row / (GRID_SIZE - 1)) * TERRAIN_SIZE;

  for (let col = 0; col < GRID_SIZE; col++) {
    const x = -HALF_SIZE + (col / (GRID_SIZE - 1)) * TERRAIN_SIZE;
    const y = terrainHeight(x, z);

    positions.push(x, y, z);
    heights.push(y);
  }
}

for (let row = 0; row < GRID_SIZE - 1; row++) {
  for (let col = 0; col < GRID_SIZE - 1; col++) {
    const p00 = row * GRID_SIZE + col;
    const p10 = p00 + 1;
    const p01 = p00 + GRID_SIZE;
    const p11 = p01 + 1;

    indices.push(p00, p01, p10);
    indices.push(p10, p01, p11);
  }
}

let minHeight = Infinity;
let maxHeight = -Infinity;

for (const height of heights) {
  if (height < minHeight) minHeight = height;
  if (height > maxHeight) maxHeight = height;
}

const heightRange = maxHeight - minHeight || 1;
const colors: number[] = [];

const lowColor = new THREE.Color(0x2f7d32);
const middleColor = new THREE.Color(0x8b5a2b);
const highColor = new THREE.Color(0xf5f5f0);
const vertexColor = new THREE.Color();

for (const height of heights) {
  const t = (height - minHeight) / heightRange;

  if (t < 0.5) {
    vertexColor.copy(lowColor).lerp(middleColor, t * 2);
  } else {
    vertexColor.copy(middleColor).lerp(highColor, (t - 0.5) * 2);
  }

  colors.push(vertexColor.r, vertexColor.g, vertexColor.b);
}

const terrainGeometry = new THREE.BufferGeometry();
terrainGeometry.setAttribute(
  'position',
  new THREE.Float32BufferAttribute(positions, 3)
);
terrainGeometry.setAttribute(
  'color',
  new THREE.Float32BufferAttribute(colors, 3)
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

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__controls = controls;

function onWindowResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onWindowResize);

const clock = new THREE.Clock();
let firstFrameRendered = false;

renderer.setAnimationLoop(() => {
  const delta = clock.getDelta();
  const elapsed = clock.elapsedTime;

  controls.update(delta);

  directionalLight.position.x = 12 + Math.sin(elapsed * 0.15) * 2;
  directionalLight.position.z = 8 + Math.cos(elapsed * 0.12) * 2;

  renderer.render(scene, camera);

  if (!firstFrameRendered) {
    firstFrameRendered = true;
    (window as any).__ready = true;
  }
});
```