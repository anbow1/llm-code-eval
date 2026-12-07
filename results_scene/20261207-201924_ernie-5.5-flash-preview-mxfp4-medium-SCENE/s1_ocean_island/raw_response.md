```ts
import * as THREE from 'three';

const FOG_DENSITY = 0.0055;
const FOG_COLOR = 0xbcd7e8;

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(FOG_COLOR, FOG_DENSITY);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  2000
);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance'
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.95;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.setClearColor(FOG_COLOR, 1);
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const sunDir = new THREE.Vector3(-0.55, 0.42, -0.72).normalize();

const skyMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uZenithColor: { value: new THREE.Color(0x2f6fa8) },
    uHorizonColor: { value: new THREE.Color(0xcfe8f5) },
    uSunColor: { value: new THREE.Color(0xfff1cf) },
    uSunDirection: { value: sunDir.clone() }
  },
  vertexShader: `
    varying vec3 vWorldDir;
    void main() {
      vec4 world = modelMatrix * vec4(position, 1.0);
      vWorldDir = normalize(world.xyz - cameraPosition);
      gl_Position = projectionMatrix * viewMatrix * world;
    }
  `,
  fragmentShader: `
    uniform vec3 uZenithColor;
    uniform vec3 uHorizonColor;
    uniform vec3 uSunColor;
    uniform vec3 uSunDirection;
    varying vec3 vWorldDir;

    void main() {
      vec3 dir = normalize(vWorldDir);
      float up = max(dir.y, 0.0);
      vec3 col = mix(uHorizonColor, uZenithColor, pow(up, 0.55));

      float horizonBlend = 1.0 - smoothstep(-0.05, 0.12, dir.y);
      col = mix(col, uHorizonColor, horizonBlend * 0.65);

      float sunDot = max(dot(dir, uSunDirection), 0.0);
      col += uSunColor * pow(sunDot, 900.0) * 5.0;
      col += uSunColor * pow(sunDot, 18.0) * 0.25;

      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  fog: false
});

const sky = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), skyMaterial);
sky.renderOrder = -1000;
sky.frustumCulled = false;
scene.add(sky);

const sun = new THREE.DirectionalLight(0xfff1d0, 3.2);
sun.position.copy(sunDir).multiplyScalar(120);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -42;
sun.shadow.camera.right = 42;
sun.shadow.camera.top = 42;
sun.shadow.camera.bottom = -42;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 300;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);

scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x6b5a3e, 0.9));
scene.add(new THREE.AmbientLight(0xffffff, 0.12));

interface Wave {
  dx: number;
  dz: number;
  amp: number;
  k: number;
  omega: number;
  phase: number;
}

function makeWave(
  dx: number,
  dz: number,
  amp: number,
  wavelength: number,
  speed: number,
  phase: number
): Wave {
  const len = Math.hypot(dx, dz);
  const nx = dx / len;
  const nz = dz / len;
  const k = (Math.PI * 2) / wavelength;
  return {
    dx: nx,
    dz: nz,
    amp,
    k,
    omega: speed * k,
    phase
  };
}

const WAVES: Wave[] = [
  makeWave(1.0, 0.35, 0.48, 26.0, 1.8, 0.0),
  makeWave(-0.6, 1.0, 0.28, 16.0, 2.4, 1.7),
  makeWave(0.8, -0.7, 0.16, 10.0, 3.1, 3.1),
  makeWave(-1.0, -0.4, 0.08, 7.5, 4.0, 4.4)
];

const waveGLSL = WAVES.map((w, i) => `
  {
    float ph${i} = ${w.k.toFixed(6)} * dot(vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}), pos.xz)
      - ${w.omega.toFixed(6)} * uTime + ${w.phase.toFixed(6)};
    h += ${w.amp.toFixed(6)} * sin(ph${i});
    grad += ${w.amp.toFixed(6)} * ${w.k.toFixed(6)} * cos(ph${i})
      * vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)});
  }
`).join('\n');

