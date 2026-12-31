"""
3D modelling task set (run with --suite model3d): the model writes a Blender script that builds a vehicle from a photo
and real dimensions. 60 minutes, meant for a coding agent (make_game_kit.py --task bradley).

m1_bradley   an M2A2 Bradley as a game-ready asset: right proportions, named parts, a turret, a gun and wheels that turn
             about their own axes, closed meshes, a sensible number of triangles.

The script runs in Blender (set BLENDER to its path if `blender` is not found); blender_measure.py measures the exported
vehicle.glb and renders four fixed views in one light, on the CPU. Likeness and realism are rated by eye from those.
The reference photo is not in the repository (its licence is unknown).
"""
import contextlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from tasks import PY_SYSTEM

HERE = Path(__file__).resolve().parent
SHOTS = ("photo.png", "side.png", "rear.png", "detail.png")
SIDES = [f"{p}_{s}" for s in "LR" for p in ("track", "skirt", "sprocket", "idler", "headlight")]
WHEELS = [f"wheel_{s}{i}" for s in "LR" for i in range(1, 7)]
PARTS = ["hull", "turret", "gun_barrel", "launcher", "driver_hatch", "ramp", *SIDES, *WHEELS]
KEYS = ["script_runs", "same_every_time", "parts_named", "length", "width", "height", "stands_on_ground", "faces_forward",
        "turret_place", "turret_turns", "gun_on_turret", "launcher_on_left", "driver_front_left", "ramp_at_rear",
        "wheels_size", "wheels_in_line", "wheels_turn", "tracks_around_wheels", "tracks_have_links", "skirts_outside",
        "headlights_in_front", "symmetric_sides", "closed_meshes", "normals_outward", "triangle_budget", "fine_detail",
        "materials"]


MAX_GB = float(os.environ.get("BLENDER_MAX_GB") or 16)  # of RAM; a good script needs 1 to 4


def _last_resort():
    """In the new process, Linux: ends together with this program, and is the first that the kernel ends when RAM runs out."""
    try:
        import ctypes
        ctypes.CDLL(None).prctl(1, 9)
        Path("/proc/self/oom_score_adj").write_text("1000")
    except (OSError, AttributeError):
        pass


def ram_gb(group):
    """RAM in use by all processes of a process group (Linux)."""
    total = 0
    for f in Path("/proc").glob("[0-9]*/stat"):
        try:
            if int(f.read_text().rsplit(")", 1)[1].split()[2]) == group:
                total += int((f.parent / "statm").read_text().split()[1])
        except (OSError, ValueError, IndexError):
            continue
    return total * os.sysconf("SC_PAGE_SIZE") / 2 ** 30


@contextlib.contextmanager
def one_at_a_time():
    """Two Blenders at once take twice the RAM and are not faster: the second one waits."""
    try:
        import fcntl
    except ImportError:
        yield
        return
    with open(Path(tempfile.gettempdir()) / f"llm-code-eval-blender-{os.getuid()}.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def blender(script, *args, cwd=None, timeout=240):
    exe = os.environ.get("BLENDER") or shutil.which("blender")
    if not exe:
        raise RuntimeError("Blender not found: put `blender` on PATH or set BLENDER to its full path")
    return limited([exe, "--background", "--factory-startup", "--python-exit-code", "1", "--python", str(script), "--", *map(str, args)], cwd, timeout)


def limited(cmd, cwd=None, timeout=240):
    """Run Blender with a limit for time and RAM; returns the exit code and what it printed."""
    linux = sys.platform.startswith("linux")
    with one_at_a_time(), tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as log:
        p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=linux, preexec_fn=_last_resort if linux else None)

        def stop():
            if linux:
                try:
                    os.killpg(p.pid, 9)
                except ProcessLookupError:
                    pass
            else:
                p.kill()
            p.wait()
        end, too_big = time.time() + timeout, 0.0
        try:
            while p.poll() is None:
                if time.time() > end:
                    raise subprocess.TimeoutExpired(cmd, timeout)
                if linux and (gb := ram_gb(p.pid)) > MAX_GB:
                    too_big = gb
                    break
                time.sleep(0.25)
        finally:
            if p.returncode is None:
                stop()
        log.seek(0)
        text = log.read()
    if too_big:
        return 1, (f"stopped: Blender used {too_big:.0f} GB of RAM, the limit is {MAX_GB:.0f} GB. Usual reasons: a subdivision, bevel or array on a mesh that is already "
                   "dense, copies made in a loop that never ends, or images larger than 2048 pixels")
    return p.returncode, text


