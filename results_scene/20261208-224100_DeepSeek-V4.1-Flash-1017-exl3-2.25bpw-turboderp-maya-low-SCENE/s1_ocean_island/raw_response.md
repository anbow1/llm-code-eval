```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

interface Wave {
    dirX: number;
    dirZ: number;
    wavelength: number;
    amplitude: number;
    speed: number;
    phase: number;
}

const WAVES: Wave[] = [
    { dirX: 0.944, dirZ: 0.330, wavelength: 22.0, amplitude: 0.40, speed: 6.5, phase: 0.0 },
    { dirX: -0.330, dirZ: 0.944, wavelength: 13.5, amplitude: 0.26, speed: 5.2, phase: 1.7 },
    { dirX: 0.655, dirZ: -0.756, wavelength: 7.8, amplitude: 0.15, speed: 3.7, phase: 3.4 },
    { dirX: -0.959, dirZ: -0.282, wavelength: 4.6, amplitude: 0.09, speed: 2.6, phase: 5.2 }
];

function waveNumber(w: Wave): number {
    return (Math.PI * 2.0) / w.wavelength;
}

function waveOmega(w: Wave): number {
    return w.speed * waveNumber(w);
}

function waveHeightAt(x: number, z: number, t: number): number {
    let h = 0.0;
    for (const w of WAVES) {
        const k = waveNumber(w);
        const omega = waveOmega(w);
        const arg = k * (w.dirX * x + w.dirZ * z) - omega * t + w.phase;
        h += w.amplitude * Math.sin(arg);
    }
    return h;
}

let waveTime = 0.0;

function smoothstep(edge0: number, edge1: number, x: number): number {
    const t = Math.min(1.0, Math.max(0.0, (x - edge0) / (edge1 - edge0)));
    return t * t * (3.0 - 2.0 * t);
}

function lerp(a: number, b: number, t: number): number {
    return a + (b - a) * t;
}

function islandHeight(x: number, z: number): number {
    const r = Math.hypot(x, z);
    const base = 10.5 * Math.exp(-Math.pow(r / 7.5, 2.0)) - 0.25;
    const ripple = 0.45 * Math.sin(x * 0.55 + 1.2) * Math.cos(z * 0.45 - 0.4) * Math.exp(-Math.pow(r / 10.0, 2.0));
    return base + ripple;
}

function islandColor(h: number, x: number, z: number): [number, number, number] {
    const sand: [number, number, number] = [0.82, 0.69, 0.45];
    const grass: [number, number, number] = [0.18, 0.48, 0.16];
    const rock: [number, number, number] = [0.38, 0.36, 0.32];

    const toGrass = smoothstep(0.2, 2.6, h);
    const toRock = smoothstep(4.0, 8.0, h);

    const r0 = lerp(sand[0], grass[0], toGrass);
    const g0 = lerp(sand[1], grass[1], toGrass);
    const b0 = lerp(sand[2], grass[2], toGrass);

    const variation = 0.92 + 0.16 * Math.sin(x * 0.9) * Math.cos(z * 0.7);

    return [
        lerp(r0, rock[0], toRock) * variation,
        lerp(g0, rock[1], toRock) * variation,
        lerp(b0, rock[2], toRock) * variation
    ];
}

function buildOceanVertexShader(): string {
    let waveCode = '';
    for (const w of WAVES) {
        const k = waveNumber(w);
        const omega = waveOmega(w);
        waveCode += `
    {
        vec2 d = vec2(${w.dirX.toFixed(8)}, ${w.dirZ.toFixed(8)});
        float arg = ${k.toFixed(8)} * dot(d, p) - ${omega.toFixed(8)} * uTime + ${w.phase.toFixed(8)};
        float s = sin(arg);
        float c = cos(arg);
        h += ${w.amplitude.toFixed(8)} * s;
        grad += ${w.amplitude.toFixed(8)} * ${k.toFixed(8)} * c * d;
    }
`;
    }

    return `
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;

