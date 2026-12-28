#!/usr/bin/env python3
"""Make one HTML file to look at a vehicle.glb in 3D: turn the camera, the turret, the gun and the wheels.

    python view_model.py ~/runs/bradley-275-24k            a task folder, a results folder or a .glb file
Writes view.html next to the model; it opens in any browser, without a server.
"""
import base64
import sys
from pathlib import Path

VIEWER = r"""
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xaebbc6);
scene.fog = new THREE.Fog(0xaebbc6, 25, 70);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.55;
const camera = new THREE.PerspectiveCamera(35, 1, 0.05, 200);
camera.position.set(8.6, 2.4, -5.6);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.25, 0); controls.enableDamping = true; controls.maxPolarAngle = Math.PI * 0.495; controls.minDistance = 1;
const sun = new THREE.DirectionalLight(0xfff0dc, 3.2);
sun.position.set(7, 10, -5); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02;
Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30 });
const ground = new THREE.Mesh(new THREE.CircleGeometry(80, 64), new THREE.MeshStandardMaterial({ color: 0x6b5a48, roughness: 1 }));
ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
scene.add(sun, ground);

const at = (id: string): HTMLInputElement => document.getElementById(id) as HTMLInputElement;
const bytes = Uint8Array.from(atob((window as any).MODEL), c => c.charCodeAt(0));
let turret: THREE.Object3D | undefined, gun: THREE.Object3D | undefined;
const spin: [THREE.Object3D, number, THREE.Quaternion][] = [], rest = new Map<THREE.Object3D, THREE.Quaternion>();
new GLTFLoader().parse(bytes.buffer, '', g => {
  scene.add(g.scene);
  let tris = 0;
  g.scene.traverse(o => {
    const m = o as THREE.Mesh;
    if (m.isMesh) { m.castShadow = m.receiveShadow = true; tris += (m.geometry.index?.count ?? m.geometry.attributes.position.count) / 3; }
    if (o.name === 'turret') turret = o;
    if (o.name === 'gun_barrel') gun = o;
    if (/^(wheel|sprocket|idler)_/.test(o.name)) {
      const s = new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3());
      spin.push([o, Math.max(0.1, s.y / 2), o.quaternion.clone()]);
    }
  });
  for (const o of [turret, gun]) if (o) rest.set(o, o.quaternion.clone());
  document.getElementById('info')!.textContent = `${Math.round(tris).toLocaleString()} triangles`;
  (window as any).__ready = true;
}, e => { document.getElementById('info')!.textContent = 'cannot read the model: ' + e; });
// glTF: y up, the vehicle's length along x, its left side towards -z
const Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1), q = new THREE.Quaternion();
const turn = (o: THREE.Object3D | undefined, axis: THREE.Vector3, a: number): void => {
  const r = o && rest.get(o); if (o && r) o.quaternion.copy(r).multiply(q.setFromAxisAngle(axis, a));
};
const resize = (): void => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); };
addEventListener('resize', resize); resize();
let way = 0, last = 0;
renderer.setAnimationLoop(ms => {
  const dt = Math.min(0.1, (ms - last) / 1000); last = ms;
  turn(turret, Y, +at('turret').value * Math.PI / 180); turn(gun, Z, +at('gun').value * Math.PI / 180);
  if (at('roll').checked) way += dt * 1.5;
  for (const [o, r, r0] of spin) o.quaternion.copy(r0).multiply(q.setFromAxisAngle(Z, -way / r));
  controls.autoRotate = at('orbit').checked; controls.update(dt); renderer.render(scene, camera);
});
"""
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{title}</title><style>
html,body{{margin:0;height:100%;overflow:hidden;background:#aebbc6}}canvas{{display:block}}
#ui{{position:fixed;left:14px;bottom:14px;font:13px/1.9 system-ui,sans-serif;color:#fff;background:#1b1f22cc;padding:10px 14px;border-radius:8px}}
#ui label{{display:flex;gap:10px;align-items:center}}#ui span{{width:52px}}input[type=range]{{width:170px}}</style></head><body><div id="ui">
<b>{title}</b> · <i id="info">loading</i>
<label><span>Turret</span><input id="turret" type="range" min="-180" max="180" value="0"></label>
<label><span>Gun</span><input id="gun" type="range" min="-9" max="57" value="0"></label>
<label><input id="roll" type="checkbox">Turn the wheels</label><label><input id="orbit" type="checkbox">Turn the camera</label>
Drag to look around, wheel to zoom</div><script>window.MODEL="{model}"</script><script>{js}</script></body></html>"""


def make_view(glb, out=None, title=None):
    import run_eval as R
    glb = Path(glb)
    out = Path(out) if out else glb.with_name("view.html")
    R.setup_ts_env()
    src, js = R.TS_ENV / "src" / "model_viewer.ts", R.TS_ENV / "src" / "model_viewer.js"
    src.parent.mkdir(exist_ok=True)
    src.write_text(VIEWER, encoding="utf-8")
    ok, err = R.bundle(src, js, minify=True)
    if not ok:
        raise RuntimeError("esbuild: " + err[:500])
    code = js.read_text(encoding="utf-8").replace("</script", "<\\/script")
    js.unlink()
    out.write_text(PAGE.format(title=title or "Vehicle", model=base64.b64encode(glb.read_bytes()).decode(), js=code), encoding="utf-8")
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    p = Path(sys.argv[1]).expanduser().resolve()
    glb = p if p.is_file() else next((c for c in (p / "vehicle.glb", p / ".check" / "run" / "vehicle.glb", p / "m1_bradley" / "vehicle.glb")
                                     if c.exists()), None)
    if glb is None:
        sys.exit(f"no vehicle.glb in {p} (run check.py there first)")
    out = make_view(glb, p / "view.html" if p.is_dir() else None, p.name if p.is_dir() else p.stem)
    print(f"Wrote {out}\nOpen it: xdg-open {out}")


if __name__ == "__main__":
    main()
