#!/usr/bin/env python3
"""A folder in which a coding agent (Claude Code with local-coder, Deep Code, ...) does a game-building task.

    --task bwp       a scene with a swimming BWP-1, TypeScript + Three.js (default)
    --task bradley   a 3D model of an M2A2 Bradley, a Blender script; add --photo FILE, the reference photo (not in the repo)
    --quality high   with bradley: 120 minutes, at least 8 rounds of comparing the model with the photo, goals for the surface.
                     The score is the same 27 checks; end the label with -hq, so that the runs are not mixed
    --front/--side/--rear FILE   more photos of the same version, with --quality high; end the label with -hq2
    --extra FILE ...      photos to look at only, not compared with a render
    --start-from FOLDER   go on from the build_vehicle.py of an earlier task folder; end the label with -hq2-cont
    --fixes FILE          with --start-from: the list of faults to correct, copied as FIXES.md; 75 minutes, 5 rounds
    --paint-from FOLDER   with --start-from: an earlier build_vehicle.py whose paint is better, copied as paint_example.py
    --harness dsh         for DeepSeek Harness instead of Claude Code: adds run_dsh.sh (see dsh_run.py); end the label with -dsh

(on Linux: python3, and a path such as ~/runs/bwp-1214)

    python make_game_kit.py --out G:\\runs\\bwp-1214                 make the folder
    python make_game_kit.py --grade G:\\runs\\bwp-1214 --label NAME [--tokens 98000 --reasoning-tokens 60000]

The folder gets TASK.md (the task), AGENTS.md and CLAUDE.md (the same working rules), .deepcode/settings.json and
check.py, which the agent runs to test its work with the same checks as the final grading.
--grade takes the time from check.py's clock, copies the answer to answers_game/ and runs run_eval.py on it. Work
later than 60 minutes does not count: the last version that check.py saw before that is graded instead.
"""
import argparse
import json
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT_MIN = 60
TASKS = {"bwp": {"id": "g1_amphibious", "suite": "game", "file": "main.ts", "rules": "AGENTS.md"},
         "bradley": {"id": "m1_bradley", "suite": "model3d", "file": "build_vehicle.py", "rules": "AGENTS.blender.md"}}
OBJECT = {"id": "object", "suite": "model3d", "file": "build_vehicle.py"}  # any object: only night_loop.py --object makes these folders

CHECK_PY = '''"""python check.py --start | python check.py | python check.py --shots"""
import json
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
sys.path.insert(0, json.loads((KIT / "kit.json").read_text(encoding="utf-8"))["repo"])
import make_game_kit

sys.exit(make_game_kit.check(KIT, sys.argv[1:]))
'''


def task_text(T):
    if T["suite"] == "model3d":
        import tasks_blender as TB
        return "# Task\n\nWrite `build_vehicle.py` in this folder.\n\n" + next(t["prompt"] for t in TB.BLENDER_TASKS if t["id"] == T["id"]) + "\n"
    import tasks_game as TG
    rules = TG.THREE_SYSTEM.split("Hard rules:")[1].split("Reply with a single")[0].strip()
    prompt = next(t["prompt"] for t in TG.THREE_TASKS if t["id"] == T["id"])
    return ("# Task\n\nWrite one complete TypeScript file, `main.ts`, in this folder. Three.js is available; nothing has to be "
            "installed.\n\n## Rules for the file\n\n" + rules + "\n\n## What to build\n\n" + prompt + "\n")


def task_of(kit):
    tid = json.loads((kit / "kit.json").read_text(encoding="utf-8"))["task"]
    return next(t for t in (*TASKS.values(), OBJECT) if t["id"] == tid)


def info(kit):
    return json.loads((kit / "kit.json").read_text(encoding="utf-8"))


def limit_of(kit):
    return info(kit).get("limit", LIMIT_MIN)


def python_cmd():
    """How to call this same Python from the agent's shell: 'python', 'python3', or the full path (a venv:
    the agent may start from a terminal or an app in which it is not active)."""
    for name in ("python", "python3") if sys.prefix == sys.base_prefix else ():
        found = shutil.which(name)
        if found and Path(found).absolute() == Path(sys.executable).absolute():
            return name
    return f'"{sys.executable}"' if " " in sys.executable else sys.executable