def error_lines(log):
    i = log.rfind("Traceback")
    return [l for l in (log[i:] if i >= 0 else log).splitlines() if l.strip()][-8:]


def build(code, wd, name):
    """Run the model's script in its own empty folder; returns the .glb or None, seconds and notes."""
    d = wd / name
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    (d / "build_vehicle.py").write_text(code, encoding="utf-8")
    t = time.time()
    try:
        rc, log = blender(d / "build_vehicle.py", cwd=d, timeout=180)
    except subprocess.TimeoutExpired:
        return None, 180.0, ["the script ran longer than 180 s"]
    glb = d / "vehicle.glb"
    if rc != 0 or not glb.exists():
        return None, time.time() - t, error_lines(log) or [f"exit code {rc}, no vehicle.glb"]
    return glb, time.time() - t, []


def measured(glb, out, shots):
    rc, log = blender(HERE / "blender_measure.py", glb, out, *(["shots"] if shots else []),
                      *(["draft"] if shots == "draft" else []), timeout=600)
    f = out / "measure.json"
    if rc != 0 or not f.exists():
        return None, error_lines(log)
    d = json.loads(f.read_text(encoding="utf-8"))
    f.unlink()
    return d, []


def check(d, say):
    """The checks on one measured model. Blender axes: +X forward, +Y left, +Z up."""
    res, O = {}, d["objects"]

    def put(key, fn):
        try:
            ok, text = fn()
        except (KeyError, TypeError, IndexError, ValueError, ZeroDivisionError) as e:
            ok, text = False, f"cannot be measured ({type(e).__name__}: {e})"
        res[key] = bool(ok)
        say(key, text)
    box = lambda n: O[n]["box"]
    size = lambda n, i: box(n)[1][i] - box(n)[0][i]
    mid = lambda n, i: (box(n)[1][i] + box(n)[0][i]) / 2
    total = [d["box"][1][i] - d["box"][0][i] for i in range(3)]
    wheels = {s: [f"wheel_{s}{i}" for i in range(1, 7)] for s in "LR"}

    missing = [n for n in PARTS if n not in O]
    put("parts_named", lambda: (not missing, f"missing: {', '.join(missing) or 'none'}"))
    put("length", lambda: (6.3 <= total[0] <= 6.8, f"{total[0]:.2f} m without the gun (6.55)"))
    put("width", lambda: (3.45 <= total[1] <= 3.75, f"{total[1]:.2f} m (3.60)"))
    put("height", lambda: (2.8 <= total[2] <= 3.12, f"{total[2]:.2f} m without the antenna (2.97)"))
    put("stands_on_ground", lambda: (abs(d["low"]) <= 0.03 and abs(d["box"][1][1] + d["box"][0][1]) / 2 <= 0.08
                                     and all(abs(box(f"track_{s}")[0][2]) <= 0.04 for s in "LR"),
                                     f"lowest point {d['low']:.3f} m, middle at y {(d['box'][1][1] + d['box'][0][1]) / 2:.2f}"))
    put("faces_forward", lambda: (box("gun_barrel")[1][0] > box("turret")[0][0] + size("turret", 0) * 0.5 and
                                  mid("gun_barrel", 0) > O["turret"]["origin"][0] and mid("headlight_L", 0) > 1.5 and
                                  size("gun_barrel", 0) > 1.2, f"gun_barrel from x {box('gun_barrel')[0][0]:.2f} to {box('gun_barrel')[1][0]:.2f}"))

    def turret_place():
        x, y, z = O["turret"]["origin"]
        base = O["turret"]["own_box"][0][2] if O["turret"]["own_box"] else box("turret")[0][2]
        return -1.2 <= x <= 0.8 and -0.75 <= y <= 0.25 and 1.75 <= base <= 2.35, f"origin x {x:.2f}, y {y:.2f}; lowest point z {base:.2f} m"
    put("turret_place", turret_place)

    def turret_turns():
        t = O["turret"]
        below = [n for n in ("gun_barrel", "launcher") if "turret" not in O[n]["parents"]]
        own = t["own_box"] or t["box"]
        off = math.hypot(*((own[0][i] + own[1][i]) / 2 - t["origin"][i] for i in (0, 1)))
        return not below and off <= 0.6, f"not parented to the turret: {', '.join(below) or 'none'}; its origin is {off:.2f} m from its middle"
    put("turret_turns", turret_turns)

    def gun():
        b, o = box("gun_barrel"), O["gun_barrel"]["origin"]
        thick = max(size("gun_barrel", 1), size("gun_barrel", 2))
        return abs(o[0] - b[0][0]) <= 0.35 and thick <= 0.4 and 2.1 <= o[2] <= 2.85 and size("gun_barrel", 0) >= 1.2, \
            f"origin {o[0] - b[0][0]:.2f} m from its rear end, height {o[2]:.2f} m, thickness {thick:.2f} m"
    put("gun_on_turret", gun)
    put("launcher_on_left", lambda: (mid("launcher", 1) > O["turret"]["origin"][1] + 0.5 and mid("launcher", 2) > 2.0
                                     and size("launcher", 0) >= 0.7, f"middle y {mid('launcher', 1):.2f}, z {mid('launcher', 2):.2f}, length {size('launcher', 0):.2f} m"))
    put("driver_front_left", lambda: (mid("driver_hatch", 1) > 0.25 and mid("driver_hatch", 0) > O["turret"]["origin"][0] + 0.7
                                      and 1.6 <= mid("driver_hatch", 2) <= 2.5, f"middle x {mid('driver_hatch', 0):.2f}, y {mid('driver_hatch', 1):.2f}, z {mid('driver_hatch', 2):.2f}"))
    put("ramp_at_rear", lambda: (mid("ramp", 0) < -2.7 and size("ramp", 1) >= 1.4 and size("ramp", 2) >= 0.9,
                                 f"middle x {mid('ramp', 0):.2f}, {size('ramp', 1):.2f} x {size('ramp', 2):.2f} m"))
    put("wheels_size", lambda: (all(0.56 <= size(w, i) <= 0.72 for w in WHEELS for i in (0, 2)) and
                                max(size(w, 2) for w in WHEELS) - min(size(w, 2) for w in WHEELS) <= 0.02,
                                f"diameters {min(size(w, 2) for w in WHEELS):.2f} to {max(size(w, 2) for w in WHEELS):.2f} m (0.61)"))

    def line():
        xs = {s: [mid(w, 0) for w in wheels[s]] for s in "LR"}
        gaps = [a - b for s in "LR" for a, b in zip(xs[s], xs[s][1:])]
        zs = [mid(w, 2) for w in WHEELS]
        return min(gaps) >= 0.55 and max(gaps) <= 1.0 and max(zs) - min(zs) <= 0.03 and all(mid(w, 1) > 1 for w in wheels["L"]) \
            and all(mid(w, 1) < -1 for w in wheels["R"]), f"gaps between axles {min(gaps):.2f} to {max(gaps):.2f} m"
    put("wheels_in_line", line)

    def turn():
        names = WHEELS + [f"{p}_{s}" for p in ("sprocket", "idler") for s in "LR"]
        dev = {n: max(abs(O[n]["turned"][k][i] - box(n)[k][i]) for k in (0, 1) for i in range(3)) for n in names}
        worst = max(dev, key=dev.get)
        return dev[worst] <= 0.04, f"turned about its origin, {worst} moves {dev[worst]:.3f} m"
    put("wheels_turn", turn)
    put("tracks_around_wheels", lambda: (all(box(f"track_{s}")[1][0] >= box(f"sprocket_{s}")[1][0] - 0.02 and box(f"track_{s}")[0][0] <= box(f"idler_{s}")[0][0] + 0.02
                                             and box(f"track_{s}")[1][2] >= box(f"sprocket_{s}")[1][2] - 0.05 and 0.42 <= size(f"track_{s}", 1) <= 0.65 for s in "LR"),
                                         f"track_L x {box('track_L')[0][0]:.2f} to {box('track_L')[1][0]:.2f}, width {size('track_L', 1):.2f} m (0.53)"))
    put("tracks_have_links", lambda: (all(O[f"track_{s}"]["pieces"] >= 60 or O[f"track_{s}"]["family_tris"] >= 4000 for s in "LR"),
                                      f"track_L: {O['track_L']['pieces']} pieces, {O['track_L']['family_tris']} triangles"))
    put("skirts_outside", lambda: (all(max(abs(v) for v in (box(f"skirt_{s}")[0][1], box(f"skirt_{s}")[1][1])) >= max(abs(box(f"track_{s}")[k][1]) for k in (0, 1)) - 0.01
                                       and size(f"skirt_{s}", 0) >= 4.2 and 0.4 <= box(f"skirt_{s}")[0][2] <= 0.95 for s in "LR"),
                                   f"skirt_L: length {size('skirt_L', 0):.2f} m, lower edge z {box('skirt_L')[0][2]:.2f}, outside y {box('skirt_L')[1][1]:.2f}"))
    put("headlights_in_front", lambda: (all(mid(f"headlight_{s}", 0) >= 2.0 and 1.2 <= mid(f"headlight_{s}", 2) <= 2.1 for s in "LR") and
                                        mid("headlight_L", 1) > 0.7 and mid("headlight_R", 1) < -0.7,
                                        f"headlight_L x {mid('headlight_L', 0):.2f}, y {mid('headlight_L', 1):.2f}, z {mid('headlight_L', 2):.2f}"))

    def symmetric():
        dev = max(max(abs(mid(a, 0) - mid(b, 0)), abs(mid(a, 1) + mid(b, 1)), abs(mid(a, 2) - mid(b, 2)))
                  for a, b in [(f"wheel_L{i}", f"wheel_R{i}") for i in range(1, 7)] + [(f"{p}_L", f"{p}_R") for p in ("track", "skirt")])
        return dev <= 0.08, f"left and right differ by at most {dev:.2f} m"
    put("symmetric_sides", symmetric)

    def closed():
        bad = [n for n in ("hull", "turret", "gun_barrel", "wheel_L1", "track_L", "skirt_L") if O[n]["family_open"] > 0.03]
        return not bad, f"more than 3% open edges: {', '.join(bad) or 'none'}"
    put("closed_meshes", closed)
    put("normals_outward", lambda: (all(O[n]["volume"] > 0 for n in ("hull", "gun_barrel", *(f"skirt_{s}" for s in "LR")) if O[n]["tris"])
                                    and O["hull"]["volume"] >= 3, f"hull volume {O['hull']['volume']:.1f} m3"))
    tris = sum(o["tris"] for o in O.values())
    put("triangle_budget", lambda: (15000 <= tris <= 300000, f"{tris} triangles"))
    pieces = sum(o["pieces"] for n, o in O.items() if not n.startswith("track"))
    put("fine_detail", lambda: (pieces >= 200, f"{pieces} separate pieces besides the tracks"))

    def materials():
        M = d["materials"]
        used = {m for o in O.values() for m in o["materials"]} & set(M)
        kinds = {(tuple(round(c, 1) for c in M[m]["color"]), M[m]["textured"], round(M[m]["rough"], 1), M[m]["metal"] > 0.5) for m in used}
        return len(kinds) >= 5 and not d["no_material"], f"{len(kinds)} different ones in use; without any: {', '.join(d['no_material'][:5]) or 'none'}"
    put("materials", materials)
    return res


