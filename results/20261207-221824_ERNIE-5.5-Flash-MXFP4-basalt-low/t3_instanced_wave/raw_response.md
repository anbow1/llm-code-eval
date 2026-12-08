```ts
import * as THREE from 'three';

const GRID = 100;
const COUNT = GRID * GRID;
const SPACING = 1.05;
const CUBE_SIZE = 0.82;
const WAVE_K = 0.22;
const WAVE_SPEED = 2.4;
const WAVE_AMPLITUDE = 4.5;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x05070d);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  1000
);
camera.position.set(105, 92, 125);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const ambientLight = new THREE.AmbientLight(0xffffff, 0.65);
scene.add(ambientLight);

const directionalLight = new THREE.DirectionalLight(0xffffff, 2.2);
directionalLight.position.set(45, 90, 35);
scene.add(directionalLight);

const geometry = new THREE.BoxGeometry(CUBE_SIZE, CUBE_SIZE, CUBE_SIZE);
const material = new THREE.MeshStandardMaterial({
  roughness: 0.38,
  metalness: 0.12
});

const mesh = new THREE.InstancedMesh(geometry, material, COUNT);
mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
mesh.frustumCulled = false;
scene.add(mesh);

const dummy = new THREE.Object3D();
const color = new THREE.Color();

const positionsX = new Float32Array(COUNT);
const positionsZ = new Float32Array(COUNT);
const distances = new Float32Array(COUNT);

const half = (GRID - 1) * 0.5;

for (let i = 0; i < COUNT; i++) {
  const ix = i % GRID;
  const iz = Math.floor(i / GRID);
  const x = (ix - half) * SPACING;
  const z = (iz - half) * SPACING;

  positionsX[i] = x;
  positionsZ[i] = z;
  distances[i] = Math.sqrt(x * x + z * z);

  const nx = ix / (GRID - 1);
  const nz = iz / (GRID - 1);
  color.setHSL(0.58 + nx * 0.18 - nz * 0.08, 0.78, 0.42 + nz * 0.22);
  mesh.setColorAt(i, color);
}

if (mesh.instanceColor) {
  mesh.instanceColor.needsUpdate = true;
}

let firstFrame = true;

renderer.setAnimationLoop((time) => {
  const elapsed = time * 0.001;

  for (let i = 0; i < COUNT; i++) {
    const y = Math.sin(distances[i] * WAVE_K - elapsed * WAVE_SPEED) * WAVE_AMPLITUDE;
    dummy.position.set(positionsX[i], y, positionsZ[i]);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(1, 1, 1);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
  }

  mesh.instanceMatrix.needsUpdate = true;
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```