```ts
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x05070d);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);
camera.position.set(0, 22, 32);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

const ambient = new THREE.AmbientLight(0x8899bb, 0.16);
scene.add(ambient);

const sun = new THREE.Mesh(
  new THREE.SphereGeometry(1.15, 32, 24),
  new THREE.MeshBasicMaterial({ color: 0xffcc44 })
);
scene.add(sun);

const sunLight = new THREE.PointLight(0xfff0cc, 650, 0, 2);
sunLight.position.set(0, 0, 0);
scene.add(sunLight);

interface PlanetData {
  mesh: THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>;
  distance: number;
  angle: number;
  angularSpeed: number;
  spinSpeed: number;
}

const planets: PlanetData[] = [];

function createOrbit(radius: number): THREE.LineLoop {
  const points: THREE.Vector3[] = [];
  const segments = 128;
  for (let i = 0; i < segments; i++) {
    const a = (i / segments) * Math.PI * 2;
    points.push(new THREE.Vector3(Math.cos(a) * radius, 0, Math.sin(a) * radius));
  }
  const geometry = new THREE.BufferGeometry().setFromPoints(points);
  const material = new THREE.LineBasicMaterial({
    color: 0x6f86a8,
    transparent: true,
    opacity: 0.28
  });
  return new THREE.LineLoop(geometry, material);
}

const planetConfigs = [
  { distance: 4, radius: 0.42, color: 0xd97745, angularSpeed: 0.95, spinSpeed: 1.8 },
  { distance: 7, radius: 0.58, color: 0x4f9bd9, angularSpeed: 0.58, spinSpeed: 1.25 },
  { distance: 10, radius: 0.7, color: 0xd9b45c, angularSpeed: 0.34, spinSpeed: 0.85 }
];

let planet2: PlanetData | null = null;

for (let i = 0; i < planetConfigs.length; i++) {
  const cfg = planetConfigs[i];
  const mesh = new THREE.Mesh(
    new THREE.SphereGeometry(cfg.radius, 32, 24),
    new THREE.MeshStandardMaterial({
      color: cfg.color,
      roughness: 0.72,
      metalness: 0.08
    })
  );

  const data: PlanetData = {
    mesh,
    distance: cfg.distance,
    angle: i * 2.1,
    angularSpeed: cfg.angularSpeed,
    spinSpeed: cfg.spinSpeed
  };

  planets.push(data);
  scene.add(mesh);
  scene.add(createOrbit(cfg.distance));

  if (i === 1) {
    planet2 = data;
  }
}

const moon = new THREE.Mesh(
  new THREE.SphereGeometry(0.17, 20, 16),
  new THREE.MeshStandardMaterial({
    color: 0xcfd6df,
    roughness: 0.9,
    metalness: 0.02
  })
);

if (planet2) {
  planet2.mesh.add(moon);
}

let moonAngle = 0;
const moonDistance = 1.25;
const moonAngularSpeed = 2.3;

const clock = new THREE.Clock();
let hasRendered = false;

function onWindowResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onWindowResize);

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.1);

  for (const p of planets) {
    p.angle += p.angularSpeed * dt;
    p.mesh.position.set(
      Math.cos(p.angle) * p.distance,
      0,
      Math.sin(p.angle) * p.distance
    );
    p.mesh.rotation.y += p.spinSpeed * dt;
  }

  moonAngle += moonAngularSpeed * dt;
  moon.position.set(
    Math.cos(moonAngle) * moonDistance,
    0,
    Math.sin(moonAngle) * moonDistance
  );
  moon.rotation.y += 1.6 * dt;

  renderer.render(scene, camera);

  if (!hasRendered) {
    hasRendered = true;
    (window as any).__ready = true;
  }
});
```