let waveTime = 0;

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    const phase = w.k * (w.dx * x + w.dz * z) - w.omega * t + w.phase;
    h += w.amp * Math.sin(phase);
  }
  return h;
}

const oceanUniforms = {
  uTime: { value: 0 },
  uDeepColor: { value: new THREE.Color(0x063b52) },
  uShallowColor: { value: new THREE.Color(0x1fb6b0) },
  uZenithColor: { value: new THREE.Color(0x2f6fa8) },
  uHorizonColor: { value: new THREE.Color(0xcfe8f5) },
  uSunColor: { value: new THREE.Color(0xfff1cf) },
  uSunDirection: { value: sunDir.clone() },
  uFogColor: { value: new THREE.Color(FOG_COLOR) },
  uFogDensity: { value: FOG_DENSITY }
};

const oceanMaterial = new THREE.ShaderMaterial({
  uniforms: oceanUniforms,
  vertexShader: `
    uniform float uTime;
    varying vec3 vWorldPos;
    varying vec3 vNormalW;
    varying float vHeight;

    ${waveGLSL}

    void main() {
      vec3 pos = position;
      float h = 0.0;
      vec2 grad = vec2(0.0);

      ${waveGLSL}

      pos.y += h;
      vHeight = h;
      vNormalW = normalize(vec3(-grad.x, 1.0, -grad.y));

      vec4 world = modelMatrix * vec4(pos, 1.0);
      vWorldPos = world.xyz;
      gl_Position = projectionMatrix * viewMatrix * world;
    }
  `,
  fragmentShader: `
    uniform float uTime;
    uniform vec3 uDeepColor;
    uniform vec3 uShallowColor;
    uniform vec3 uZenithColor;
    uniform vec3 uHorizonColor;
    uniform vec3 uSunColor;
    uniform vec3 uSunDirection;
    uniform vec3 uFogColor;
    uniform float uFogDensity;

    varying vec3 vWorldPos;
    varying vec3 vNormalW;
    varying float vHeight;

    void main() {
      vec3 N = normalize(vNormalW);
      vec3 V = normalize(cameraPosition - vWorldPos);
      float ndv = max(dot(N, V), 0.0);
      float fresnel = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);

      vec3 R = reflect(-V, N);
      float up = clamp(R.y, 0.0, 1.0);
      vec3 skyRef = mix(uHorizonColor, uZenithColor, pow(up, 0.55));

      float sunDot = max(dot(R, uSunDirection), 0.0);
      vec3 spec = uSunColor * (
        pow(sunDot, 420.0) * 3.0 +
        pow(sunDot, 28.0) * 0.18
      );

      float r = length(vWorldPos.xz);
      float shore = smoothstep(15.5, 17.5, r) * (1.0 - smoothstep(19.0, 22.0, r));

      float shallowMix = clamp(0.18 + vHeight * 0.38 + shore * 0.55, 0.0, 1.0);
      vec3 waterCol = mix(uDeepColor, uShallowColor, shallowMix);
      waterCol *= 0.92 + 0.08 * sin(vWorldPos.x * 0.35 + vWorldPos.z * 0.27);

      vec3 col = mix(waterCol, skyRef, clamp(fresnel * 0.9, 0.0, 0.92));
      col += spec;

      float crestFoam = smoothstep(0.55, 0.95, vHeight) * 0.55;
      float foamPattern = 0.5 + 0.5 * sin(
        r * 5.0 - uTime * 2.2 + sin(vWorldPos.x * 0.8) * 2.0
      );
      float shoreFoam = shore * (0.25 + 0.45 * foamPattern);
      float foam = clamp(crestFoam + shoreFoam, 0.0, 0.85);
      col = mix(col, vec3(0.88, 0.95, 0.95), foam);

      float dist = length(cameraPosition - vWorldPos);
      float fogFactor = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
      col = mix(col, uFogColor, clamp(fogFactor, 0.0, 1.0));

      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
  side: THREE.FrontSide
});

const oceanGeometry = new THREE.PlaneGeometry(520, 520, 256, 256);
oceanGeometry.rotateX(-Math.PI / 2);

const oceanMesh = new THREE.Mesh(oceanGeometry, oceanMaterial);
oceanMesh.frustumCulled = false;
scene.add(oceanMesh);

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const falloff = Math.pow(Math.max(0, 1 - r / 17.8), 1.5);
  const n =
    Math.sin(x * 0.55 + 1.3) * Math.cos(z * 0.47 - 0.7) * 0.55 +
    Math.sin(x * 0.23 - z * 0.31 + 2.1) * 0.35 +
    Math.cos(x * 0.9 + z * 0.7) * 0.18;

  let h = 10.8 * falloff + n * falloff * 1.8;
  h -= 1.4 * smoothstep(16.5, 22.5, r);
  return h;
}

const island = new THREE.Group();

const islandGeometry = new THREE.PlaneGeometry(44, 44, 128, 128);
islandGeometry.rotateX(-Math.PI / 2);

{
  const pos = islandGeometry.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    pos.setY(i, islandHeight(x, z));
  }
  pos.needsUpdate = true;
  islandGeometry.computeVertexNormals();
}

{
  const pos = islandGeometry.attributes.position as THREE.BufferAttribute;
  const normal = islandGeometry.attributes.normal as THREE.BufferAttribute;
  const colors: number[] = [];
  const sand = new THREE.Color(0xd8c08a);
  const grass = new THREE.Color(0x4f7a3a);
  const rock = new THREE.Color(0x7a7468);
  const tmpColor = new THREE.Color();

  for (let i = 0; i < pos.count; i++) {
    const h = pos.getY(i);
    const slope = 1.0 - normal.getY(i);

    tmpColor.copy(sand);
    if (h > 0.8) {
      tmpColor.lerp(grass, smoothstep(0.8, 2.4, h));
    }
    if (slope > 0.3) {
      tmpColor.lerp(rock, smoothstep(0.3, 0.8, slope) * 0.85);
    }

    const variation = 0.5 + 0.5 * Math.sin(pos.getX(i) * 1.7 + pos.getZ(i) * 2.3);
    tmpColor.offsetHSL(0.0, 0.0, (variation - 0.5) * 0.06);
    colors.push(tmpColor.r, tmpColor.g, tmpColor.b);
  }

  islandGeometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
}

const islandMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.0
});

const islandMesh = new THREE.Mesh(islandGeometry, islandMaterial);
islandMesh.receiveShadow = true;
island.add(islandMesh);

const trunkMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2f,
  roughness: 0.9
});

const leafMaterial = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.75,
  metalness: 0.0,
  side: THREE.DoubleSide
});

function createLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.55, 2.6, 1, 10);
  geo.translate(0, 1.3, 0);

  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i);
    const t = THREE.MathUtils.clamp(y / 2.6, 0, 1);
    const width = Math.sin(Math.PI * t) * (1.0 - 0.25 * t) + 0.02;
    pos.setX(i, pos.getX(i) * width);
    pos.setZ(i, 0.35 * t * t + 0.08 * Math.sin(t * Math.PI));
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

interface LeafData {
  position: THREE.Vector3;
  quaternion: THREE.Quaternion;
  scale: THREE.Vector3;
  phase: number;
}

const palmPositions: Array<[number, number]> = [
  [-7, -4],
  [6, -6],
  [9, 3],
  [-3, 8],
  [1, -11],
  [-10, 1],
  [4, 10]
];

const leafData: LeafData[] = [];
const up = new THREE.Vector3(0, 1, 0);

for (let p = 0; p < palmPositions.length; p++) {
  const px = palmPositions[p][0];
  const pz = palmPositions[p][1];
  const baseY = islandHeight(px, pz) - 0.15;
  const height = 3.8 + 0.8 * Math.sin(p * 2.3);
  const leanX = Math.cos(p * 1.7) * 0.9;
  const leanZ = Math.sin(p * 1.3) * 0.9;

  const p0 = new THREE.Vector3(px, baseY, pz);
  const p1 = new THREE.Vector3(
    px + leanX * 0.15,
    baseY + height * 0.35,
    pz + leanZ * 0.15
  );
  const p2 = new THREE.Vector3(
    px + leanX * 0.55,
    baseY + height * 0.72,
    pz + leanZ * 0.55
  );
  const p3 = new THREE.Vector3(px + leanX, baseY + height, pz + leanZ);

  const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);
  const trunk = new THREE.Mesh(
    new THREE.TubeGeometry(curve, 12, 0.13, 6, false),
    trunkMaterial
  );
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  island.add(trunk);

  for (let i = 0; i < 8; i++) {
    const angle = (i / 8) * Math.PI * 2 + p * 0.9;
    const dir = new THREE.Vector3(
      Math.cos(angle) * 0.95,
      0.12 + 0.18 * Math.sin(i * 1.7 + p),
      Math.sin(angle) * 0.95
    ).normalize();

    const q = new THREE.Quaternion().setFromUnitVectors(up, dir);
    const twist = new THREE.Quaternion().setFromAxisAngle(
      up,
      angle * 0.5 + i * 0.3
    );
    q.multiply(twist);

    const scale = 0.85 + 0.25 * Math.sin(i * 2.1 + p * 1.3);

    leafData.push({
      position: p3.clone().add(new THREE.Vector3(0, 0.05, 0)),
      quaternion: q,
      scale: new THREE.Vector3(scale, scale, scale),
      phase: p * 1.7 + i * 0.8
    });
  }
}

const leaves = new THREE.InstancedMesh(
  createLeafGeometry(),
  leafMaterial,
  leafData.length
);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.frustumCulled = false;
leaves.castShadow = true;

const dummy = new THREE.Object3D();
const leafColor = new THREE.Color();

for (let i = 0; i < leafData.length; i++) {
  const leaf = leafData[i];
  dummy.position.copy(leaf.position);
  dummy.quaternion.copy(leaf.quaternion);
  dummy.scale.copy(leaf.scale);
  dummy.updateMatrix();
  leaves.setMatrixAt(i, dummy.matrix);

  leafColor.setHSL(
    0.26 + 0.04 * Math.sin(i * 1.7),
    0.55,
    0.32 + 0.08 * Math.sin(i * 2.3)
  );
  leaves.setColorAt(i, leafColor);
}

if (leaves.instanceColor) {
  leaves.instanceColor.needsUpdate = true;
}
leaves.instanceMatrix.needsUpdate = true;
island.add(leaves);

const rockMaterial = new THREE.MeshStandardMaterial({
  color: 0x77736a,
  roughness: 0.95
});
const rockGeometry = new THREE.DodecahedronGeometry(1, 0);
const rockPositions: Array<[number, number]> = [
  [-14, 6],
  [13, -8],
  [-9, -12],
  [15, 5]
];

for (let i = 0; i < rockPositions.length; i++) {
  const rx = rockPositions[i][0];
  const rz = rockPositions[i][1];
  const rock = new THREE.Mesh(rockGeometry, rockMaterial);
  const s = 0.6 + 0.4 * Math.sin(i * 2.1);
  rock.scale.set(s * 1.4, s * 0.8, s);
  rock.position.set(rx, islandHeight(rx, rz) + 0.2, rz);
  rock.rotation.set(i * 0.7, i * 1.3, i * 0.4);
  rock.castShadow = true;
  rock.receiveShadow = true;
  island.add(rock);
}

scene.add(island);

const boat = new THREE.Group();

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0xf2efe6,
  roughness: 0.35,
  metalness: 0.05
});
const deckMaterial = new THREE.MeshStandardMaterial({
  color: 0x8a6a4a,
  roughness: 0.7
});
const cabinMaterial = new THREE.MeshStandardMaterial({
  color: 0xf7f4ea,
  roughness: 0.45
});
const mastMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b4a2f,
  roughness: 0.8
});
const sailMaterial = new THREE.MeshStandardMaterial({
  color: 0xfff6df,
  roughness: 0.8,
  side: THREE.DoubleSide
});
const windowMaterial = new THREE.MeshStandardMaterial({
  color: 0x0d2433,
  roughness: 0.2,
  metalness: 0.2
});

const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), hullMaterial);
hull.scale.set(0.82, 0.48, 2.0);
hull.position.y = 0.12;
boat.add(hull);

const deck = new THREE.Mesh(new THREE.BoxGeometry(1.35, 0.12, 3.3), deckMaterial);
deck.position.y = 0.58;
boat.add(deck);

const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.65, 1.2), cabinMaterial);
cabin.position.set(0, 0.95, -0.35);
boat.add(cabin);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 3.0, 8), mastMaterial);
mast.position.set(0, 2.0, 0.25);
boat.add(mast);

const sailGeometry = new THREE.BufferGeometry();
sailGeometry.setAttribute(
  'position',
  new THREE.BufferAttribute(
    new Float32Array([
      0.03, 0.9, 0.1,
      0.03, 3.1, 0.1,
      0.03, 1.0, 1.7
    ]),
    3
  )
);
sailGeometry.computeVertexNormals();
const sail = new THREE.Mesh(sailGeometry, sailMaterial);
boat.add(sail);

const windowGeometry = new THREE.BoxGeometry(0.02, 0.22, 0.45);
const windowLeft = new THREE.Mesh(windowGeometry, windowMaterial);
windowLeft.position.set(-0.46, 1.02, -0.35);
boat.add(windowLeft);

const windowRight = new THREE.Mesh(windowGeometry, windowMaterial);
windowRight.position.set(0.46, 1.02, -0.35);
boat.add(windowRight);

boat.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});

boat.position.set(12, 0, 14);
scene.add(boat);

const _swayEuler = new THREE.Euler();
const _swayQuat = new THREE.Quaternion();

const clock = new THREE.Clock();
let firstFrame = true;

function animate(): void {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  oceanUniforms.uTime.value = waveTime;

  const bx = 12 + Math.sin(waveTime * 0.06) * 0.35;
  const bz = 14 + Math.cos(waveTime * 0.045) * 0.3;
  const yaw = -0.55 + Math.sin(waveTime * 0.04) * 0.08;

  const forward = new THREE.Vector2(Math.sin(yaw), Math.cos(yaw));
  const right = new THREE.Vector2(Math.cos(yaw), -Math.sin(yaw));

  const h = heightAt(bx, bz, waveTime);
  const hF = heightAt(bx + forward.x * 1.6, bz + forward.y * 1.6, waveTime);
  const hB = heightAt(bx - forward.x * 1.6, bz - forward.y * 1.6, waveTime);
  const hR = heightAt(bx + right.x * 0.8, bz + right.y * 0.8, waveTime);
  const hL = heightAt(bx - right.x * 0.8, bz - right.y * 0.8, waveTime);

  const pitch = Math.atan2(hB - hF, 3.2);
  const roll = Math.atan2(hR - hL, 1.6);

  boat.position.set(bx, h + 0.18, bz);
  boat.rotation.set(pitch, yaw, roll, 'YXZ');

  for (let i = 0; i < leafData.length; i++) {
    const leaf = leafData[i];
    const swayX =
      Math.sin(waveTime * 1.8 + leaf.phase) * 0.09 +
      Math.sin(waveTime * 0.7 + leaf.phase * 1.7) * 0.03;
    const swayZ = Math.cos(waveTime * 1.5 + leaf.phase * 1.3) * 0.07;

    _swayEuler.set(swayX, 0, swayZ);
    _swayQuat.setFromEuler(_swayEuler);

    dummy.position.copy(leaf.position);
    dummy.quaternion.copy(leaf.quaternion).multiply(_swayQuat);
    dummy.scale.copy(leaf.scale);
    dummy.updateMatrix();
    leaves.setMatrixAt(i, dummy.matrix);
  }
  leaves.instanceMatrix.needsUpdate = true;

  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
}

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sun = sun;
(window as any).__island = island;
(window as any).__boat = boat;
(window as any).__leaves = leaves;
(window as any).__ocean = {
  heightAt,
  time: () => waveTime
};

renderer.setAnimationLoop(animate);
```