def same(a, b):
    return a["names"] == b["names"] and all(abs(a["box"][k][i] - b["box"][k][i]) < 1e-3 for k in (0, 1) for i in range(3)) \
        and all(a["objects"][n]["tris"] == b["objects"][n]["tris"] and
                abs(a["objects"][n].get("print", 0) - b["objects"][n].get("print", 0)) <= 1e-5 * (1 + a["objects"][n].get("print", 0)) and
                all(abs(a["objects"][n]["box"][k][i] - b["objects"][n]["box"][k][i]) < 1e-3 for k in (0, 1) for i in range(3)) for n in a["objects"])


def run_blender_task(task, code, wd, shots=True, checks=True, say=None):
    """Build the model with the script, measure and render it. Returns checks and notes like run_three_task."""
    say = say or (lambda k, m: None)
    res = {k: False for k in KEYS}
    wd = Path(wd).resolve()
    wd.mkdir(parents=True, exist_ok=True)
    (wd / "build_vehicle.py").write_text(code, encoding="utf-8")
    glb, secs, notes = build(code, wd, "build1")
    res["script_runs"] = glb is not None
    say("script_runs", f"{secs:.0f} s")
    if glb is None:
        shutil.rmtree(wd / "build1", ignore_errors=True)
        return res, notes
    shutil.copy(glb, wd / "vehicle.glb")
    d, n2 = measured(glb, wd, shots)
    notes += n2
    if d and checks:
        say("_data", d)
        res.update(check(d, say))
        glb2, _s, _n = build(code, wd, "build2")
        d2 = measured(glb2, wd, False)[0] if glb2 else None
        res["same_every_time"] = bool(d2) and same(d, d2)
        say("same_every_time", "built twice")
    for n in ("build1", "build2"):
        shutil.rmtree(wd / n, ignore_errors=True)
    if shots and checks:  # the final grading: also a page to look at the model in 3D
        try:
            from view_model import make_view
            make_view(wd / "vehicle.glb", wd / "view.html", "M2A2 Bradley")
        except Exception as e:  # noqa: BLE001  only a convenience, never part of the score
            notes.append(f"no view.html: {e}")
    return res, notes


