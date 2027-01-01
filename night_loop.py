#!/usr/bin/env python3
"""Improves the BWP scene, the Bradley model or a model of any object round by round, for hours, with a local model: review, build, check, compare, keep the better version.

    python3 night_loop.py OUT --start answers_game/<run>/g1_amphibious.ts [--hours 7] [--photos FILE ...] [--fixes FILE]
    python3 night_loop.py OUT --task bradley --start answers_model3d/<run>/m1_bradley.py --photo FILE [--side FILE --front FILE --rear FILE --extra FILE ...]
    python3 night_loop.py OUT --object FOLDER [--start build_vehicle.py]     any object, described in a folder by object_model.py; without --start it is first built from nothing
    python3 night_loop.py OUT                     go on with a loop that was stopped
    python3 night_loop.py OUT --grade LABEL       grade the best version (end the label with -loop)

The work goes from large to small, in stages: 1. overall shape, 2. main parts, 3. small parts, 4. paint and light, 5. the whole picture. Every round:
  1. three reviewers (new conversations that see only the pictures, black and white before stage 4) give every known fault of this stage a new
     score from 0 (gone) to 10 (seen at first glance) and add new ones. The middle score counts, and a new fault only if two of them name it.
     Measured faults (the goals of check.py) have a fixed score: 7, the open hole in the side 10.
  2. a builder (a new Claude Code session on the same server) gets only the 3 largest faults, in a folder of its own, at most --round-min minutes
  3. this program runs the checks and takes the pictures itself; a version that fails a check it passed before is thrown away
  4. a judge (new conversations) sees old and new for four moments, in both orders, without knowing which is which, and looks only at what the
     stage is about. A moment counts only when both orders give the same answer. The new version is kept if it wins at least two moments and more
     than the old one. Bradley: the judge also sees the photograph, a version that meets fewer of the measured goals is thrown away, and one
     that meets more is kept when it wins as many moments as the old one.
  A fault that was tried twice without success goes to the end of the list. The next stage begins when no fault of 4 or more is left, after two lost
  rounds in a row, or when the share of the time for this stage is used (30, 25, 15 and 30 %).

OUT gets best/ (the best version and its pictures), rounds/NN/ (everything of each round), LOG.md and overview.jpg.
--claude MODEL [--effort medium] uses the Claude account of this computer for all three jobs instead of a local server; --rounds N stops after N rounds.
The server must speak the OpenAI and the Anthropic API and see pictures (basalt with --vision dynamic). Ctrl+C stops; nothing is lost.
"""
import argparse
import base64
import contextlib
import io
import json
import os
import random
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOTS = ("land.png", "entry.png", "river.png", "exit.png")
# the stages, from large to small: name, what belongs to it, what does not
STAGES = [
    ("the overall shape", "proportions and outline of the hull, the front plate, the nose, the sides and the turret, the place of the large masses; the lie of the banks and the river",
     "small parts, colour, dirt, light"),
    ("the main parts", "wheels, tracks, skirts, gun, trim vane, hatches; the shapes of trees, bushes, reeds and grass; the form of waves, wake and shore line", "bolts and other small parts, colour, dirt, light"),
    ("the small parts", "welds, bolts, ribs, handles, periscopes, lamps, track links; leaves, stones, foam and spray", "the overall shape, colour, light"),
    ("paint, colour and light", "paint, dust, mud, wetness, wear; colours of water, ground and plants; sun, shadows, haze, sky", "the shape of anything"),
    ("the whole picture", "whatever tells you first that this is not a photograph", "nothing"),
]
GREY_UNTIL = 3  # before this stage the reviewer and the judge see black and white pictures: colour must not decide about shapes
SHARES = (0.30, 0.25, 0.15, 0.30)
SHARES_DIMS = (0.40, 0.25, 0.10, 0.25)  # with the numbers of a drawing there is more to correct in the shape
REVIEWERS = 3
LARGEST = {15: 10}  # goals that weigh more than the others: the open hole in the side
GOOD_ENOUGH, MEASURED = 4, 7  # a stage ends when every fault scores less; the score of an open goal
GOAL_STAGE = (3, 0, 1, 0, 3, 3, 0, 0, 1, 1, 2, 1, 1, 2, 2, 0, 0)  # the stage of each goal of make_game_kit.goal_list, in its order
REVIEW = """You review pictures of a 3D scene that should look like photographs of a real BMP-1 (BWP-1) tracked vehicle that drives into a river, swims
across and climbs out. {photos}The other pictures are from the scene: four moments of the crossing, then enlarged parts with the vehicle.

Look only at {focus}: {detail}. Leave out: {leave}.

{known}List the worst new faults, at most 5, the worst first. Each one must be something that you see in the pictures: name the
picture and the place, say what is wrong, and what it should look like instead, so exactly that a programmer who sees the same pictures can correct
it. No praise, no general advice. One fault is one thing, not a list.
Before you answer, check one after the other: Are there holes or gaps through which one looks inside or sees the ground? How long, high and wide is every
part against the length of the vehicle, here and in reality? Is a part missing, doubled, floating or in the wrong place?
Score every fault from 1 to 10 by how much it spoils the likeness: 10 = seen at first glance even in a tiny picture; 7 = clear at normal size; 4 = seen only
in a direct comparison; 1 = seen only when enlarged. Large shapes come before small ones. Do not give the same score to all.
Answer only with JSON: {{"known": [{{"id": 1, "score": 0}}], "new": [{{"where": "...", "wrong": "...", "should": "...", "score": 1}}]}}"""
JUDGE = """Two versions of the same moment in a 3D scene: a BMP-1 (BWP-1) tracked vehicle crosses a river. Picture A comes first, picture B second.
Which one looks more like a photograph of the real thing? Look at the shape and the surface of the vehicle, the plants, the ground, the water and the light. Broken
or missing parts, flicker, holes and glaring colours count heavily against a picture. More detail is better only if it looks natural.
Answer only with JSON: {"winner": "A" or "B", "why": "one sentence"}"""
STAGES_BRADLEY = [
    ("the overall shape", "proportions, outline and angles of the hull, front plate, nose, side armour in two layers, turret, launcher and gun: heights, lengths, widths, holes and gaps",
     "small parts, colour, dirt"),
    ("the main parts", "wheels, the path of the track, sprocket, idler, mudguards, mantlet, launcher, sights, hatches, headlight boxes, the ramp with its door, rear boxes: their shape, size and place",
     "bolts and other small parts, colour, dirt"),
    ("the small parts", "armour tiles, bolts, handles, hinges, shackles, vision blocks, grilles, track links, cable, smoke launchers, bevels", "the overall shape, colour, dirt"),
    ("paint and dirt", "paint colour, dust, dried mud with ragged edges, streaks, wear; what is too clean, too even or has a visible pattern", "the shape of anything"),
    ("the whole picture", "whatever tells you first that this is not the vehicle in the photograph", "nothing"),
]
REVIEW_BRADLEY = """You review pictures of a 3D model that should look like a photograph of a real M2A2 Bradley. {photos}The other pictures are renders of the model: from
the front left, the side, the rear right and close to the turret, then enlarged parts.

The front left photograph decides what belongs to the vehicle. The others show other vehicles of the same type: use them for sizes, and for the sides that the
first one does not show. Never ask for a part that the front left photograph would show and does not, such as a large louvred grille or a brown panel in
the side armour, and never ask to remove one that it shows, such as the rows of armour tiles on the front plate. The toothed sprocket is at the front, the
open wheel with spokes at the rear is the idler: that is right.

Compare the model with the photographs. Look only at {focus}: {detail}. Leave out: {leave}.

{known}List the worst new faults, at most 5, the worst first. Each one must be something that you see in the pictures: name the
picture and the place, say what is wrong, and what it should look like instead, with sizes against the vehicle, so exactly that a programmer who sees the same pictures can correct
it. The hatches are meant to be closed. Leave out crew, nets, ropes and bags, the ground and the background. No praise, no general advice. One fault is one thing, not a list.
Before you answer, check one after the other: Are there holes or gaps through which one looks inside or sees the ground? How long, high and wide is every
part against the length of the vehicle, here and in reality? Is a part missing, doubled, floating or in the wrong place?
Score every fault from 1 to 10 by how much it spoils the likeness: 10 = seen at first glance even in a tiny picture; 7 = clear at normal size; 4 = seen only
in a direct comparison; 1 = seen only when enlarged. Large shapes come before small ones. Do not give the same score to all.
Answer only with JSON: {{"known": [{{"id": 1, "score": 0}}], "new": [{{"where": "...", "wrong": "...", "should": "...", "score": 1}}]}}"""
JUDGE_BRADLEY = """The first picture is a photograph of a real M2A2 Bradley. Then come two versions of a 3D model of it, seen from about the same side: picture A, then picture B.
Which one looks more like a photograph of the real vehicle? Look at the outline and the proportions, the shape of the parts, the paint with its dust and mud, and the
small parts. Leave out the background, crew and baggage; the photograph can be black and white, then the vehicle is still olive green. It can
show another vehicle of the same type: a brown panel or a large grille in its side armour does not count. Holes through which one looks into the vehicle, floating or broken parts and
artificial patterns count heavily against a picture. More detail is better only if it looks natural.
Answer only with JSON: {"winner": "A" or "B", "why": "one sentence"}"""
STAGES_OBJECT = [
    ("the overall shape", "proportions, outline and angles of the large bodies: heights, lengths, widths, curves, holes and gaps", "small parts, colour, dirt"),
    ("the main parts", "every part that one sees at once, and everything that turns or opens: its shape, size and place, and how it is joined to the rest", "bolts and other small parts, colour, dirt"),
    ("the small parts", "seams, bolts, rivets, handles, hinges, grilles, lamps, pipes, cables, treads, bevels", "the overall shape, colour, dirt"),
    ("paint and surface", "colours, gloss, glass, dust, dirt, wear; what is too clean or too dirty against the photograph, too even or has a visible pattern", "the shape of anything"),
    ("the whole picture", "whatever tells you first that this is not the real object", "nothing"),
]
REVIEW_OBJECT = """You review pictures of a 3D model that should look like a photograph of a real object: NAME. WHAT
{photos}The other pictures are renders of the model: at an angle from the front, from the side, from behind and from the front, then enlarged parts.

The main photograph, if there is one, decides what belongs to the object and its colour. Other photographs can show another one of the same type: use them for sizes, and for the
sides that the first one does not show. Never ask to remove a part that the main photograph shows, or to add one that it would show and does not.

Look only at {focus}: {detail}. Leave out: {leave}.
""" + REVIEW_BRADLEY[REVIEW_BRADLEY.index("\n{known}List"):].replace("The hatches are meant to be closed. Leave out crew, nets, ropes and bags, the ground and the background.", "Leave out people, loads, loose equipment, the ground and the background.").replace("the vehicle", "the object")
JUDGE_OBJECT = """You see two versions of a 3D model of this object, from the same side: NAME. If there is a photograph of the real one, it comes first. Then comes picture A, then picture B.
Which one looks more like a photograph of the real object? Look at the outline and the proportions, the shape of the parts, the surfaces and the small parts. Leave out the background, people
and loads; the photograph can be black and white and can show another one of the same type. Holes through which one looks inside, floating or broken parts and
artificial patterns count heavily against a picture. More detail is better only if it looks natural.
Answer only with JSON: {"winner": "A" or "B", "why": "one sentence"}"""
# per task: file of the work, id, suite, pictures that are judged, words for the reviewer and the judge, minutes of a round, rules for the builder
TASKS = {
    "bwp": {"file": "main.ts", "id": "g1_amphibious", "suite": "game", "shots": SHOTS, "stages": STAGES, "review": REVIEW, "judge": JUDGE, "minutes": 35, "rules": "AGENTS.loop.md"},
    "bradley": {"file": "build_vehicle.py", "id": "m1_bradley", "suite": "model3d", "shots": ("photo.png", "side.png", "rear.png", "detail.png"), "stages": STAGES_BRADLEY,
                "review": REVIEW_BRADLEY, "judge": JUDGE_BRADLEY, "minutes": 45, "rules": "AGENTS.loop.blender.md"},
    "object": {"file": "build_vehicle.py", "id": "object", "suite": "model3d", "shots": ("photo.png", "side.png", "rear.png", "front.png"), "stages": STAGES_OBJECT,
               "review": REVIEW_OBJECT, "judge": JUDGE_OBJECT, "minutes": 45, "rules": "AGENTS.loop.object.md"},
}
VIEWS = ("side", "front", "rear")
T = TASKS["bwp"]  # set in main()
PROMPT = "Read AGENTS.md, TASK.md and FIXES.md, then do the round."
PROMPT_FIRST = "Read AGENTS.md, TASK.md and DIMENSIONS.md, then build the first version."