def make(out, T, photo, high=False, views=None, start=None, fixes=None, paint=None, harness=""):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        sys.exit(f"{out} is not empty: choose a new folder")
    rules = (HERE / "prompts" / "game" / (T["rules"].replace(".md", ".hq.md") if high else T["rules"])).read_text(encoding="utf-8")
    rules = rules.replace("python check.py", f"{python_cmd()} check.py")
    (out / ".deepcode").mkdir()
    settings = json.loads((HERE / "prompts" / "game" / "deepcode.settings.json").read_text(encoding="utf-8"))
    if photo:
        from PIL import Image
        img = Image.open(photo).convert("RGB")
        img.thumbnail((1600, 1600))
        img.save(out / "reference.png")
        settings["multimodal"] = "on"
        for name, f in (views or {}).items():
            v = Image.open(f).convert("L")  # black and white: they are for the shapes, the paint comes from reference.png
            v.thumbnail((1600, 1600))
            v.save(out / f"reference_{name}.png")
        if high:  # six enlarged, overlapping parts: a model sees a whole photo only at a low resolution
            big = Image.open(photo).convert("RGB")
            w, h = big.size
            for i in range(6):
                x, y = (i % 3) * 0.31 * w, (i // 3) * 0.42 * h
                part = big.crop((int(x), int(y + 0.05 * h), int(x + 0.38 * w), int(y + 0.53 * h)))
                part.resize((1200, round(1200 * part.height / part.width))).save(out / f"ref_{i + 1}.png")
    (out / ".deepcode" / "settings.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
    for name, text in (("AGENTS.md", rules), ("CLAUDE.md", rules), ("TASK.md", task_text(T)), ("check.py", CHECK_PY),
                       ("kit.json", json.dumps({"repo": str(HERE), "task": T["id"], **({"limit": 75 if fixes else 120, "rounds": 5 if fixes else 8, "views": sorted(views or {})} if high else {})}, indent=1)),
                       (".gitignore", ".check/\nshots/\n__pycache__/\n")):
        (out / name).write_text(text, encoding="utf-8")
    if start:
        shutil.copy(start, out / T["file"])
        note = ("\n## This folder does not start from nothing\n\n`build_vehicle.py` already builds a finished model. Keep what is good, "
                "above all the paint and dirt, and improve it: skip step 2, look at its pictures and begin with the review rounds. "
                "Work on the shapes first. You may rewrite the function of one part completely, never the whole file.\n")
        if fixes:
            shutil.copy(fixes, out / "FIXES.md")
            note = ("\n## This folder does not start from nothing: these rules come before the ones above\n\n`build_vehicle.py` already builds a "
                    "finished model that passes every check. `FIXES.md` lists what is wrong with it. You have 75 minutes and at least 5 review "
                    "rounds, not 120 and 8; `check.py` says `READY` after minute 60 at the latest. Skip step 2 and the 25 shapes of step 1.\n"
                    "- Start with `check.py --start` and `check.py --shots`, look at the pictures beside the photos, and read `FIXES.md`.\n"
                    "- Correct the faults in the order of the list, one or two in each round. Look at every correction in a picture before the next one.\n"
                    "- Everything that `FIXES.md` does not name is good: leave it as it is. If a change makes another part worse, take it back.\n")
        if paint:
            shutil.copy(paint, out / "paint_example.py")
            note += ("- `paint_example.py` built an earlier model of this vehicle, with better paint and mud. Only its images and the UV coordinates "
                     "that belong to them are an example; its shapes are worse. Never import it, and do not change it.\n")
        for name in ("AGENTS.md", "CLAUDE.md"):
            (out / name).write_text(rules + note, encoding="utf-8")
    if harness == "dsh":
        for name in ("AGENTS.md", "CLAUDE.md"):
            old = (out / name).read_text(encoding="utf-8")
            (out / name).write_text(old + "\n## In this program\n\nOpen every picture with `read_image`. A run of `check.py` can take some minutes: let `bash` wait for it "
                                    "(`timeoutMs` 600000), never start it in the background or twice at once.\n", encoding="utf-8")
        (out / "run_dsh.sh").write_text(f'#!/bin/bash\n# ./run_dsh.sh       in this terminal\n# ./run_dsh.sh web   in the browser\n# ./run_dsh.sh app   in the desktop app\n'
                                        f'exec {shlex.quote(sys.executable)} {shlex.quote(str(HERE / "dsh_run.py"))} "$(dirname "$(realpath "$0")")" "$@"\n', encoding="utf-8")
        (out / "run_dsh.sh").chmod(0o755)
    if shutil.which("git"):  # local-coder shows the agent's changes with git diff
        for a in (["init", "-q"], ["add", "-A"],
                  ["-c", "user.name=kit", "-c", "user.email=kit@localhost", "commit", "-qm", "Task"]):
            subprocess.run(["git", *a], cwd=out, check=False)
    if harness == "dsh":
        return print(f"Made {out}. Start the model server, then:\n  {out / 'run_dsh.sh'}")
    print(f"Made {out}. Prompt for the agent:\n  Read AGENTS.md and TASK.md, then do the task in TASK.md.")


def minutes_used(kit):
    f = kit / ".check" / "started"
    return (time.time() - float(f.read_text())) / 60 if f.exists() else None


def remember(kit, src):
    """Keep this version of the work, by the minute, and return its text."""
    work = kit / ".check"
    if minutes_used(kit) is None:
        (work / "started").write_text(str(time.time()))
    code = src.read_text(encoding="utf-8")
    (work / "history").mkdir(exist_ok=True)
    (work / "history" / f"{minutes_used(kit):06.1f}{src.suffix}").write_text(code, encoding="utf-8")
    return code


def report(kit, res, measured, notes):
    for k, ok in res.items():
        print(f"{'ok  ' if ok else 'FAIL'} {k}" + (f": {measured[k]}" if measured.get(k) else ""))
    for n in notes[:12]:
        print("note:", n)
    print(f"{sum(res.values())}/{len(res)} passed, {minutes_used(kit):.0f} of {limit_of(kit)} minutes used")
    return 0 if all(res.values()) else 1


def goal_list(m):
    """High quality only: what the checks do not cover, as (text, met)."""
    O, M, box = m["objects"], m["materials"], lambda n: m["objects"][n]["box"]
    paint = [M[x] for n in ("hull", "turret", "skirt_L") for x in O[n]["materials"][:1] if x in M]
    front = m["box"][1][0]
    size = lambda n: [box(n)[1][i] - box(n)[0][i] for i in range(3)]
    here = lambda *names: all(n in O for n in names)
    c = O["track_L"].get("contact")
    past = [c[1] - O["wheel_L1"]["origin"][0], O["wheel_L6"]["origin"][0] - c[0]] if c else None
    pic = next((p["image"] for p in paint if p.get("image")), None)
    return [("paint, wheels and tracks use images", bool(paint) and all(p["textured"] for p in paint) and
            all(any(M[x]["textured"] for x in O[n]["materials"] if x in M) for n in ("wheel_L1", "track_L"))),
           (f"the gun ends 0.5 to 1.5 m behind the front of the hull (now {front - box('gun_barrel')[1][0]:.2f})", 0.5 <= front - box("gun_barrel")[1][0] <= 1.5),
           ("headlights low, just above the mudguards", 1.3 <= (box("headlight_L")[0][2] + box("headlight_L")[1][2]) / 2 <= 1.85),
           ("no part reaches more than 5 cm past 6.55 m of length", m["box"][1][0] - m["box"][0][0] <= 6.65),
           ("the paint is a dark olive green, not sand: in the image, green is not below red in at least 40% of the pixels and the median "
            "green is at most 0.42 (the light in the pictures is warm)" + (f"; now {pic['green'] * 100:.0f}% and {pic['median'][1]:.2f}" if pic else ""),
            bool(pic) and pic["green"] >= 0.4 and pic["median"][1] <= 0.42),
           ("no hard parallel stripes in the paint image" + (f" (now in {pic['streaks'] * 100:.0f}% of it, at most 5%)" if pic else ""),
            bool(pic) and pic["streaks"] <= 0.05),
           (f"no open gap between the hull roof and the upper side armour: seen from above, nothing lower than 1.80 m (now {m['side_top']:.2f})",
            m["side_top"] >= 1.80),
           (f"the lower skirt ends near the top of the wheels, at 0.60 to 0.80 m (now {box('skirt_L')[0][2]:.2f})", 0.60 <= box("skirt_L")[0][2] <= 0.80),
           ("the track leaves the ground at the first and the last road wheel, at most 0.20 m past their axles" + (f" (now {past[0]:.2f} and {past[1]:.2f})" if past else ""),
            bool(past) and max(past) <= 0.20),
           ("mudguard_L and mudguard_R are objects of their own, 0.45 to 0.75 m wide",
            here("mudguard_L", "mudguard_R") and all(0.45 <= size(n)[1] <= 0.75 for n in ("mudguard_L", "mudguard_R"))),
           ("shackle_1 to shackle_4 on the nose, each at most 0.25 m",
            here(*(f"shackle_{i}" for i in range(1, 5))) and all(max(size(f"shackle_{i}")) <= 0.25 for i in range(1, 5))),
           ("ramp_door on the ramp, 0.5 to 0.95 m wide and 0.8 to 1.35 m high",
            here("ramp_door") and 0.5 <= size("ramp_door")[1] <= 0.95 and 0.8 <= size("ramp_door")[2] <= 1.35),
           ("rear_box_L and rear_box_R beside the ramp, standing out at least 0.2 m",
            here("rear_box_L", "rear_box_R") and all(size(n)[0] >= 0.2 for n in ("rear_box_L", "rear_box_R"))),
           ("at least 1000 small pieces", sum(o["pieces"] for n, o in O.items() if not n.startswith("track")) >= 1000),
           ("at least 80,000 triangles", sum(o["tris"] for o in O.values()) >= 80000),
           (f"no open hole in the side between the nose and the turret: seen from the side, at most 5% of it lies deep inside (now {m['front_hole'] * 100:.0f}%)", m["front_hole"] <= 0.05),
           (f"the launcher is 1.0 to 1.5 m long and 0.40 to 0.62 m high, and not higher than the sights and hatches of the turret (now {size('launcher')[0]:.2f} x {size('launcher')[2]:.2f} m)",
            1.0 <= size("launcher")[0] <= 1.5 and 0.40 <= size("launcher")[2] <= 0.62 and box("launcher")[1][2] <= O["turret"]["own_box"][1][2] + 0.05)]


def goals(kit, m, passed):
    """Printed for the agent, not part of the score."""
    spec = info(kit).get("object")
    if spec:  # any object, described by its object.json
        import object_model as OM
        s = OM.load(spec)
        off = sorted((d for d in OM.deviations(s, m) if d["off"] > d["tol"]), key=lambda d: d["tol"] - d["off"])
        print(f"SHAPE against DIMENSIONS.md: {len(off)} measures out of tolerance, together {OM.percent(OM.error(s, m))}, the largest first")
        for d in off[:25]:
            print(f"  {d['text']}")
        (kit / "shots").mkdir(exist_ok=True)
        OM.picture(s, m, kit / "shots" / "outline.png")
        print("wrote shots/outline.png: your parts from the side, from the front and from above in grey, the drawing as coloured lines")
    elif info(kit).get("dims"):  # night_loop.py: the shape against the numbers of the drawing
        import bradley_shape as B
        off = sorted((d for d in B.deviations(m) if d["off"] > d["tol"]), key=lambda d: d["tol"] - d["off"])
        print(f"SHAPE against DIMENSIONS.md: {B.error(m):.2f} m off in total, {len(off)} measures out of tolerance, the largest first")
        for d in off:
            print(f"  off by {d['off']:.2f}: {d['text']}")
        (kit / "shots").mkdir(exist_ok=True)
        B.picture(m, kit / "shots" / "outline.png")
        print("wrote shots/outline.png: your model from the side and from the front in grey, the drawing as coloured lines")
    out = OM.goal_list(s, m) if spec else goal_list(m)
    for text, ok in out:
        print(f"{'goal met ' if ok else 'GOAL OPEN'} {text}")
    if info(kit).get("loop"):  # night_loop.py: the list in FIXES.md and the time decide, not these goals
        return
    f = kit / ".check" / "rounds"
    done, need, mins = int(f.read_text()) if f.exists() else 0, info(kit)["rounds"], minutes_used(kit)
    if (passed and done >= need and all(ok for _t, ok in out)) or mins >= limit_of(kit) - 15:
        print(f"READY: {done} rounds. Write NOTES.md and stop.")
    else:
        print(f"NOT READY: {done} of {need} review rounds. Run check.py --shots, open shots/compare.png, fix the 5 biggest differences.")


def check_model(kit, script, shots):
    import tasks_blender as TB
    code, measured = remember(kit, script), {}
    spec, quick = info(kit).get("object"), ("draft" if "rounds" in info(kit) else True) if shots else False
    if spec:
        import object_model as OM
        res, notes = OM.run(spec, code, kit / ".check" / "run", shots=quick, checked=not shots, say=measured.__setitem__)
    else:
        res, notes = TB.run_blender_task(TB.BLENDER_TASKS[0], code, kit / ".check" / "run", shots=quick, checks=not shots, say=measured.__setitem__)
    if shots:
        res = {"script_runs": res["script_runs"]}
        (kit / "shots").mkdir(exist_ok=True)
        for name in (*TB.SHOTS, "front.png"):
            if (kit / ".check" / "run" / name).exists():
                shutil.move(str(kit / ".check" / "run" / name), str(kit / "shots" / name))
                print(f"wrote shots/{name}")
        from PIL import Image
        for ref, mine, name in [("reference.png", "photo.png", "compare.png")] + [
                (f"reference_{v}.png", f"{v}.png", f"compare_{v}.png") for v in ("front", "side", "rear")]:
            if not ((kit / ref).exists() and (kit / "shots" / mine).exists()):
                continue
            mode = "RGB" if ref == "reference.png" else "L"
            a, c = (Image.open(x).convert(mode).convert("RGB") for x in (kit / ref, kit / "shots" / mine))
            a, c = (x.resize((round(x.width * 800 / x.height), 800)) for x in (a, c))
            both = Image.new("RGB", (a.width + c.width + 10, 800))
            both.paste(a, (0, 0))
            both.paste(c, (a.width + 10, 0))
            both.save(kit / "shots" / name)
            print(f"wrote shots/{name}: the photo on the left, your model on the right")
        f = kit / ".check" / "rounds"
        # a round counts only when the script has changed since the last one
        seen = kit / ".check" / "last_round.py"
        if res["script_runs"] and (not seen.exists() or seen.read_text(encoding="utf-8") != code):
            seen.write_text(code, encoding="utf-8")
            f.write_text(str((int(f.read_text()) if f.exists() else 0) + 1))
    rc = report(kit, res, measured, notes)
    if "rounds" in info(kit) and not shots and measured.get("_data"):
        try:
            goals(kit, measured["_data"], rc == 0)
        except (KeyError, IndexError, TypeError) as e:
            print(f"NOT READY: the goals cannot be measured yet ({e})")
    return rc


def check(kit, argv):
    """What the kit's check.py runs. Returns the exit code: 0 when every check passes."""
    work = kit / ".check"
    work.mkdir(exist_ok=True)
    if "--start" in argv:
        if not (work / "started").exists():
            (work / "started").write_text(str(time.time()))
        print(f"Clock started. {limit_of(kit)} minutes.")
        return 0
    T = task_of(kit)
    main_ts = kit / T["file"]
    if not main_ts.exists():
        print(f"{T['file']} does not exist yet")
        return 1
    if T["suite"] == "model3d":
        return check_model(kit, main_ts, "--shots" in argv)
    import os

    import run_eval as R
    import tasks_game as TG
    from playwright.sync_api import sync_playwright
    code = remember(kit, main_ts)
    measured, shots_only = {}, "--shots" in argv
    task = dict(next(t for t in TG.THREE_TASKS if t["id"] == T["id"]), standalone=False)
    cover = []
    task["check"] = ((lambda c: cover.extend(TG.pictures(c)) or {}) if shots_only else
                     (lambda c: TG.check_amphibious(c, measured.__setitem__)))
    R.setup_ts_env()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None,
                                     args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        res, notes = R.run_three_task(task, code, work / "run", browser)
        browser.close()
    (kit / "shots").mkdir(exist_ok=True)
    from PIL import Image, ImageStat
    for i, (name, _rule) in enumerate(TG.PICTURES):
        src = work / "run" / name
        if not src.exists():
            print(f"shots/{name}: this moment of the crossing was never reached")
            continue
        shutil.move(str(src), str(kit / "shots" / name))
        if shots_only:
            light = ImageStat.Stat(Image.open(kit / "shots" / name).convert("L"))
            c = cover[i] or {"w": 0}
            print(f"shots/{name}: mean brightness {light.mean[0]:.0f} of 255, contrast {light.stddev[0]:.0f}, "
                  f"vehicle {c['w'] * 100:.0f}% of the frame width")
    return report(kit, res, measured, notes)


def grade(kit, label, tokens, reasoning):
    T = task_of(kit)
    main_ts, work = kit / T["file"], kit / ".check"
    if not main_ts.exists():
        sys.exit(f"no {T['file']} in {kit}")
    src, mins = main_ts, None
    if (work / "started").exists():
        t0 = float((work / "started").read_text())
        mins = max(0.0, (main_ts.stat().st_mtime - t0) / 60)
        limit = limit_of(kit)
        if mins > limit:
            old = [f for f in sorted((work / "history").glob("*" + main_ts.suffix)) if float(f.stem) <= limit]
            if not old:
                sys.exit(f"{main_ts.name} is from minute {mins:.0f} and check.py saw no version within {limit} minutes")
            src = old[-1]
            print(f"{main_ts.name} is from minute {mins:.0f}: grading the version of minute {float(src.stem):.0f} instead")
            mins = float(limit)
    if tokens is None and (work / "usage.json").exists():  # written by dsh_run.py
        used = json.loads((work / "usage.json").read_text(encoding="utf-8"))
        tokens, reasoning = used["tokens"], used["reasoning_tokens"]
    out = HERE / f"answers_{T['suite']}" / label
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, out / (T["id"] + main_ts.suffix))
    meta = {"minutes": round(mins, 1) if mins is not None else None, "tokens": tokens, "reasoning_tokens": reasoning}
    (out / (T["id"] + ".json")).write_text(json.dumps({k: v for k, v in meta.items() if v is not None}), encoding="utf-8")
    return subprocess.run([sys.executable, str(HERE / "run_eval.py"), "--suite", T["suite"], "--from-file", str(out),
                           "--label", label], cwd=HERE).returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, help="make a new task folder here")
    ap.add_argument("--task", choices=sorted(TASKS), default="bwp", help="which task --out prepares (default bwp)")
    ap.add_argument("--photo", type=Path, default=None, help="--task bradley: the reference photo, copied as reference.png")
    for v in ("front", "side", "rear"):
        ap.add_argument(f"--{v}", type=Path, default=None, help=f"--quality high: a photo of the same version from the {v}")
    ap.add_argument("--extra", type=Path, nargs="+", default=[], help="--quality high: more photos of the same version, to look at")
    ap.add_argument("--start-from", type=Path, default=None, help="--quality high: an earlier task folder, or its build_vehicle.py")
    ap.add_argument("--fixes", type=Path, default=None, help="--start-from: a list of faults to correct")
    ap.add_argument("--paint-from", type=Path, default=None, help="--start-from: an earlier task folder, or script, with better paint")
    ap.add_argument("--quality", choices=["normal", "high"], default="normal", help="--task bradley: high = 120 min and review rounds")
    ap.add_argument("--harness", choices=["claude", "dsh"], default="claude", help="the agent: dsh adds run_dsh.sh for DeepSeek Harness")
    ap.add_argument("--grade", type=Path, help="grade the work in a task folder")
    ap.add_argument("--label", default="", help="run name for --grade, e.g. DeepSeek-V4.1-Flash-1214-UD-Q2_K_XL-32k-deepcode")
    ap.add_argument("--tokens", type=int, default=None)
    ap.add_argument("--reasoning-tokens", type=int, default=None)
    a = ap.parse_args()
    if a.out:
        if a.photo and not a.photo.is_file():
            ap.error(f"no such photo: {a.photo}")
        if a.task == "bradley" and not a.photo:
            print("No --photo: the agent gets only the description. Say so in the label, e.g. -nophoto.")
        if a.quality == "high" and (a.task != "bradley" or not a.photo):
            ap.error("--quality high needs --task bradley and --photo")
        views = {v: getattr(a, v) for v in ("front", "side", "rear") if getattr(a, v)}
        views.update({f"extra{i}": f for i, f in enumerate(a.extra, 1)})
        if views and a.quality != "high":
            ap.error("--front, --side, --rear and --extra need --quality high")
        for f in views.values():
            if not f.is_file():
                ap.error(f"no such photo: {f}")
        start = a.start_from
        if start:
            start = start / "build_vehicle.py" if start.is_dir() else start
            if a.quality != "high" or not start.is_file():
                ap.error("--start-from needs --quality high and a folder with build_vehicle.py")
        paint = a.paint_from
        if paint and paint.is_dir():
            paint = paint / "build_vehicle.py"
        for f in (a.fixes, paint):
            if f and not (start and f.is_file()):
                ap.error(f"--fixes and --paint-from need --start-from and a file that exists: {f}")
        make(a.out.resolve(), TASKS[a.task], a.photo, a.quality == "high", views, start, a.fixes, paint, a.harness)
    elif a.grade and a.label:
        sys.exit(grade(a.grade.resolve(), a.label, a.tokens, a.reasoning_tokens))
    else:
        ap.error("use --out FOLDER, or --grade FOLDER --label NAME")


if __name__ == "__main__":
    main()
