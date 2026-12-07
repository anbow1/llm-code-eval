```ts
import * as THREE from 'three';

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(
  45,
  window.innerWidth / window.innerHeight,
  0.1,
  2000
);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(window.devicePixelRatio);
renderer.setSize(window.innerWidth, window.innerHeight);
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const GRID_SIZE = 30;
const SPACING = 1.0;
const BOX_SIZE = 0.8;
const HALF_EXTENT = ((GRID_SIZE - 1) * SPACING + BOX_SIZE) / 2;
const MARGIN = 1.15;

function updateCameraForViewport(): void {
  const aspect = window.innerWidth / window.innerHeight;
  camera.aspect = aspect;

  const verticalFit =
    (HALF_EXTENT * MARGIN) / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  const horizontalFit = verticalFit / aspect;
  const distance = Math.max(verticalFit, horizontalFit);

  camera.position.set(0, 0, distance);
  camera.lookAt(0, 0, 0);
  camera.updateProjectionMatrix();
}

updateCameraForViewport();

const geometry = new THREE.BoxGeometry(BOX_SIZE, BOX_SIZE, BOX_SIZE);
const material = new THREE.MeshBasicMaterial({
  color: 0xffffff,
  toneMapped: false
});

const mesh = new THREE.InstancedMesh(geometry, material, GRID_SIZE * GRID_SIZE);
mesh.instanceMatrix.setUsage(THREE.StaticDrawUsage);

const dummy = new THREE.Object3D();
const gray = new THREE.Color(0x808080);
const red = new THREE.Color(0xff0000);
const instanceStates = new Uint8Array(GRID_SIZE * GRID_SIZE);

let index = 0;
for (let row = 0; row < GRID_SIZE; row++) {
  for (let col = 0; col < GRID_SIZE; col++) {
    const x = (col - (GRID_SIZE - 1) / 2) * SPACING;
    const y = (row - (GRID_SIZE - 1) / 2) * SPACING;

    dummy.position.set(x, y, 0);
    dummy.updateMatrix();
    mesh.setMatrixAt(index, dummy.matrix);
    mesh.setColorAt(index, gray);
    index++;
  }
}

mesh.instanceMatrix.needsUpdate = true;
if (mesh.instanceColor) {
  mesh.instanceColor.needsUpdate = true;
}

scene.add(mesh);

const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
const canvas = renderer.domElement;

function onClick(event: MouseEvent): void {
  const rect = canvas.getBoundingClientRect();

  pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;

  raycaster.setFromCamera(pointer, camera);
  const intersections = raycaster.intersectObject(mesh, false);

  if (intersections.length === 0) {
    return;
  }

  const instanceId = intersections[0].instanceId;
  if (instanceId === undefined) {
    return;
  }

  instanceStates[instanceId] = instanceStates[instanceId] === 0 ? 1 : 0;
  mesh.setColorAt(instanceId, instanceStates[instanceId] === 0 ? gray : red);

  if (mesh.instanceColor) {
    mesh.instanceColor.needsUpdate = true;
  }
}

canvas.addEventListener('click', onClick);

window.addEventListener('resize', () => {
  renderer.setSize(window.innerWidth, window.innerHeight);
  updateCameraForViewport();
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__mesh = mesh;
(window as any).__ready = false;

let firstFrame = true;
renderer.setAnimationLoop(() => {
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```