class Server:
    def __init__(self, url):
        self.url, self.tokens = url.rstrip("/"), 0
        try:
            self.model = json.load(urllib.request.urlopen(self.url + "/v1/models", timeout=10))["data"][0]["id"]
        except (OSError, ValueError, LookupError) as e:
            sys.exit(f"No model at {url}: start the server first ({e})")

    def alive(self):
        try:
            return bool(json.load(urllib.request.urlopen(self.url + "/v1/models", timeout=20))["data"])
        except (OSError, ValueError, LookupError):
            return False

    def ask(self, text, pictures, max_tokens):
        """A new conversation with pictures; returns the JSON object in the answer, or the plain text."""
        content = [{"type": "text", "text": text}]
        for name, img in pictures:
            buf = io.BytesIO()
            img.convert("RGB").save(buf, "PNG")
            content += [{"type": "text", "text": name}, {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}}]
        body = json.dumps({"model": self.model, "messages": [{"role": "user", "content": content}], "max_tokens": max_tokens}).encode()
        req = urllib.request.Request(self.url + "/v1/chat/completions", body, {"content-type": "application/json", "authorization": "Bearer local"})
        for attempt in range(3):
            try:
                r = json.load(urllib.request.urlopen(req, timeout=1200))
                self.tokens += (r.get("usage") or {}).get("completion_tokens") or 0
                answer = r["choices"][0]["message"].get("content") or ""
                break
            except urllib.error.HTTPError as e:
                print(f"  the server refused: {e.code} {e.read()[:300]!r}")
                answer = ""
            except (OSError, ValueError, LookupError) as e:
                print(f"  no answer from the server: {e}")
                answer = ""
                wait_for(self)
            time.sleep(20 * (attempt + 1))
        return parsed(answer)

    def command(self, env):
        """What the builder's Claude Code needs to talk to this server."""
        m = self.model
        env.pop("ANTHROPIC_API_KEY", None)
        env.update({"ANTHROPIC_BASE_URL": self.url, "ANTHROPIC_AUTH_TOKEN": "local", "ANTHROPIC_MODEL": m, "ANTHROPIC_SMALL_FAST_MODEL": m,
                    "ANTHROPIC_DEFAULT_HAIKU_MODEL": m, "ANTHROPIC_DEFAULT_SONNET_MODEL": m, "ANTHROPIC_DEFAULT_OPUS_MODEL": m,
                    "CLAUDE_CODE_MAX_CONTEXT_TOKENS": os.environ.get("LOOP_CONTEXT") or "131072", "CLAUDE_CODE_MAX_OUTPUT_TOKENS": os.environ.get("LOOP_OUTPUT") or "32768",
                    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_TELEMETRY": "1"})
        return []


def parsed(answer):
    """The JSON object in an answer, or the plain text."""
    for m in sorted(re.findall(r"\{.*\}", answer, re.S), key=len, reverse=True):
        try:
            return json.loads(m)
        except ValueError:
            pass
    return answer


class Account:
    """The Claude account of this computer, through Claude Code, in place of a local server."""
    def __init__(self, model, effort):
        self.model, self.effort, self.tokens = model, effort, 0

    def command(self, env):
        # only the settings of the folder: hooks and plugins of the user do not belong to the test
        return ["--model", self.model, "--effort", self.effort, "--setting-sources", "project", "--disable-slash-commands"]

    def alive(self):
        return True

    def ask(self, text, pictures, max_tokens):
        with tempfile.TemporaryDirectory() as d:
            names = []
            for i, (name, img) in enumerate(pictures, 1):
                img.convert("RGB").save(Path(d) / f"{i:02d}.png")
                names.append(f"- {i:02d}.png: {name}")
            if names:
                text = "First open every one of these pictures with Read, in this order:\n" + "\n".join(names) + "\n\nIn your answer call the pictures by these titles, never by the file names.\n\n" + text
            for attempt in range(3):
                p = subprocess.run(["claude", "-p", text, *self.command({}), "--allowedTools", "Read", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}', "--output-format", "json"],
                                   cwd=d, capture_output=True, text=True, stdin=subprocess.DEVNULL)
                try:
                    r = json.loads(p.stdout)
                    if not r.get("is_error"):
                        self.tokens += (r.get("usage") or {}).get("output_tokens") or 0
                        return parsed(r.get("result") or "")
                except ValueError:
                    pass
                print(f"  no answer from Claude: {(p.stdout or p.stderr)[-300:]}")
                time.sleep(60 * (attempt + 1))
        return ""


def about_object(folder):
    """The object of this loop: its object.json, and its name in the words for the reviewer and the judge."""
    import object_model as OM
    s = OM.load(folder / "object.json")
    T["object"], T["dims"] = folder / "object.json", True
    T["review"] = REVIEW_OBJECT.replace("NAME", s["name"].translate({123: 40, 125: 41})).replace("WHAT", s["what"].translate({123: 40, 125: 41}))
    T["judge"] = JUDGE_OBJECT.replace("NAME", s["name"])
    return s


def far(e):
    """An error against the drawing, for people."""
    if T.get("object"):
        import object_model as OM
        return OM.percent(e)
    return f"{e:.2f} m"


def evaluate(code, wd):
    """The checks and the pictures of a version: {check: passed}, notes. In a process of its own: a scene can hang the browser."""
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    src = wd.with_name(wd.name + Path(T["file"]).suffix)
    src.write_text(code, encoding="utf-8")
    p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--evaluate", T["id"], str(src), str(wd), *([str(T["object"])] if T.get("object") else [])], start_new_session=True)
    try:
        p.wait(timeout=1200)
    except subprocess.TimeoutExpired:
        print("  it hangs: checks stopped after 20 minutes")
    finally:
        if p.poll() is None:
            os.killpg(p.pid, signal.SIGKILL)
        src.unlink(missing_ok=True)
    f = wd / "result.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else ({}, ["the checks did not finish"])


def evaluate_here(code, wd):
    """Pictures of twice the size lie in wd/big (bwp); the goals that are measured lie in wd/goals.json (bradley)."""
    if T.get("object"):
        import object_model as OM
        data = {}
        res, notes = OM.run(T["object"], code, wd, shots=True, say=data.__setitem__)
        if m := data.get("_data"):
            s = OM.load(T["object"])
            (wd / "goals.json").write_text(json.dumps(OM.goal_list(s, m)), encoding="utf-8")
            (wd / "shape.json").write_text(json.dumps({"error": OM.error(s, m), "off": OM.deviations(s, m)}), encoding="utf-8")
            OM.picture(s, m, wd / "outline.png")
        if (wd / "vehicle.glb").exists():
            from view_model import make_view
            make_view(wd / "vehicle.glb", wd / "view.html", OM.load(T["object"])["name"])
        (wd / "result.json").write_text(json.dumps([{k: bool(v) for k, v in res.items()}, notes]), encoding="utf-8")
        return
    if T["suite"] == "model3d":
        import make_game_kit as K
        import tasks_blender as TB
        data = {}
        res, notes = TB.run_blender_task(TB.BLENDER_TASKS[0], code, wd, shots=True, say=data.__setitem__)
        try:
            (wd / "goals.json").write_text(json.dumps(K.goal_list(data["_data"])), encoding="utf-8")
            import bradley_shape as B
            (wd / "shape.json").write_text(json.dumps({"error": B.error(data["_data"]), "off": B.deviations(data["_data"])}), encoding="utf-8")
            B.picture(data["_data"], wd / "outline.png")
        except (KeyError, IndexError, TypeError):
            pass
        for d in ("build1", "build2"):
            shutil.rmtree(wd / d, ignore_errors=True)
        (wd / "result.json").write_text(json.dumps([{k: bool(v) for k, v in res.items()}, notes]), encoding="utf-8")
        return
    import run_eval as R
    import tasks_game as TG
    from playwright.sync_api import sync_playwright
    R.setup_ts_env()
    task = dict(next(t for t in TG.THREE_TASKS if t["id"] == "g1_amphibious"), standalone=False)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None,
                                     args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        try:
            res, notes = R.run_three_task(task, code, wd, browser)
            if all((wd / s).exists() for s in SHOTS):
                (wd / "big").mkdir()
                page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
                ctx = R.Ctx(page)
                ctx.workdir = wd / "big"
                try:
                    page.goto((wd / "index.html").as_uri())
                    page.wait_for_function("window.__ready === true", timeout=60000)
                    cover = TG.pictures(ctx)
                    (wd / "big" / "cover.json").write_text(json.dumps(cover))
                except Exception as e:  # only the enlarged parts are missing then
                    notes.append(f"no large pictures: {type(e).__name__}")
        finally:
            browser.close()
    (wd / "result.json").write_text(json.dumps([{k: bool(v) for k, v in res.items()}, notes]), encoding="utf-8")


def goals_of(wd):
    """(met, texts of the open goals) of an evaluated version."""
    f = wd / "goals.json"
    g = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    return sum(bool(ok) for _t, ok in g), [t for t, ok in g if not ok]


def shape_of(wd):
    """(all deviations from the drawing together in metres, the list), or (None, []) without the numbers of a drawing."""
    f = wd / "shape.json"
    if not T.get("dims") or not f.exists():
        return None, []
    d = json.loads(f.read_text(encoding="utf-8"))
    return d["error"], [x for x in d["off"] if x["off"] > x["tol"]]


def all_measures(wd):
    """{name: deviation} of every measure, also the ones within their tolerance."""
    f = wd / "shape.json"
    return {d["name"]: d for d in json.loads(f.read_text(encoding="utf-8"))["off"]} if T.get("dims") and f.exists() else {}


def spoiled(old, new):
    """Measures that got much worse: one broken part must not hide behind many small improvements."""
    extra = lambda d: max(0.0, d["off"] - d["tol"])
    old, new = all_measures(old), all_measures(new)
    return [d["text"] for k, d in new.items() if k in old and extra(d) > extra(old[k]) + 0.15]


def review_pictures(wd, photos):
    from PIL import Image
    if T["suite"] == "model3d":
        out = [(f"Photograph, {p.stem.replace('reference_', '').replace('reference', 'front left, the one that decides the colour')}:", Image.open(p)) for p in photos]
        out += [(f"Model, {s[:-4]}:", Image.open(wd / s)) for s in T["shots"]]
        halves = [("photo.png", (0.02, 0.1, 0.52, 0.95), "left half"), ("photo.png", (0.48, 0.1, 0.98, 0.95), "right half")]
        for s, box, name in halves if T.get("object") else (("photo.png", (0, 0.35, 0.6, 1), "nose and front"), ("photo.png", (0.4, 0.2, 1, 0.85), "side armour and wheels"), ("side.png", (0, 0.45, 0.6, 0.9), "running gear")):
            img = Image.open(wd / s)
            w, h = img.size
            part = img.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
            out.append((f"Model, {s[:-4]}, enlarged, {name}:", part.resize((1200, round(1200 * part.height / part.width)))))
        return out
    out = [(f"Photo of the real vehicle or place {i}:", Image.open(p)) for i, p in enumerate(photos, 1)]
    out += [(f"Scene, {s[:-4]}:", Image.open(wd / s)) for s in SHOTS]
    f = wd / "big" / "cover.json"
    for s, c in zip(SHOTS, json.loads(f.read_text()) if f.exists() else []):
        if c and (wd / "big" / s).exists() and s in ("land.png", "river.png"):
            img = Image.open(wd / "big" / s)
            w, h = img.size
            cx, cy, half = (c["cx"] + 1) / 2 * w, (1 - c["cy"]) / 2 * h, max(200, min(0.62 * c["w"] * w, w / 2))
            x, y = min(max(cx - half, 0), w - 2 * half), min(max(cy - half * 0.56, 0), max(0, h - 1.12 * half))
            out.append((f"Scene, {s[:-4]}, enlarged:", img.crop((int(x), int(y), int(x + 2 * half), int(y + 1.12 * half)))))
    return out


def photo_for(shot, photos):
    """The photograph from about the same side, for the judge of the Bradley."""
    same = [p for p in photos if p.stem == f"reference_{shot[:-4]}"]
    return (same or photos[:1] or [None])[0]


def judge(server, old, new, photos, stage, rng):
    """Moments that the new version wins, that it loses, and the reasons. A moment counts only when both orders give the same answer."""
    from PIL import Image
    name, detail, _leave = T["stages"][stage]
    text = T["judge"]
    if stage < len(T["stages"]) - 1:
        text = text.replace("Answer only", f"This time only {name} decides: {detail}. " + ("The pictures are black and white on purpose. " if stage < GREY_UNTIL else "") + "Answer only")
    show = lambda f: Image.open(f).convert("L" if stage < GREY_UNTIL else "RGB")
    wins, losses, why = 0, 0, []
    numbers = stage < 2 and T.get("dims")  # there the judge can only stop what looks broken: two moments are enough
    for s in T["shots"][::2] if numbers else T["shots"]:
        ref = photo_for(s, photos) if T["suite"] == "model3d" else None
        seen = [("Photograph:", show(ref))] if ref else []
        first, votes = rng.random() < 0.5, []
        for new_is_a in (first, not first):
            a, b = (new, old) if new_is_a else (old, new)
            r = server.ask(text, [*seen, ("Picture A:", show(a / s)), ("Picture B:", show(b / s))], 8000)
            w = str(r.get("winner", "")).strip().upper() if isinstance(r, dict) else ""
            if w in ("A", "B"):
                votes.append((w == "A") == new_is_a)
                why.append(f"{s[:-4]}: {'new' if votes[-1] else 'old'} ({r.get('why', '')})")
        if len(votes) == 2 and votes[0] == votes[1]:
            wins, losses = wins + votes[0], losses + (not votes[0])
        else:
            why.append(f"{s[:-4]}: does not count, the two orders disagree")
    return wins, losses, why


def make_object_round(folder, code, faults, best, photos, minutes):
    """The builder's folder for any object; without best it is the first version, from nothing."""
    import make_game_kit as K
    import object_model as OM
    s = OM.load(T["object"])
    folder.mkdir(parents=True)
    read = lambda n: (HERE / "prompts" / "game" / n).read_text(encoding="utf-8")
    rules = (read(T["rules"]) if best else read("AGENTS.first.object.md")) + read("AGENTS.surface.object.md")
    rules = rules.replace("LIMIT", str(minutes)).replace("python check.py", f"{K.python_cmd()} check.py")
    texts = {"AGENTS.md": rules, "CLAUDE.md": rules, "TASK.md": OM.task_text(s), "DIMENSIONS.md": OM.table(s), "check.py": K.CHECK_PY, ".gitignore": ".check/\nshots/\n__pycache__/\n",
             "kit.json": json.dumps({"repo": str(HERE), "task": "object", "limit": minutes, "rounds": 0, "loop": True, "object": str(T["object"])}, indent=1)}
    if best:
        texts.update({T["file"]: code, "FIXES.md": faults})
    for n, text in texts.items():
        (folder / n).write_text(text, encoding="utf-8")
    for p in photos:
        shutil.copy(p, folder / p.name)
    if (T["object"].parent / "drawing.png").exists():
        shutil.copy(T["object"].parent / "drawing.png", folder / "reference_drawing.png")
    if best:
        (folder / "before").mkdir()
        for n in (*T["shots"], "outline.png"):
            if (best / n).exists():
                shutil.copy(best / n, folder / "before" / n)


def first_version(server, out, photos, minutes):
    """Builds the object from nothing; the last version that makes pictures. Returns the code, minutes and tokens."""
    for attempt in range(3):
        wait_for(server)
        folder, t0 = out / "rounds" / "first", time.time()
        shutil.rmtree(folder, ignore_errors=True)
        make_object_round(folder, "", "", None, photos, minutes)
        print(f"Building the first version from nothing, at most {minutes} minutes ...", flush=True)
        tokens = build(server, folder, minutes, PROMPT_FIRST)
        for code in candidates(folder, ""):
            evaluate(code, out / "rounds" / "00" / "result")
            if all((out / "rounds" / "00" / "result" / s).exists() for s in T["shots"]):
                return code, (time.time() - t0) / 60, tokens
        print("  no version that makes pictures; again")
    sys.exit("No first version after three attempts. See .check/claude.err in rounds/first")


def make_round(folder, code, faults, best, photos, minutes):
    if T.get("object"):
        return make_object_round(folder, code, faults, best, photos, minutes)
    import make_game_kit as K
    named = {p.stem.replace("reference_", ""): p for p in photos if p.stem != "reference"}
    bradley = T["suite"] == "model3d"
    with contextlib.redirect_stdout(io.StringIO()):
        K.make(folder, K.TASKS["bradley" if bradley else "bwp"], photos[0] if bradley else None, bradley, named if bradley else None)
    rules = (HERE / "prompts" / "game" / T["rules"]).read_text(encoding="utf-8")
    if bradley:  # how surfaces and shapes are made, and the tools: the same as for the high quality folders
        hq = (HERE / "prompts" / "game" / "AGENTS.blender.hq.md").read_text(encoding="utf-8")
        rules += hq[hq.index("## Surface"):]
    rules = rules.replace("LIMIT", str(minutes)).replace("python check.py", f"{K.python_cmd()} check.py")
    for n in ("AGENTS.md", "CLAUDE.md"):
        (folder / n).write_text(rules, encoding="utf-8")
    info = json.loads((folder / "kit.json").read_text(encoding="utf-8"))
    (folder / "kit.json").write_text(json.dumps({**info, "limit": minutes, "loop": True, "dims": bool(T.get("dims"))}, indent=1), encoding="utf-8")
    (folder / T["file"]).write_text(code, encoding="utf-8")
    (folder / "FIXES.md").write_text(faults, encoding="utf-8")
    (folder / "before").mkdir()
    for s in T["shots"]:
        shutil.copy(best / s, folder / "before" / s)
    if bradley:
        if T.get("dims"):
            import bradley_shape as B
            (folder / "DIMENSIONS.md").write_text(B.table(), encoding="utf-8")
            if (best / "outline.png").exists():
                shutil.copy(best / "outline.png", folder / "before" / "outline.png")
            if (best.parent / "drawing.png").exists():
                shutil.copy(best.parent / "drawing.png", folder / "reference_drawing.png")
            more = ("\n## Shape and sizes: `DIMENSIONS.md` decides\n\n`DIMENSIONS.md` holds the corners of all outlines in metres, read from a drawing of this vehicle. For shapes, sizes and places it comes "
                    "before every photo. Take the numbers over into the script as constants or as lists of corners and build the shape from them. When a part is far off, write its function again from these corners instead "
                    f"of moving old corners. `{K.python_cmd()} check.py` prints what is still off in metres, the largest first, and draws `shots/outline.png`: look at it after every change of a shape. Parts that are "
                    "fixed to a moved part (bolts, handles, lights, skirts) move with it.\n")
            for n in ("AGENTS.md", "CLAUDE.md"):
                (folder / n).write_text(rules + more, encoding="utf-8")
        return
    from PIL import Image
    for i, p in enumerate(photos, 1):
        img = Image.open(p).convert("RGB")
        img.thumbnail((1600, 1600))
        img.save(folder / f"photo_{i}.png")


def leftovers(folder):
    """End what the builder's session left running in its folder: a Blender that nobody waits for can fill the RAM (Linux)."""
    for f in Path("/proc").glob("[0-9]*/cwd"):
        try:
            if int(f.parent.name) != os.getpid() and Path(os.readlink(f)).is_relative_to(folder):
                os.kill(int(f.parent.name), signal.SIGKILL)
        except (OSError, ValueError):
            continue


def wait_for(server):
    """Until the server answers; after a crash of the server the loop goes on by itself when it is back."""
    told = False
    while not server.alive():
        if not told:
            print(f"\n!!! {time.strftime('%H:%M')} The model server does not answer. Start it again; the loop waits and goes on by itself.", flush=True)
            told = True
        time.sleep(15)
    if told:
        print(f"{time.strftime('%H:%M')} The server is back.", flush=True)
    return told


def build(server, folder, minutes, prompt=None):
    """One Claude Code session on the local server. Returns its output tokens."""
    from dsh_run import short
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    extra = server.command(env)
    real = os.environ.get("BLENDER") or shutil.which("blender")
    if T["suite"] == "model3d" and os.name == "posix" and real:  # a `blender` that the builder starts itself gets the same limits as in check.py
        bins = folder / ".check" / "bin"
        bins.mkdir(parents=True, exist_ok=True)
        (bins / "blender").write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(HERE / "tasks_blender.py"))} --run "$@"\n', encoding="utf-8")
        (bins / "blender").chmod(0o755)
        env.update({"BLENDER": os.path.abspath(real), "PATH": f"{bins}{os.pathsep}{env.get('PATH', '')}"})
    env.update({"DISABLE_AUTOUPDATER": "1", "BASH_DEFAULT_TIMEOUT_MS": "600000", "BASH_MAX_TIMEOUT_MS": "600000"})
    err = open(folder / ".check" / "claude.err", "w") if (folder / ".check").mkdir(exist_ok=True) is None else None
    p = subprocess.Popen(["claude", "-p", prompt or PROMPT, *extra, "--output-format", "stream-json", "--verbose", "--permission-mode", "acceptEdits",
                          "--allowedTools", "Read,Edit,Write,Glob,Grep,Bash", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}'],
                         cwd=folder, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err, text=True, encoding="utf-8", errors="replace", start_new_session=True)

    def stop(sig=signal.SIGTERM):
        if p.poll() is None:
            os.killpg(p.pid, sig)

    def late():
        print("  the time of this round is over")
        stop()
        time.sleep(10)
        stop(signal.SIGKILL)
    timer = threading.Timer((minutes + 3) * 60, late)
    timer.daemon = True
    timer.start()
    t0, tokens = time.time(), {}
    try:
        with open(folder / ".check" / "claude.jsonl", "w", encoding="utf-8") as log:
            for line in p.stdout:
                log.write(line)
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                msg = e.get("message") if isinstance(e.get("message"), dict) else {}
                if e.get("type") == "result" and (e.get("usage") or {}).get("output_tokens"):
                    tokens = {"all": e["usage"]["output_tokens"]}
                if e.get("type") == "result":  # do not wait for the end of the stream: a process left in the background can keep it open
                    break
                if e.get("type") != "assistant":
                    continue
                tokens[msg.get("id")] = max(tokens.get(msg.get("id"), 0), (msg.get("usage") or {}).get("output_tokens") or 0)
                for b in msg.get("content") or []:
                    at = f"  [{(time.time() - t0) / 60:4.1f}]"
                    if b.get("type") == "tool_use":
                        i = b.get("input") or {}
                        print(f"{at} {b.get('name')}: {short(i.get('command') or i.get('file_path') or i.get('pattern') or '', 120)}", flush=True)
                    elif b.get("type") == "text":
                        print(f"{at} {short(b.get('text'), 200)}", flush=True)
        try:
            p.wait(timeout=30)
        except subprocess.TimeoutExpired:
            stop(signal.SIGKILL)
            p.wait()
    except KeyboardInterrupt:
        stop()
        raise
    finally:
        timer.cancel()
        leftovers(folder)
    if "all" not in tokens:  # stopped by the time limit: the stream lacks the totals, Claude Code's own transcript has them
        for f in (Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(folder))).glob("**/*.jsonl"):
            for line in open(f, encoding="utf-8", errors="replace"):
                try:
                    msg = json.loads(line).get("message")
                except (ValueError, AttributeError):
                    continue
                if isinstance(msg, dict) and msg.get("role") == "assistant" and msg.get("id"):
                    tokens[msg["id"]] = max(tokens.get(msg["id"], 0), (msg.get("usage") or {}).get("output_tokens") or 0)
    return sum(tokens.values())


