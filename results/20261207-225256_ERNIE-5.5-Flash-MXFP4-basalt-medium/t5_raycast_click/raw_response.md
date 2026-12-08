```ts
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x111111);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  100
);
camera.position.set(0, 0, 16);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const ambientLight = new THREE.AmbientLight(0xffffff, 1.2);
scene.add(ambientLight);

const directionalLight = new THREE.DirectionalLight(0xffffff, 2.0);
directionalLight.position.set(6, 8, 12);
scene.add(directionalLight);

type CubeMesh = THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>;

const cubes: CubeMesh[] = [];
const geometry = new THREE.BoxGeometry(1, 1, 1);
const gridSize = 5;
const spacing = 1.35;
const center = (gridSize - 1) / 2;

for (let row = 0; row < gridSize; row++) {
  for (let col = 0; col < gridSize; col++) {
    const material = new THREE.MeshStandardMaterial({
      color: 0x4488ff,
      roughness: 0.45,
      metalness: 0.08
    });

    const cube = new THREE.Mesh(geometry, material);
    cube.position.set(
      (col - center) * spacing,
      (center - row) * spacing,
      0
    );

    scene.add(cube);
    cubes.push(cube);
  }
}

const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
let selectedCube: CubeMesh | null = null;

function clearSelection(): void {
  if (selectedCube !== null) {
    selectedCube.material.color.setHex(0x4488ff);
    selectedCube = null;
  }
}

function handlePointerDown(event: PointerEvent): void {
  if (event.button !== 0) {
    return;
  }

  const rect = renderer.domElement.getBoundingClientRect();

  pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;

  raycaster.setFromCamera(pointer, camera);

  const intersections = raycaster.intersectObjects(cubes, false);

  if (intersections.length > 0) {
    const hitCube = intersections[0].object as CubeMesh;

    if (selectedCube !== hitCube) {
      clearSelection();
      selectedCube = hitCube;
      selectedCube.material.color.setHex(0xff0000);
    }
  } else {
    clearSelection();
  }
}

renderer.domElement.addEventListener('pointerdown', handlePointerDown);

function handleResize(): void {
  const width = window.innerWidth;
  const height = window.innerHeight;

  camera.aspect = width / height;
  camera.updateProjectionMatrix();

  renderer.setSize(width, height);
}

window.addEventListener('resize', handleResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ready = false;

let firstFrameRendered = false;

renderer.setAnimationLoop(() => {
  renderer.render(scene, camera);

  if (!firstFrameRendered) {
    firstFrameRendered = true;
    (window as any).__ready = true;
  }
});
```