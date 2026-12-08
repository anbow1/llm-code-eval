```ts
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x111111);

const camera = new THREE.PerspectiveCamera(
  45,
  window.innerWidth / window.innerHeight,
  0.1,
  100
);
camera.position.set(0, 0, 9.5);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const ambientLight = new THREE.AmbientLight(0xffffff, 1.4);
scene.add(ambientLight);

const directionalLight = new THREE.DirectionalLight(0xffffff, 2.2);
directionalLight.position.set(5, 7, 10);
scene.add(directionalLight);

const cubeGeometry = new THREE.BoxGeometry(0.8, 0.8, 0.8);
const cubes: THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>[] = [];

for (let row = 0; row < 5; row++) {
  for (let col = 0; col < 5; col++) {
    const material = new THREE.MeshStandardMaterial({
      color: 0x4488ff,
      roughness: 0.45,
      metalness: 0.05
    });

    const cube = new THREE.Mesh(cubeGeometry, material);
    cube.position.set((col - 2) * 1.0, (row - 2) * 1.0, 0);
    scene.add(cube);
    cubes.push(cube);
  }
}

const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
let selectedCube: THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial> | null = null;

function clearSelection(): void {
  if (selectedCube !== null) {
    selectedCube.material.color.setHex(0x4488ff);
    selectedCube = null;
  }
}

function onClick(event: MouseEvent): void {
  const rect = renderer.domElement.getBoundingClientRect();
  if (rect.width === 0 || rect.height === 0) return;

  pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;

  raycaster.setFromCamera(pointer, camera);
  const intersections = raycaster.intersectObjects(cubes, false);

  if (intersections.length > 0) {
    const hitCube = intersections[0].object as THREE.Mesh<
      THREE.BoxGeometry,
      THREE.MeshStandardMaterial
    >;

    if (selectedCube !== hitCube) {
      clearSelection();
      selectedCube = hitCube;
      selectedCube.material.color.setHex(0xff0000);
    }
  } else {
    clearSelection();
  }
}

renderer.domElement.addEventListener('click', onClick);

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onResize);

let firstFrame = true;

renderer.setAnimationLoop(() => {
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```