def candidates(folder, old):
    """The file as the builder left it, then the last other version that check.py saw (the time may end in the middle of a change)."""
    out = []
    for f in [folder / T["file"], *sorted((folder / ".check" / "history").glob("*" + Path(T["file"]).suffix), reverse=True)]:
        code = f.read_text(encoding="utf-8") if f.exists() else ""
        if code.strip() and code != old and code not in out:
            out.append(code)
    return out[:2]


def overview(out, state):
    """One row per kept version: the four moments."""
    from PIL import Image, ImageDraw, ImageFont
    rows = [("start", out / "rounds" / "00" / "result")] + [(f"round {r['n']}: {r['focus']} - {'kept' if r['kept'] else 'thrown away'}, {r['result']}", out / "rounds" / f"{r['n']:02d}" / "result")
                                                          for r in state["rounds"]]
    rows = [(t, d) for t, d in rows if all((d / s).exists() for s in T["shots"])]
    w, h = 480, 270
    img = Image.new("RGB", (4 * w, len(rows) * (h + 30)), (20, 20, 20))
    g, font = ImageDraw.Draw(img), ImageFont.load_default(18)
    for i, (t, d) in enumerate(rows):
        g.text((8, i * (h + 30) + 4), t, fill="white", font=font)
        for j, s in enumerate(T["shots"]):
            img.paste(Image.open(d / s).convert("RGB").resize((w, h)), (j * w, i * (h + 30) + 30))
    img.save(out / "overview.jpg", quality=88)


