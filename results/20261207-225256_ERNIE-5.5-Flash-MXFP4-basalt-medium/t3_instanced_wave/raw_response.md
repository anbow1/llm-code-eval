```ts
import * as THREE from 'three';

const GRID_SIZE = 100;
const COUNT = GRID_SIZE * GRID_SIZE;
const SPACING = 1;
const CUBE_SIZE = 0.55;
const WAVE_K = 0.32;
const WAVE_SPEED = 2.2;
const WAVE_AMPLITUDE = 3.2;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b1020);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  1000
);
camera.position.set(85, 75, 85);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = "block";
document.body.style.margin = "0";
document.body.style.overflow = "hidden";
document.body.appendChild(renderer.domElement);

const ambientLight = new THREE.AmbientLight(0xffffff, 0.8);
scene.add(ambientLight);

const directionalLight = new THREE.DirectionalLight(0xffffff, 2.2);
directionalLight.position.set(45, 85, 25);
scene.add(directionalLight);
scene.add(directionalLight.target);

const geometry = new THREE.BoxGeometry(CUBE_SIZE, CUBE_SIZE, CUBE_SIZE);
const material = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.55,
  metalness: 0.15
});

const mesh = new THREE.InstancedMesh(geometry, material, COUNT);
mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
mesh.frustumCulled = false;
scene.add(mesh);

const positions = new Float32Array(COUNT * 2);
const distances = new Float32Array(COUNT);
const color = new THREE.Color();
const half = (GRID_SIZE - 1) * 0.5;

for (let i = 0; i < COUNT; i++) {
  const ix = i % GRID_SIZE;
  const iz = Math.floor(i / GRID_SIZE);
  const x = (ix - half) * SPACING;
  const z = (iz - half) * SPACING;

  positions[i * 2] = x;
  positions[i * 2 + 1] = z;
  distances[i] = Math.sqrt(x * x + z * z);

  const u = ix / (GRID_SIZE - 1);
  const v = iz / (GRID_SIZE - 1);
  color.setHSL(0.55 + 0.3 * u, 0.8, 0.35 + 0.35 * v);
  mesh.setColorAt(i, color);
}

if (mesh.instanceColor !== null) {
  mesh.instanceColor.needsUpdate = true;
}

const dummy = new THREE.Object3D();
dummy.scale.set(1, 1, 1);

const clock = new THREE.Clock();
let hasRenderedFirstFrame = false;

function animate(): void {
  const elapsed = clock.getElapsedTime();

  for (let i = 0; i < COUNT; i++) {
    const x = positions[i * 2];
    const z = positions[i * 2 + 1];
    const y =
      Math.sin(distances[i] * WAVE_K - elapsed * WAVE_SPEED) * WAVE_AMPLITUDE;

    dummy.position.set(x, y, z);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
  }

  mesh.instanceMatrix.needsUpdate = true;

  renderer.render(scene, camera);

  if (!hasRenderedFirstFrame) {
    hasRenderedFirstFrame = true;
    (window as any).__ready = true;
  }
}

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener("resize", onResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

renderer.setAnimationLoop(animate);
```