#!/usr/bin/env python3
"""A folder in which a coding agent (Claude Code with local-coder, Deep Code, ...) does a game-building task.

    --task bwp       a scene with a swimming BWP-1, TypeScript + Three.js (default)
    --task bradley   a 3D model of an M2A2 Bradley, a Blender script; add --photo FILE, the reference photo (not in the repo)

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
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT_MIN = 60
TASKS = {"bwp": {"id": "g1_amphibious", "suite": "game", "file": "main.ts", "rules": "AGENTS.md"},
         "bradley": {"id": "m1_bradley", "suite": "model3d", "file": "build_vehicle.py", "rules": "AGENTS.blender.md"}}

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
    return next(t for t in TASKS.values() if t["id"] == tid)


def python_cmd():
    """How to call this same Python from the agent's shell: 'python', 'python3', or the full path (a venv:
    the agent may start from a terminal or an app in which it is not active)."""
    for name in ("python", "python3") if sys.prefix == sys.base_prefix else ():
        found = shutil.which(name)
        if found and Path(found).absolute() == Path(sys.executable).absolute():
            return name
    return f'"{sys.executable}"' if " " in sys.executable else sys.executable


def make(out, T, photo):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        sys.exit(f"{out} is not empty: choose a new folder")
    rules = (HERE / "prompts" / "game" / T["rules"]).read_text(encoding="utf-8")
    rules = rules.replace("python check.py", f"{python_cmd()} check.py")
    (out / ".deepcode").mkdir()
    settings = json.loads((HERE / "prompts" / "game" / "deepcode.settings.json").read_text(encoding="utf-8"))
    if photo:
        from PIL import Image
        img = Image.open(photo).convert("RGB")
        img.thumbnail((1600, 1600))
        img.save(out / "reference.png")
        settings["multimodal"] = "on"
    (out / ".deepcode" / "settings.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
    for name, text in (("AGENTS.md", rules), ("CLAUDE.md", rules), ("TASK.md", task_text(T)), ("check.py", CHECK_PY),
                       ("kit.json", json.dumps({"repo": str(HERE), "task": T["id"]}, indent=1)),
                       (".gitignore", ".check/\nshots/\n__pycache__/\n")):
        (out / name).write_text(text, encoding="utf-8")
    if shutil.which("git"):  # local-coder shows the agent's changes with git diff
        for a in (["init", "-q"], ["add", "-A"],
                  ["-c", "user.name=kit", "-c", "user.email=kit@localhost", "commit", "-qm", "Task"]):
            subprocess.run(["git", *a], cwd=out, check=False)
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
    print(f"{sum(res.values())}/{len(res)} passed, {minutes_used(kit):.0f} of {LIMIT_MIN} minutes used")
    return 0 if all(res.values()) else 1


def check_model(kit, script, shots):
    import tasks_blender as TB
    code, measured = remember(kit, script), {}
    task = TB.BLENDER_TASKS[0]
    res, notes = TB.run_blender_task(task, code, kit / ".check" / "run", shots=shots, checks=not shots, say=measured.__setitem__)
    if shots:
        res = {"script_runs": res["script_runs"]}
        (kit / "shots").mkdir(exist_ok=True)
        for name in TB.SHOTS:
            if (kit / ".check" / "run" / name).exists():
                shutil.move(str(kit / ".check" / "run" / name), str(kit / "shots" / name))
                print(f"wrote shots/{name}")
    return report(kit, res, measured, notes)


def check(kit, argv):
    """What the kit's check.py runs. Returns the exit code: 0 when every check passes."""
    work = kit / ".check"
    work.mkdir(exist_ok=True)
    if "--start" in argv:
        if not (work / "started").exists():
            (work / "started").write_text(str(time.time()))
        print(f"Clock started. {LIMIT_MIN} minutes.")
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
        if mins > LIMIT_MIN:
            old = [f for f in sorted((work / "history").glob("*" + main_ts.suffix)) if float(f.stem) <= LIMIT_MIN]
            if not old:
                sys.exit(f"{main_ts.name} is from minute {mins:.0f} and check.py saw no version within {LIMIT_MIN} minutes")
            src = old[-1]
            print(f"{main_ts.name} is from minute {mins:.0f}: grading the version of minute {float(src.stem):.0f} instead")
            mins = float(LIMIT_MIN)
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
        make(a.out.resolve(), TASKS[a.task], a.photo)
    elif a.grade and a.label:
        sys.exit(grade(a.grade.resolve(), a.label, a.tokens, a.reasoning_tokens))
    else:
        ap.error("use --out FOLDER, or --grade FOLDER --label NAME")


if __name__ == "__main__":
    main()
