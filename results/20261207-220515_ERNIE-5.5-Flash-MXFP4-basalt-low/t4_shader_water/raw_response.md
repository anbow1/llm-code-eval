```ts
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050914);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  100
);
camera.position.set(7.5, 6.5, 9.5);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setClearColor(0x050914, 1);
document.body.appendChild(renderer.domElement);
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';

const vertexShader = `
  uniform float uTime;
  varying float vHeight;

  void main() {
    vec3 p = position;

    float wave1 = sin(p.x * 1.8 + uTime * 1.6) * 0.18;
    float wave2 = sin(p.y * 2.4 - uTime * 1.2) * 0.12;
    float wave3 = sin((p.x + p.y) * 3.0 + uTime * 2.0) * 0.06;

    float h = wave1 + wave2 + wave3;
    p.z += h;
    vHeight = h;

    gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
  }
`;

const fragmentShader = `
  varying float vHeight;

  void main() {
    vec3 deepBlue = vec3(0.005, 0.05, 0.25);
    vec3 midBlue = vec3(0.02, 0.35, 0.65);
    vec3 whiteFoam = vec3(0.95, 0.98, 1.0);

    vec3 color = mix(deepBlue, midBlue, smoothstep(-0.30, 0.05, vHeight));
    color = mix(color, whiteFoam, smoothstep(0.12, 0.32, vHeight));

    gl_FragColor = vec4(color, 1.0);
  }
`;

const material = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
  },
  vertexShader,
  fragmentShader,
  side: THREE.DoubleSide,
  toneMapped: false,
});

const geometry = new THREE.PlaneGeometry(10, 10, 128, 128);
const plane = new THREE.Mesh(geometry, material);
plane.rotation.x = -Math.PI / 2;
scene.add(plane);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

let firstFrame = true;

renderer.setAnimationLoop((time: number) => {
  material.uniforms.uTime.value = time * 0.001;

  renderer.render(scene, camera);

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```