BLENDER_TASKS = [
    {
        "id": "m1_bradley",
        "system": PY_SYSTEM.replace("using only the standard library", "using only the standard library and Blender's bpy, bmesh and mathutils"),
        "prompt": """Build a realistic 3D model of an M2A2 Bradley infantry fighting vehicle, a game asset, with one Blender 5.3 Python script,
`build_vehicle.py`. The reference photo is `reference.png` if it is there: match its shapes, its proportions and its paint. The
result is judged by its likeness to the photo and its realism, seen from the front left, the side, the rear and close up.

How it runs
- `blender --background --factory-startup --python-exit-code 1 --python build_vehicle.py`, in the folder it should write to, on a
  computer without a free graphics card. At most 120 seconds.
- It starts from an empty scene (delete the default objects), builds everything in code and exports `vehicle.glb` into the current
  folder with bpy.ops.export_scene.gltf, modifiers applied. No other input files, no downloads, no add-ons.
- The result must be the same every time (seed every random generator).
- No ground, no camera and no lights in the export: every model is rendered in the same scene. Procedural shader nodes do not
  survive the export: use plain Principled BSDF values, or images made in the script (packed; at most 2048 x 2048).

Coordinates: metres, Z up, the vehicle faces +X, its left side is +Y (the side seen in the photo). The ground is z = 0 and the
tracks stand on it. The middle of the vehicle is x = 0, y = 0.

Dimensions
- Length 6.55 m, width 3.60 m over the side armour, height 2.97 m to the top of the sight and hatches on the turret, without the
  antenna. Ground clearance about 0.45 m. Hull roof at about 2.0 to 2.2 m.
- Six road wheels on each side, 0.61 m in diameter, double, with thick rubber rims and hubs. The drive sprocket with teeth is at the
  front, the idler at the rear, both a little higher than the road wheels. The track is 0.53 m wide, with separate links and pads.

What it looks like
- Hull: a long sloping front plate covered with rectangular armour tiles with bolts, in two blocks; below it a rounded nose with towing
  eyes and shackles; rounded mudguards over the front of the tracks; two headlight clusters in open boxes, each with an orange turn
  signal; vertical upper side armour in panels with bolts; lower side skirts with handles; a large ramp with a door at the rear.
- The driver's hatch is at the front left, beside the engine deck with its grilles on the right.
- Turret: angular, a little to the right of the middle. A thin 25 mm gun with a muzzle brake in a mantlet, the commander's raised
  sight and hatches on the roof, smoke grenade launchers at the front, a box-shaped twin missile launcher folded against the left side,
  stowage at the back, an antenna.
- Olive green paint, a little lighter on worn edges, dust and dried mud on the lower part, dark rubber, bare steel where the track
  runs, glass in the lights and sights.
- Simplify: hatches closed, no loose equipment, no people, no markings.

Object names (each an object of its own in the export)
- hull, turret, gun_barrel, launcher, driver_hatch, ramp, headlight_L, headlight_R, skirt_L, skirt_R, track_L, track_R,
  sprocket_L, sprocket_R, idler_L, idler_R, wheel_L1 ... wheel_L6, wheel_R1 ... wheel_R6 (1 is at the front). Name an antenna "antenna".
- Small details can be part of these objects or objects of their own, parented to them.
- gun_barrel, launcher and everything else on the turret are children of turret. The turret's origin is on its axis of rotation, the
  gun's origin at its trunnion (rear end), and the origin of every wheel, sprocket and idler on its axle, so that a game can
  turn them.

Quality
- Closed meshes with normals pointing outwards. Bevelled edges on the armour. 15,000 to 300,000 triangles in total; spend them where
  they are seen. At least 200 separate small pieces (bolts, handles, tiles, hinges, hooks).
- At least five different materials: paint, rubber, bare metal, glass, orange lens.""",
    },
]


if __name__ == "__main__":  # python tasks_blender.py --run <blender arguments>: what `blender` means in the folders of night_loop.py
    if sys.argv[1:2] == ["--run"]:
        try:
            code, text = limited([os.environ["BLENDER"], *sys.argv[2:]], timeout=600)
        except subprocess.TimeoutExpired:
            code, text = 1, "stopped after 600 s"
        print(text)
        sys.exit(code)
