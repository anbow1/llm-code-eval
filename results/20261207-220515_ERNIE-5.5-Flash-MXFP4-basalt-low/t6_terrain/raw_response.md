```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87b7d9);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);
camera.position.set(24, 20, 26);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setClearColor(0x87b7d9, 1);
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.target.set(0, 0, 0);
controls.minDistance = 8;
controls.maxDistance = 80;
controls.maxPolarAngle = Math.PI / 2 - 0.05;
controls.update();

const ambientLight = new THREE.AmbientLight(0xffffff, 0.9);
scene.add(ambientLight);

const directionalLight = new THREE.DirectionalLight(0xffffff, 2.1);
directionalLight.position.set(12, 20, 8);
scene.add(directionalLight);

const GRID_SIZE = 128;
const TERRAIN_SIZE = 20;
const HALF_SIZE = TERRAIN_SIZE / 2;
const VERTEX_COUNT = GRID_SIZE * GRID_SIZE;

function terrainHeight(x: number, z: number): number {
  return (
    0.9 * Math.sin(x * 0.65) * Math.cos(z * 0.55) +
    0.7 * Math.sin((x + z) * 1.15) +
    0.4 * Math.cos(x * 1.9 - z * 1.6)
  );
}

const positions = new Float32Array(VERTEX_COUNT * 3);
const heights = new Float32Array(VERTEX_COUNT);
const indices: number[] = [];

let minHeight = Infinity;
let maxHeight = -Infinity;

for (let j = 0; j < GRID_SIZE; j++) {
  const z = -HALF_SIZE + (j / (GRID_SIZE - 1)) * TERRAIN_SIZE;

  for (let i = 0; i < GRID_SIZE; i++) {
    const x = -HALF_SIZE + (i / (GRID_SIZE - 1)) * TERRAIN_SIZE;
    const y = terrainHeight(x, z);
    const vertexIndex = j * GRID_SIZE + i;
    const offset = vertexIndex * 3;

    positions[offset] = x;
    positions[offset + 1] = y;
    positions[offset + 2] = z;

    heights[vertexIndex] = y;
    minHeight = Math.min(minHeight, y);
    maxHeight = Math.max(maxHeight, y);
  }
}

for (let j = 0; j < GRID_SIZE - 1; j++) {
  for (let i = 0; i < GRID_SIZE - 1; i++) {
    const a = j * GRID_SIZE + i;
    const b = a + 1;
    const c = a + GRID_SIZE;
    const d = c + 1;

    indices.push(a, c, b);
    indices.push(b, c, d);
  }
}

const colors = new Float32Array(VERTEX_COUNT * 3);
const lowColor = new THREE.Color(0x2f7d32);
const middleColor = new THREE.Color(0x8a5a2b);
const highColor = new THREE.Color(0xf5f5f5);
const vertexColor = new THREE.Color();
const heightRange = Math.max(maxHeight - minHeight, 0.0001);

for (let i = 0; i < VERTEX_COUNT; i++) {
  const t = (heights[i] - minHeight) / heightRange;

  if (t < 0.5) {
    vertexColor.copy(lowColor).lerp(middleColor, t * 2);
  } else {
    vertexColor.copy(middleColor).lerp(highColor, (t - 0.5) * 2);
  }

  const offset = i * 3;
  colors[offset] = vertexColor.r;
  colors[offset + 1] = vertexColor.g;
  colors[offset + 2] = vertexColor.b;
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
  roughness: 0.9,
  metalness: 0.0
});

const terrain = new THREE.Mesh(terrainGeometry, terrainMaterial);
scene.add(terrain);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__controls = controls;

function handleResize(): void {
  const width = window.innerWidth;
  const height = window.innerHeight;

  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height);
}

window.addEventListener('resize', handleResize);

const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const delta = clock.getDelta();
  controls.update(delta);
  renderer.render(scene, camera);

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```