def save(out, state):
    (out / "state.json").write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
    text = [f"# {out.name}\n", f"Model {state['model']}, {state['minutes']:.0f} minutes, {state['tokens']} output tokens, "
            f"{sum(r['kept'] for r in state['rounds'])} of {len(state['rounds'])} rounds kept.\n"]
    if state["rounds"]:
        text += ["| Round | Stage | Open faults before it, points | Result | |", "|---|---|---|---|---|",
                 *(f"| {r['n']} | {r.get('stage', '')} {r['focus']} | {r.get('points') if r.get('points') is not None else ''} | {'**kept**' if r['kept'] else 'thrown away'} | {r['result']} |" for r in state["rounds"])]
    text += ["", *(f"- {h}" for h in state["history"])]
    if state["faults"]:
        text += ["\n## All faults\n", "The points are from the last review of that stage: what the last round of a stage corrected is still in the list.\n", "| Points | Stage | Tried | Fault |", "|---|---|---|---|",
                 *(f"| {f['score'] or 'gone'} | {f['stage'] + 1} | {f['tries']} | {f['text'].replace('|', '/')} |" for f in sorted(state["faults"], key=lambda f: -f["score"]))]
    for r in state["rounds"]:
        text += [f"\n## Round {r['n']}: {r['focus']} - {'kept' if r['kept'] else 'thrown away'}\n", f"{r['result']}; {r['minutes']:.0f} min, {r['tokens']} tokens\n", r["faults"], *(f"- vote {w}" for w in r.get("why", []))]
    (out / "LOG.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    overview(out, state)


def quotas(state, a):
    """How many rounds each unfinished stage may use: the time that is left, divided by their shares."""
    rounds, stage = max(1, a.last - len(state["rounds"]) if a.rounds else int((a.ends - time.time()) / 60 / (a.round_min + 10))), state["stage"]
    left = (SHARES_DIMS if T.get("dims") else SHARES)[stage:]
    return {stage + i: max(1, round(rounds * x / sum(left))) for i, x in enumerate(left)}


def measured_faults(best, stage):
    f = best / "goals.json"
    g = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    last = len(T["stages"]) - 1
    error, off = shape_of(best)
    # with the drawing, the goals about the gun, the skirt and the launcher would say the same thing twice
    twice = () if error is None or T.get("object") else (1, 7, 16)
    stages, scores = GOAL_STAGE, LARGEST
    if T.get("object"):
        from object_model import GOAL_STAGE as stages
        scores = {}
    shape = [{"id": f"s-{d['name']}", "text": f"**measured against the drawing**: {d['text']}", "score": min(10, round(4 + 10 * (d["off"] - d["tol"]))), "stage": d["stage"]}
             for d in off if stage in (d["stage"], last)]
    return shape + [{"id": f"m{i}", "text": f"**measured, not met yet**: {t}", "score": scores.get(i, MEASURED), "stage": stages[i]} for i, (t, ok) in enumerate(g) if not ok and i not in twice and stage in (stages[i], last)]


def review(state, server, best, photos, stage):
    """Scores the known faults of the stage again and adds new ones to state["faults"]."""
    name, detail, leave = T["stages"][stage]
    last = len(T["stages"]) - 1
    known = [f for f in state["faults"] if f["score"] > 0 and (f["stage"] == stage or stage == last)]
    text = ""
    if known:
        text = ("Known faults from earlier reviews. The model has changed since then: give each one a new score, 0 if you no longer see it.\n"
                + "\n".join(f"- id {f['id']} (was {f['score']}): {f['text']}" for f in known) + "\n\n")
    ask = T["review"].format(focus=name, detail=detail, leave=leave, known=text,
                             photos=f"The first {len(photos)} pictures are photographs: they show how it should look. " if photos else "")
    if stage < GREY_UNTIL:
        ask += "\nThe pictures are black and white on purpose."
    if measures := all_measures(best):
        ask += ("\nThe size and the position of these parts were measured against a drawing. The drawing decides, so do not report them as too long, too short, too high, too low, "
                "too large, too small or in the wrong place, however it looks in the pictures: " + ", ".join(measures) + ".")
    pictures = [(n, p.convert("L") if stage < GREY_UNTIL else p) for n, p in review_pictures(best, photos)]

    def score(x):
        try:
            return max(0, min(10, round(float(x))))
        except (TypeError, ValueError):
            return 5
    again, items = {}, []  # new scores of the known faults; new faults: (reviewer, score, text)
    readable = 0
    reviewers = 1 if stage == 1 and shape_of(best)[0] is not None else REVIEWERS  # where the numbers say most, one pair of eyes is enough
    for who in range(reviewers):
        r = server.ask(ask, pictures, 24000)
        if not isinstance(r, dict):
            print(f"  reviewer {who + 1} gave no list that can be read")
            continue
        readable += 1
        for k in r.get("known") if isinstance(r.get("known"), list) else []:
            if isinstance(k, dict) and "score" in k:
                again.setdefault(str(k.get("id")), {})[who] = score(k["score"])
        for f in (r.get("new") if isinstance(r.get("new"), list) else [])[:5]:
            if isinstance(f, dict) and f.get("wrong"):
                items.append((who, max(1, score(f.get("score", 5))), f"**{f.get('where', '')}**: {f['wrong']} It should be: {f.get('should', '')}"))
    if not readable:
        return False
    for f in known:
        got = sorted(again.get(str(f["id"]), {}).values())
        if got:
            now = got[len(got) // 2]
            if now < f["score"]:
                f["tries"] = 0  # it gets better: go on with it
            f["score"] = now
    added = agreed(server, known + measured_faults(best, stage), items) if readable > 1 else [(s, t) for _w, s, t in items]
    print(f"  {readable} reviewers named {len(items)} new faults; {len(added)} count because two of them agree" if readable > 1 else f"  one reviewer, {len(added)} new faults")
    for s, t in added:
        state["faults"].append({"id": len(state["faults"]) + 1, "stage": stage, "tries": 0, "score": s, "text": t})
    return True


def agreed(server, known, items):
    """The faults that at least two reviewers name, with the middle score: [(score, text)]. A conversation without pictures finds the same ones."""
    if not items:
        return []
    lines = [f"- K{f['id']}: {f['text']}" for f in known] + [f"- N{i} (reviewer {w + 1}): {t}" for i, (w, _s, t) in enumerate(items)]
    r = server.ask("Reviewers wrote down faults of the same model, each on their own. Put the entries that mean the same fault of the same part into one group, even if the words, the "
                   "sizes or the pictures they name differ. Entries about different parts or different faults never belong together. Entries with K are old ones. "
                   "Leave out entries that stand alone.\n\n" + "\n".join(lines) + '\n\nAnswer only with JSON: {"groups": [["N0", "N4"], ["K2", "N3"]]}', [], 12000)
    groups = r.get("groups") if isinstance(r, dict) else None
    if not isinstance(groups, list):  # better the worst fault of each reviewer than none
        return [(s, t) for i, (w, s, t) in enumerate(items) if s == max(x[1] for x in items if x[0] == w) and w not in {x[0] for x in items[:i] if x[1] == s}]
    out, used = [], set()
    for g in groups:
        names = [str(x) for x in g] if isinstance(g, list) else []
        mine = [int(x[1:]) for x in names if re.fullmatch(r"N\d+", x) and int(x[1:]) < len(items) and int(x[1:]) not in used]
        used.update(mine)
        if any(x.startswith("K") for x in names) or len({items[i][0] for i in mine}) < 2:
            continue
        middle = sorted((items[i] for i in mine), key=lambda x: x[1])[len(mine) // 2]
        out.append((middle[1], middle[2]))
    return out


def open_faults(state, best, stage):
    """What is still wrong in this stage, the largest first; what was tried twice in vain comes last."""
    last = len(T["stages"]) - 1
    out = [f for f in state["faults"] if f["score"] > 0 and (f["stage"] == stage or stage == last)]
    out += [{**f, "tries": state["measured_tries"].get(f["id"], 0)} for f in measured_faults(best, stage)]
    return sorted(out, key=lambda f: (f["tries"] >= 2, -f["score"], f["stage"]))


def next_stage(state, a, why):
    print(f"\n>>> Stage {state['stage'] + 1} ({T['stages'][state['stage']][0]}) is finished: {why}", flush=True)
    state["history"].append(f"stage {state['stage'] + 1} finished after round {len(state['rounds'])}: {why}")
    state["stage"] += 1
    state["stage_rounds"] = state["lost_in_a_row"] = 0
    a.quotas = quotas(state, a)  # time that a stage did not need goes to the next ones


def one_round(out, state, server, a, rng):
    n, best = len(state["rounds"]) + 1, out / "best"
    photos = sorted((out / "photos").glob("*"), key=lambda p: (p.stem != "reference", p.name))
    folder, t0, tok0 = out / "rounds" / f"{n:02d}", time.time(), server.tokens
    shutil.rmtree(folder, ignore_errors=True)  # a round that was interrupted
    given, last = out / "next_fixes.md", len(T["stages"]) - 1
    chosen, total = [], None
    if given.exists():
        faults, focus = given.read_text(encoding="utf-8"), "a list of faults that was given"
    else:
        while True:
            stage = state["stage"]
            if stage < last and state["stage_rounds"] >= a.quotas.get(stage, 1):
                next_stage(state, a, "its share of the time is used")
                continue
            if stage < last and state["lost_in_a_row"] >= 2:
                next_stage(state, a, "two rounds in a row brought nothing")
                continue
            print(f"\n=== Round {n}, stage {stage + 1} of {last + 1}: {T['stages'][stage][0]} ({state['minutes'] / 60:.1f} h so far) ===", flush=True)
            read = stage == 0 and shape_of(best)[0] is not None or review(state, server, best, photos, stage)  # numbers are better than eyes for the outline
            todo = open_faults(state, best, stage)
            if read and stage < last and (not todo or max(f["score"] for f in todo) < GOOD_ENOUGH):
                next_stage(state, a, f"no fault of {GOOD_ENOUGH} or more is left")
                continue
            break
        focus, detail, leave = T["stages"][stage]
        total = sum(f["score"] for f in todo)
        chosen = todo[:4 if shape_of(best)[0] is not None and stage < 2 else 3]
        print(f"Open faults: {len(todo)}, together {total} points\n" + "\n".join(f"  {f['score']:2}  {f['text'][:150]}" + (f"  (tried {f['tries']}x)" if f["tries"] else "") for f in todo[:10]))
        faults = f"# Round {n}: {focus}\n\nThis round is about {focus}: {detail}." + (f" Do not touch {leave}: other rounds do that." if stage < last else "") + "\n\n"
        if chosen:
            faults += ("The largest faults, scored from 1 to 10. Start with number 1 and go on only when it is clearly better in the picture:\n\n"
                       + "\n".join(f"{i}. ({f['score']} points) {f['text']}" for i, f in enumerate(chosen, 1)) + "\n")
        else:
            faults += "The reviewer gave no list. Compare the pictures in `before/` with the photographs yourself and correct the largest fault of this kind.\n"
        if T.get("dims"):
            faults += "\nA reviewer judges by eye: where a fault contradicts `DIMENSIONS.md`, the numbers are right. A version that moves a part away from them by more than " + ("2% of the length" if T.get("object") else "0.15 m") + " is thrown away.\n"
        if state.get("spoiled"):
            faults += "The last version was thrown away for that reason: " + "; ".join(state["spoiled"]) + "\n"
    stage = state["stage"]
    code = (best / T["file"]).read_text(encoding="utf-8")
    make_round(folder, code, faults, best, photos, a.round_min)
    given.unlink(missing_ok=True)
    met, still_open = goals_of(best)
    tokens = build(server, folder, a.round_min)
    if wait_for(server):
        raise RuntimeError("the server stopped while the builder was working: the round is done again")
    kept, result, why = False, "the builder changed nothing", []
    for new in candidates(folder, code):
        wd = folder / "result"
        res, notes = evaluate(new, wd)
        (wd / T["file"]).write_text(new, encoding="utf-8")
        lost = [k for k, ok in state["checks"].items() if ok and not res.get(k)]
        if lost or not all((wd / s).exists() for s in T["shots"]):
            result = f"checks lost: {', '.join(lost) or 'no pictures'}"
            print("  " + result, *notes[:3])
            continue
        now, now_open = goals_of(wd)
        (before, _o), (after, _o) = shape_of(best), shape_of(wd)
        by_numbers = stage < 2 and before is not None and after is not None and after <= 0.9 * before and now >= met - 1
        if now < met and not by_numbers:
            result = f"only {now} goals met, {met} before; now open: {'; '.join(t for t in now_open if t not in still_open)[:300]}"
            print("  " + result)
            continue
        print("  checks passed, comparing the pictures ...", flush=True)
        wins, losses, why = judge(server, best, wd, photos, stage if chosen else last, rng)
        kept = wins >= 2 and wins > losses or now > met and wins >= losses
        if stage < 2 and before is not None and after is not None:  # the numbers decide about the shape, the judge can only stop what looks broken
            kept = by_numbers and losses - wins < 2 or kept and after <= before + 0.05
        if stage >= 2 and before is not None and after is not None and after > before + 0.3:
            kept = False  # a shape that was right must not be lost to paint or small parts
        state["spoiled"] = spoiled(best, wd)
        if state["spoiled"]:
            kept = False
        result = f"new better in {wins}, old in {losses} of {2 if stage < 2 and before is not None and chosen else len(T['shots'])} pictures" + (f", goals met: {now} ({met} before)" if now else "") + (f", off the drawing: {far(after)} ({far(before)} before)" if before is not None and after is not None else "")
        if state["spoiled"]:
            result += f"; moved away from the drawing: {'; '.join(state['spoiled'])}"
        if kept:
            state["checks"] = {k: bool(v) for k, v in res.items()}
            tmp = out / "best.new"
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.copytree(wd, tmp)
            shutil.rmtree(best)
            tmp.rename(best)
        break
    for f in chosen:  # a kept round: the next review says what the faults are worth now
        if isinstance(f["id"], str):
            state["measured_tries"][f["id"]] = f["tries"] + 1
        else:
            next(x for x in state["faults"] if x["id"] == f["id"])["tries"] += 1
    minutes = (time.time() - t0) / 60
    tokens += server.tokens - tok0
    state["stage_rounds"] += 1
    state["lost_in_a_row"] = 0 if kept else state["lost_in_a_row"] + 1
    state["rounds"].append({"n": n, "stage": stage + 1, "focus": focus, "kept": kept, "result": result, "minutes": minutes, "tokens": tokens, "points": total, "faults": faults, "why": why})
    state["minutes"] += minutes
    state["tokens"] += tokens
    save(out, state)
    print(f"--- Round {n}: {'KEPT' if kept else 'thrown away'}: {result} ({minutes:.0f} min, {tokens} tokens)", flush=True)


def grade(out, label):
    state = json.loads((out / "state.json").read_text(encoding="utf-8"))
    if T.get("object"):
        sys.exit("A loop for an object of your own is not part of the benchmark: there is nothing to grade. Its result is in best/")
    made, said = state["model"].lower(), label.lower()
    bpw = [re.search(r"(\d\.\d+)\s*bpw", x) for x in (made, said)]
    if any((w in made) != (w in said) for w in ("hy4", "deepseek", "qwen", "ernie")) or all(bpw) and float(bpw[0][1]) != float(bpw[1][1]):
        sys.exit(f"The label does not fit: this loop was made by {state['model']}, the label says {label}")
    dest = HERE / f"answers_{T['suite']}" / label
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy(out / "best" / T["file"], dest / (T["id"] + Path(T["file"]).suffix))
    (dest / (T["id"] + ".json")).write_text(json.dumps({"minutes": round(state["minutes"], 1), "tokens": state["tokens"]}), encoding="utf-8")
    for f in ("LOG.md", "overview.jpg"):
        shutil.copy(out / f, dest / f)
    return subprocess.run([sys.executable, str(HERE / "run_eval.py"), "--suite", T["suite"], "--from-file", str(dest), "--label", label], cwd=HERE).returncode


def main():
    global T
    if sys.argv[1:2] == ["--evaluate"]:
        T = next(t for t in TASKS.values() if t["id"] == sys.argv[2])
        if sys.argv[5:]:
            T["object"] = Path(sys.argv[5])
        return evaluate_here(Path(sys.argv[3]).read_text(encoding="utf-8"), Path(sys.argv[4]))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--start", type=Path, help="the main.ts or build_vehicle.py to begin with")
    ap.add_argument("--task", choices=["bradley", "bwp"], default=None, help="default bwp; a loop that goes on knows its task")
    ap.add_argument("--object", type=Path, metavar="FOLDER", help="any object: a folder made by object_model.py, with object.json, its photos and its drawing")
    ap.add_argument("--first-min", type=int, default=75, help="--object without --start: minutes for the first version (default 75)")
    ap.add_argument("--hours", type=float, default=7, help="no new round starts that could end later (default 7)")
    ap.add_argument("--round-min", type=int, default=None, help="minutes for the builder in a round (default 35, bradley 45)")
    ap.add_argument("--photos", type=Path, nargs="+", default=[], help="bwp: photographs of the real vehicle or place")
    ap.add_argument("--photo", type=Path, help="bradley: the main photograph, from the front left; it decides the colour")
    for v in VIEWS:
        ap.add_argument(f"--{v}", type=Path, help=f"bradley: a photograph from the {v}")
    ap.add_argument("--extra", type=Path, nargs="+", default=[], help="bradley: more photographs")
    ap.add_argument("--no-dimensions", action="store_true", help="bradley: without the numbers read from a drawing (bradley_dimensions.json)")
    ap.add_argument("--drawing", type=Path, help="bradley: the drawing itself, for the builder to look at; optional")
    ap.add_argument("--fixes", type=Path, help="a list of faults for the next round, instead of the reviewer")
    ap.add_argument("--rounds", type=int, help="stop after this many rounds, whatever the time")
    ap.add_argument("--claude", metavar="MODEL", help="use the Claude account of this computer with this model, not a local server")
    ap.add_argument("--effort", default="medium", help="with --claude: low, medium, high ... (default medium)")
    ap.add_argument("--url", default=os.environ.get("LOOP_URL") or "http://127.0.0.1:8080")
    ap.add_argument("--grade", metavar="LABEL")
    a = ap.parse_args()
    out = a.out.expanduser().resolve()
    old = json.loads((out / "state.json").read_text(encoding="utf-8")) if (out / "state.json").exists() else None
    name = old.get("task", "bwp") if old else "object" if a.object else a.task or "bwp"
    if old and (a.task and a.task != name or a.object and name != "object"):
        ap.error(f"{out} holds a loop for {name}")
    T = TASKS[name]
    T["dims"] = name == "bradley" and (old.get("dims", False) if old else not a.no_dimensions)
    a.round_min = a.round_min or T["minutes"]
    if name == "object":
        if a.task or a.photo or a.photos or a.drawing or any(getattr(a, v) for v in VIEWS) or a.extra:
            ap.error("--object: the photos and the drawing come from its folder (object_model.py new ...)")
        if not (out / "object" / "object.json").exists():
            src = a.object.expanduser().resolve() if a.object else out / "object"
            if not (src / "object.json").exists():
                ap.error(f"{src} has no object.json: make it with object_model.py new")
            shutil.copytree(src, out / "object")  # the loop keeps its own copy: the numbers must not change below it
        if not about_object(out / "object")["parts"]:
            ap.error("object.json has no parts")
    given = {"reference": a.photo, **{f"reference_{v}": getattr(a, v) for v in VIEWS}, **{f"reference_extra{i}": f for i, f in enumerate(a.extra, 1)}}
    given = {k: f for k, f in given.items() if f}
    if name == "bwp" and given or name == "bradley" and a.photos:
        ap.error("--photos is for bwp; --photo, --side, --front, --rear and --extra are for bradley")
    if name == "bradley" and not old and not a.photo and not a.grade:
        ap.error("bradley needs --photo")
    if a.grade:
        sys.exit(grade(out, a.grade))
    for f in [*a.photos, *given.values(), *([a.drawing] if a.drawing else []), *([a.start] if a.start else []), *([a.fixes] if a.fixes else [])]:
        if not f.is_file():
            ap.error(f"no such file: {f}")
    if not shutil.which("claude"):
        sys.exit("The command claude is not on PATH")
    begin, server = time.time(), Account(a.claude, a.effort) if a.claude else Server(a.url)
    a.ends = begin + a.hours * 3600
    if T["suite"] == "model3d" and not (os.environ.get("BLENDER") or shutil.which("blender")):
        sys.exit("The command blender is not on PATH: set BLENDER")
    print(f"Task {name}, model {server.model}, folder {out}, " + (f"{a.rounds} rounds" if a.rounds else f"about {a.hours:g} hours"))
    if (out / "state.json").exists():
        state = json.loads((out / "state.json").read_text(encoding="utf-8"))
        if not (out / "best").exists() and (out / "best.new").exists():
            (out / "best.new").rename(out / "best")
        if a.start:
            ap.error(f"{out} already holds a loop: leave out --start to go on with it, or choose a new folder")
    else:
        if not a.start and name != "object":
            ap.error("a new loop needs --start FILE")
        spent, used = 0, 0
        if a.start:
            code = a.start.read_text(encoding="utf-8")
        else:
            code, spent, used = first_version(server, out, sorted((out / "object" / "photos").glob("*.png")), a.first_min)
        if a.start:
            print("Checking the first version ...", flush=True)
            res, notes = evaluate(code, out / "rounds" / "00" / "result")
        else:
            res, notes = json.loads((out / "rounds" / "00" / "result" / "result.json").read_text(encoding="utf-8"))
        if not all((out / "rounds" / "00" / "result" / s).exists() for s in T["shots"]):
            sys.exit(f"The first version makes no pictures: {notes}")
        shutil.copytree(out / "rounds" / "00" / "result", out / "best", dirs_exist_ok=True)
        (out / "best" / T["file"]).write_text(code, encoding="utf-8")
        state = {"task": name, "dims": T["dims"], "model": server.model, "checks": {k: bool(v) for k, v in res.items()}, "rounds": [], "minutes": spent, "tokens": used, "stage": 0, "stage_rounds": 0, "lost_in_a_row": 0, "faults": [], "measured_tries": {}, "history": []}
        print(f"{sum(state['checks'].values())}/{len(state['checks'])} checks passed")
        save(out, state)
    for k, v in {"stage": 0, "stage_rounds": 0, "lost_in_a_row": 0, "faults": [], "measured_tries": {}, "history": []}.items():
        state.setdefault(k, v)  # a loop that began before there were stages goes on with stage 1
    state["stage_rounds"] = 0
    g = out / "best" / "goals.json"
    if name == "bradley" and g.exists() and len(json.loads(g.read_text(encoding="utf-8"))) != len(GOAL_STAGE):
        print("The goals have changed since: measuring the best version again ...", flush=True)
        evaluate((out / "best" / T["file"]).read_text(encoding="utf-8"), out / "best.new")
        shutil.rmtree(out / "best")
        (out / "best.new").rename(out / "best")
    a.last = len(state["rounds"]) + (a.rounds or 0)
    a.quotas = quotas(state, a)
    print("Rounds planned: " + (", ".join(f"{T['stages'][i][0]} {q}" for i, q in a.quotas.items()) or "only the whole picture") + ", then the whole picture")
    (out / "photos").mkdir(exist_ok=True)
    if name == "object":
        from PIL import Image
        for p in (out / "object" / "photos").glob("*.png"):
            Image.open(p).convert("RGB" if p.stem == "reference" else "L").save(out / "photos" / p.name)
    for i, p in enumerate(a.photos, 1):
        shutil.copy(p, out / "photos" / f"{i:02d}{p.suffix}")
    if a.drawing:
        from PIL import Image
        img = Image.open(a.drawing).convert("RGB")
        img.thumbnail((2000, 2000))
        img.save(out / "drawing.png")
    for k, p in given.items():  # only the main photograph keeps its colour: another vehicle can have another paint
        from PIL import Image
        img = Image.open(p).convert("RGB" if k == "reference" else "L")
        img.thumbnail((1600, 1600))
        img.save(out / "photos" / f"{k}.png")
    if a.fixes:
        shutil.copy(a.fixes, out / "next_fixes.md")
    rng, bad = random.Random(), 0
    try:
        while len(state["rounds"]) < a.last if a.rounds else (time.time() - begin) / 60 + a.round_min <= a.hours * 60:
            wait_for(server)
            t0 = time.time()
            try:
                one_round(out, state, server, a, rng)
                empty = state["rounds"][-1]["result"] == "the builder changed nothing" and time.time() - t0 < 180
            except Exception as e:  # one broken round must not end the night
                print(f"  this round broke: {type(e).__name__}: {e}", flush=True)
                empty = True
            bad = bad + 1 if empty else 0
            if bad == 4:
                print("Four rounds in a row did nothing: is the server still running? See .check/claude.err in the last round.")
                break
            if empty:
                time.sleep(60)
    except KeyboardInterrupt:
        print("\nStopped. The same command without --start goes on.")
    print(f"\n{sum(r['kept'] for r in state['rounds'])} of {len(state['rounds'])} rounds kept. See {out / 'overview.jpg'} and {out / 'LOG.md'}; to look at: {out / 'best' / ('view.html' if T['suite'] == 'model3d' else 'index.html')}")


if __name__ == "__main__":
    main()