void main() {
    vec3 pos = position;
    vec2 p = pos.xz;

    float h = 0.0;
    vec2 grad = vec2(0.0);
${waveCode}
    pos.y += h;

    vec3 n = normalize(vec3(-grad.x, 1.0, -grad.y));
    vec4 worldPos = modelMatrix * vec4(pos, 1.0);

    vWorldPos = worldPos.xyz;
    vNormal = normalize(mat3(modelMatrix) * n);
    vHeight = h;

    gl_Position = projectionMatrix * viewMatrix * worldPos;
}
`;
}

const oceanFragmentShader = `
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uHorizonColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
uniform vec3 uCameraPos;
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;

void main() {
    vec3 N = normalize(vNormal);
    vec3 V = normalize(uCameraPos - vWorldPos);

    float ndv = clamp(dot(N, V), 0.0, 1.0);
    float fresnel = pow(1.0 - ndv, 4.0);

    vec3 R = reflect(-V, N);
    float skyMix = clamp(R.y * 1.4 + 0.25, 0.0, 1.0);
    vec3 skyReflection = mix(uHorizonColor, uSkyColor, skyMix);

    float shoreDistance = length(vWorldPos.xz);
    float shore = 1.0 - smoothstep(15.0, 24.0, shoreDistance);
    float crest = smoothstep(0.45, 1.0, vHeight);
    float shallow = clamp(crest * 0.45 + shore * 0.55, 0.0, 1.0);

    vec3 waterColor = mix(uDeepColor, uShallowColor, shallow * 0.65);

    float sunDiffuse = max(dot(N, uSunDir), 0.0);
    vec3 H = normalize(uSunDir + V);
    float specular = pow(max(dot(N, H), 0.0), 180.0) * 1.8;

    float foamPattern = sin(vWorldPos.x * 1.7 + uTime * 2.1) * sin(vWorldPos.z * 1.3 - uTime * 1.5);
    float crestFoam = smoothstep(0.55, 1.05, vHeight) * (0.45 + 0.20 * foamPattern);
    float shoreFoam = shore * smoothstep(-0.1, 0.9, vHeight) * 0.35;
    float foam = clamp(crestFoam + shoreFoam, 0.0, 1.0);

    vec3 col = waterColor * (0.55 + 0.55 * sunDiffuse)
             + skyReflection * fresnel * 0.85
             + uSunColor * specular;

    col = mix(col, vec3(0.82, 0.92, 0.96), foam * 0.75);

    float dist = length(uCameraPos - vWorldPos);
    float fogFactor = smoothstep(uFogNear, uFogFar, dist);
    col = mix(col, uFogColor, fogFactor);

    gl_FragColor = vec4(col, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
}
`;

function createIslandGeometry(): THREE.BufferGeometry {
    const radius = 16.5;
    const radialSegments = 48;
    const angularSegments = 96;

    const positions: number[] = [];
    const colors: number[] = [];
    const indices: number[] = [];
    const ringStarts: number[] = [];

    const centerHeight = islandHeight(0.0, 0.0);
    positions.push(0.0, centerHeight, 0.0);
    const centerColor = islandColor(centerHeight, 0.0, 0.0);
    colors.push(centerColor[0], centerColor[1], centerColor[2]);

    for (let i = 1; i <= radialSegments; i++) {
        const r = (i / radialSegments) * radius;
        ringStarts.push(positions.length / 3);

        for (let j = 0; j < angularSegments; j++) {
            const a = (j / angularSegments) * Math.PI * 2.0;
            const x = Math.cos(a) * r;
            const z = Math.sin(a) * r;
            const h = islandHeight(x, z);

            positions.push(x, h, z);
            const c = islandColor(h, x, z);
            colors.push(c[0], c[1], c[2]);
        }
    }

    const ring1 = ringStarts[0];
    for (let j = 0; j < angularSegments; j++) {
        const j2 = (j + 1) % angularSegments;
        indices.push(0, ring1 + j2, ring1 + j);
    }

    for (let i = 0; i < radialSegments - 1; i++) {
        const inner = ringStarts[i];
        const outer = ringStarts[i + 1];

        for (let j = 0; j < angularSegments; j++) {
            const j2 = (j + 1) % angularSegments;
            const a = inner + j;
            const b = inner + j2;
            const c = outer + j;
            const d = outer + j2;

            indices.push(a, b, d);
            indices.push(a, d, c);
        }
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
    geo.setIndex(indices);
    geo.computeVertexNormals();

    return geo;
}

function createLeafGeometry(): THREE.BufferGeometry {
    const segments = 8;
    const length = 2.4;

    const positions: number[] = [];
    const indices: number[] = [];

    for (let i = 0; i <= segments; i++) {
        const t = i / segments;
        const z = t * length;
        const y = 0.45 * t - 0.85 * t * t;
        const width = 0.34 * Math.sin(Math.PI * t) * (0.7 + 0.3 * (1.0 - t));

        positions.push(0.0, y, z);
        positions.push(-width * 0.5, y - 0.04, z);
        positions.push(width * 0.5, y - 0.04, z);
    }

    for (let i = 0; i < segments; i++) {
        const a = i * 3;
        const b = (i + 1) * 3;

        indices.push(a, a + 1, b + 1);
        indices.push(a, b + 1, b);

        indices.push(a, b, b + 2);
        indices.push(a, b + 2, a + 2);
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geo.setIndex(indices);
    geo.computeVertexNormals();

    return geo;
}

interface LeafData {
    crown: THREE.Vector3;
    yaw: number;
    tilt: number;
    roll: number;
    scale: number;
    phase: number;
}

interface PalmDef {
    x: number;
    z: number;
    leanX: number;
    leanZ: number;
    height: number;
    leafCount: number;
}

let rngState = 123456789;

function rng(): number {
    rngState = (1664525 * rngState + 1013904223) >>> 0;
    return rngState / 4294967296;
}

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(
    50.0,
    window.innerWidth / window.innerHeight,
    0.1,
    10000.0
);
camera.position.set(35.0, 12.0, 35.0);
camera.lookAt(0.0, 2.0, 0.0);

const FOG_NEAR = 70.0;
const FOG_FAR = 280.0;
const fogColor = new THREE.Color(0xbfd8ea);
scene.fog = new THREE.Fog(fogColor.clone(), FOG_NEAR, FOG_FAR);

const SUN_DIR = new THREE.Vector3(-0.6, 0.3, -0.55).normalize();

const sky = new Sky();
sky.scale.setScalar(4000.0);
const skyUniforms = sky.material.uniforms;
skyUniforms['turbidity'].value = 12.0;
skyUniforms['rayleigh'].value = 2.2;
skyUniforms['mieCoefficient'].value = 0.008;
skyUniforms['mieDirectionalG'].value = 0.85;
skyUniforms['sunPosition'].value.copy(SUN_DIR);
scene.add(sky);

const sun = new THREE.DirectionalLight(0xffd7a0, 3.2);
sun.position.copy(SUN_DIR).multiplyScalar(120.0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 1.0;
sun.shadow.camera.far = 400.0;
sun.shadow.camera.left = -60.0;
sun.shadow.camera.right = 60.0;
sun.shadow.camera.top = 60.0;
sun.shadow.camera.bottom = -60.0;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
sun.shadow.camera.updateProjectionMatrix();
sun.target.position.set(0.0, 0.0, 0.0);
scene.add(sun);
scene.add(sun.target);

const hemisphere = new THREE.HemisphereLight(0x9fc9ff, 0x263f2d, 0.9);
scene.add(hemisphere);

const ambient = new THREE.AmbientLight(0xffffff, 0.16);
scene.add(ambient);

const oceanGeometry = new THREE.PlaneGeometry(400.0, 400.0, 200, 200);
oceanGeometry.rotateX(-Math.PI / 2.0);

const oceanMaterial = new THREE.ShaderMaterial({
    uniforms: {
        uTime: { value: 0.0 },
        uSunDir: { value: SUN_DIR.clone() },
        uSunColor: { value: new THREE.Color(0xffe1b0) },
        uDeepColor: { value: new THREE.Color(0x08323d) },
        uShallowColor: { value: new THREE.Color(0x2b8a84) },
        uSkyColor: { value: new THREE.Color(0x8fbfff) },
        uHorizonColor: { value: new THREE.Color(0xd4e6ee) },
        uFogColor: { value: fogColor.clone() },
        uFogNear: { value: FOG_NEAR },
        uFogFar: { value: FOG_FAR },
        uCameraPos: { value: camera.position.clone() }
    },
    vertexShader: buildOceanVertexShader(),
    fragmentShader: oceanFragmentShader,
    fog: false
});

const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
ocean.frustumCulled = false;
scene.add(ocean);

const islandGeometry = createIslandGeometry();
const islandMaterial = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.95,
    metalness: 0.0
});

const island = new THREE.Mesh(islandGeometry, islandMaterial);
island.castShadow = true;
island.receiveShadow = true;
scene.add(island);

const palmDefs: PalmDef[] = [
    { x: -6.0, z: 3.0, leanX: 0.9, leanZ: 0.3, height: 5.2, leafCount: 8 },
    { x: 5.0, z: -6.0, leanX: -0.6, leanZ: 0.8, height: 4.8, leafCount: 8 },
    { x: -2.0, z: 9.0, leanX: 0.5, leanZ: -0.9, height: 5.5, leafCount: 8 },
    { x: 9.0, z: 4.0, leanX: -0.8, leanZ: 0.2, height: 4.6, leafCount: 8 },
    { x: -10.0, z: -4.0, leanX: 0.7, leanZ: 0.6, height: 5.0, leafCount: 8 },
    { x: 4.0, z: 11.0, leanX: -0.4, leanZ: -0.7, height: 4.7, leafCount: 8 },
    { x: -3.0, z: -10.0, leanX: 0.3, leanZ: 0.9, height: 5.4, leafCount: 8 }
];

const trunkMaterial = new THREE.MeshStandardMaterial({
    color: 0x6b4b2a,
    roughness: 0.9,
    metalness: 0.0
});

const leafData: LeafData[] = [];

for (let palmIndex = 0; palmIndex < palmDefs.length; palmIndex++) {
    const def = palmDefs[palmIndex];
    const baseY = islandHeight(def.x, def.z);

    const p0 = new THREE.Vector3(def.x, baseY, def.z);
    const p1 = new THREE.Vector3(def.x + def.leanX * 0.15, baseY + def.height * 0.35, def.z + def.leanZ * 0.15);
    const p2 = new THREE.Vector3(def.x + def.leanX * 0.45, baseY + def.height * 0.65, def.z + def.leanZ * 0.45);
    const p3 = new THREE.Vector3(def.x + def.leanX, baseY + def.height, def.z + def.leanZ);

    const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);
    const trunkGeometry = new THREE.TubeGeometry(curve, 24, 0.18, 8, false);
    const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
    trunk.castShadow = true;
    trunk.receiveShadow = true;
    scene.add(trunk);

    const crown = p3.clone();

    for (let leafIndex = 0; leafIndex < def.leafCount; leafIndex++) {
        const yaw = (leafIndex / def.leafCount) * Math.PI * 2.0 + palmIndex * 0.47 + rng() * 0.2;
        const tilt = -0.22 - 0.25 * rng();
        const roll = (rng() - 0.5) * 0.1;
        const scale = 0.9 + 0.25 * rng();
        const phase = rng() * Math.PI * 2.0;

        leafData.push({
            crown: crown.clone(),
            yaw,
            tilt,
            roll,
            scale,
            phase
        });
    }
}

const leafGeometry = createLeafGeometry();
const leafMaterial = new THREE.MeshStandardMaterial({
    color: 0x2f8a3a,
    roughness: 0.78,
    metalness: 0.0,
    side: THREE.DoubleSide
});

const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafData.length);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(leaves);

const leafDummy = new THREE.Object3D();
const leafBaseEuler = new THREE.Euler();
const leafSwayEuler = new THREE.Euler();
const leafBaseQuaternion = new THREE.Quaternion();
const leafSwayQuaternion = new THREE.Quaternion();

function updateLeafInstances(t: number): void {
    for (let i = 0; i < leafData.length; i++) {
        const d = leafData[i];

        const swayY = Math.sin(t * 1.6 + d.phase) * 0.08 + Math.sin(t * 0.7 + d.phase * 2.0) * 0.04;
        const swayX = Math.sin(t * 1.1 + d.phase * 1.5) * 0.06;
        const swayZ = Math.cos(t * 1.8 + d.phase) * 0.05;

        leafBaseEuler.set(d.tilt, d.yaw, d.roll, 'YXZ');
        leafBaseQuaternion.setFromEuler(leafBaseEuler);

        leafSwayEuler.set(swayX, swayY, swayZ, 'YXZ');
        leafSwayQuaternion.setFromEuler(leafSwayEuler);

        leafDummy.position.copy(d.crown);
        leafDummy.quaternion.copy(leafBaseQuaternion).multiply(leafSwayQuaternion);
        leafDummy.scale.setScalar(d.scale);
        leafDummy.updateMatrix();

        leaves.setMatrixAt(i, leafDummy.matrix);
    }

    leaves.instanceMatrix.needsUpdate = true;
}

updateLeafInstances(0.0);

const boat = new THREE.Group();
boat.position.set(12.0, 0.0, 14.0);
scene.add(boat);

const hullGeometry = new THREE.CapsuleGeometry(0.75, 2.5, 8, 16);
hullGeometry.rotateX(Math.PI / 2.0);

const hull = new THREE.Mesh(
    hullGeometry,
    new THREE.MeshStandardMaterial({ color: 0x5c3b22, roughness: 0.72, metalness: 0.05 })
);
hull.scale.set(1.0, 0.55, 1.0);
hull.position.y = 0.0;

const deck = new THREE.Mesh(
    new THREE.BoxGeometry(1.05, 0.12, 2.7),
    new THREE.MeshStandardMaterial({ color: 0x8a6136, roughness: 0.8, metalness: 0.0 })
);
deck.position.y = 0.44;

const cabin = new THREE.Mesh(
    new THREE.BoxGeometry(0.8, 0.55, 1.0),
    new THREE.MeshStandardMaterial({ color: 0xd8cfae, roughness: 0.85, metalness: 0.0 })
);
cabin.position.set(0.0, 0.78, -0.7);

const mast = new THREE.Mesh(
    new THREE.CylinderGeometry(0.045, 0.065, 3.7, 8),
    new THREE.MeshStandardMaterial({ color: 0x4a2f1b, roughness: 0.8, metalness: 0.0 })
);
mast.position.set(0.0, 2.3, 0.25);

const boom = new THREE.Mesh(
    new THREE.CylinderGeometry(0.045, 0.045, 1.5, 8),
    new THREE.MeshStandardMaterial({ color: 0x4a2f1b, roughness: 0.8, metalness: 0.0 })
);
boom.rotateX(Math.PI / 2.0);
boom.position.set(0.0, 1.4, 0.95);

const sailGeometry = new THREE.PlaneGeometry(1.45, 2.5, 8, 8);
sailGeometry.rotateY(Math.PI / 2.0);

const sail = new THREE.Mesh(
    sailGeometry,
    new THREE.MeshStandardMaterial({
        color: 0xf3efe3,
        roughness: 0.9,
        metalness: 0.0,
        side: THREE.DoubleSide
    })
);
sail.position.set(0.0, 2.4, 0.85);

const boatMeshes: THREE.Mesh[] = [hull, deck, cabin, mast, boom, sail];
for (const mesh of boatMeshes) {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    boat.add(mesh);
}

boat.rotation.order = 'YXZ';

function updateBoat(t: number): void {
    const bx = 12.0 + Math.sin(t * 0.06) * 1.4;
    const bz = 14.0 + Math.cos(t * 0.05) * 1.4;

    const centerHeight = waveHeightAt(bx, bz, t);
    const frontHeight = waveHeightAt(bx, bz + 2.0, t);
    const backHeight = waveHeightAt(bx, bz - 2.0, t);
    const rightHeight = waveHeightAt(bx + 1.0, bz, t);
    const leftHeight = waveHeightAt(bx - 1.0, bz, t);

    boat.position.set(bx, centerHeight + 0.25, bz);

    boat.rotation.x = -Math.atan2(frontHeight - backHeight, 4.0);
    boat.rotation.y = 0.0;
    boat.rotation.z = Math.atan2(rightHeight - leftHeight, 2.0);
}

updateBoat(0.0);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
    heightAt: (x: number, z: number, t: number): number => waveHeightAt(x, z, t),
    time: (): number => waveTime
};
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__sun = sun;

window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();

    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
let firstFrameDone = false;

renderer.setAnimationLoop(() => {
    waveTime = clock.getElapsedTime();

    oceanMaterial.uniforms.uTime.value = waveTime;
    oceanMaterial.uniforms.uCameraPos.value.copy(camera.position);

    updateBoat(waveTime);
    updateLeafInstances(waveTime);

    renderer.render(scene, camera);

    if (!firstFrameDone) {
        firstFrameDone = true;
        (window as any).__ready = true;
    }
});
```