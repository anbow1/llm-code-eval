#!/usr/bin/env python3
"""Any object for night_loop.py: an aeroplane, a helicopter, a tractor, a machine, a building. One folder describes it:

    object.json   size, parts, and for every part its outline in metres from the side, the front and above, read from a technical drawing
    drawing.png   the drawing (optional), photos/ the photographs: reference.png is the main one and decides the colour

    python object_model.py new FOLDER --name "Zetor 25 tractor" --length 3.1 [--width 1.6 --height 1.7] --drawing FILE --photo FILE
                  [--side FILE --front FILE --rear FILE --top FILE --extra FILE ...] [--no-ground] [--about "green paint, closed doors"]
                                      1. a model that sees pictures finds the views in the drawing
    python object_model.py edit FOLDER        2. in the browser: are the scale and the point (0, 0) of every view right? Everything else depends on them
    python object_model.py parts FOLDER       3. the model lists the parts and reads their outlines against a grid in metres
    python object_model.py edit FOLDER        4. look at the outlines on the drawing, drag what is wrong, save
    python object_model.py view FOLDER        write overlay.png (the outlines on the drawing) and print what does not fit together

    python night_loop.py OUT --object FOLDER [--start build_vehicle.py] --rounds 10      then the loop; without --start it builds from nothing

--length is from the front end to the rear end of the object, without a rotor or a gun that reaches further. Always look at the outlines before a loop starts: an error in them is an error in the model.
Axes: X forward, Y to the left side of the object, Z up; X = 0 and Y = 0 in the middle, Z = 0 on the ground or at the lowest point.
"""
import argparse
import json
import math
import re
import shutil
import sys
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIEWS = {"side": (0, 2), "front": (1, 2), "top": (0, 1)}  # across and up: the axes of an outline
AXES = "xyz"
COLOURS = ["#e6194b", "#3c78d8", "#2a9d3a", "#f58231", "#911eb4", "#008b8b", "#c2185b", "#7a5c00", "#5f6b1f", "#000080", "#a0522d", "#d11aff"]
SHOTS = ("photo.png", "side.png", "rear.png", "front.png")
AS_LONG_AS = 6.5  # deviations are kept as if the object were this long, so that the limits of night_loop.py fit a drill and an airliner


# ---- object.json -------------------------------------------------------------------------------------------------------------------

def load(file):
    """object.json with everything that it may leave out."""
    s = json.loads(Path(file).read_text(encoding="utf-8"))
    for k, v in {"what": "", "ground": True, "not_in_size": [], "details": [], "camera": [33, 9], "drawing": {}}.items():
        s.setdefault(k, v)
    for p in s["parts"]:
        for k, v in {"what": "", "stage": 0, "mirror": False, "parent": None}.items():
            p.setdefault(k, v)
    x, y, z = s["size"]
    lo, hi = [-x / 2, -y / 2, 0], [x / 2, y / 2, z]
    for p in all_parts(s):
        for i, (a, b) in extent(p).items():
            lo[i], hi[i] = min(lo[i], a), max(hi[i], b)
    s["box"] = [lo, hi]
    a, h = s["camera"]
    s["cameras"] = {"photo": [a, h], "side": [90 if a >= 0 else -90, 3], "rear": [180 + a, max(h, 12)], "front": [0, 4]}
    return s


def other(name):
    return re.sub(r"_L(\d*)$", r"_R\1", name)


def all_parts(s):
    """The parts of object.json, and for every mirrored one its twin on the right side."""
    out = []
    for p in s["parts"]:
        out.append(p)
        if p.get("mirror") and other(p["name"]) != p["name"]:
            q = {**p, "name": other(p["name"]), "twin": p["name"]}
            if q.get("parent"):
                q["parent"] = other(q["parent"]) if any(x["name"] == q["parent"] and x.get("mirror") for x in s["parts"]) else q["parent"]
            if p.get("front"):
                q["front"] = [[-u, v] for u, v in p["front"]]
            if p.get("top"):
                q["top"] = [[u, -v] for u, v in p["top"]]
            for k in ("round", "pivot"):
                if p.get(k):
                    c = p[k]["centre"]
                    q[k] = {**p[k], "centre": [c[0], None if c[1] is None else -c[1], c[2]]}
            out.append(q)
    return out


def extent(p):
    """{axis: (lowest, highest)} as far as the outlines tell."""
    out = {}
    if p.get("round"):
        r, k = p["round"], AXES.index(p["round"]["axis"])
        out = {i: (c - r["radius"], c + r["radius"]) for i, c in enumerate(r["centre"]) if i != k and c is not None}
    for w, axes in VIEWS.items():
        for n, i in enumerate(axes):
            if p.get(w) and i not in out:
                out[i] = (min(q[n] for q in p[w]), max(q[n] for q in p[w]))
    return out


def problems(s):
    """What does not fit together in object.json."""
    out, big, names = [], max(s["size"]), [p["name"] for p in all_parts(s)]
    for n in sorted({n for n in names if names.count(n) > 1}):
        out.append(f"{n}: the name is used twice")
    for p in s["parts"]:
        n, e = p["name"], extent(p)
        if not re.fullmatch(r"[a-z][a-z0-9_]*(_[LR]\d*)?", n):
            out.append(f"{n}: use small letters, digits and _ for names, _L at the end for the left one of a pair")
        if p["mirror"] and other(n) == n:
            out.append(f"{n}: a mirrored part must end with _L")
        if p["parent"] and p["parent"] not in names:
            out.append(f"{n}: its parent {p['parent']} does not exist")
        if not e:
            out.append(f"{n}: no outline at all, nothing of it can be measured")
        elif len(e) < 3:
            out.append(f"{n}: no outline gives its {', '.join(AXES[i] for i in range(3) if i not in e)}")
        for w in VIEWS:
            if p.get(w) and len(p[w]) < 3:
                out.append(f"{n}: fewer than 3 corners in the view {w}")
        for w, axes in VIEWS.items():  # two views must agree about the axis they share
            for v, axes2 in VIEWS.items():
                for i in set(axes) & set(axes2) if w < v and p.get(w) and p.get(v) else ():
                    a, b = ([q[x.index(i)] for q in p[y]] for x, y in ((axes, w), (axes2, v)))
                    if max(abs(min(a) - min(b)), abs(max(a) - max(b))) > 0.04 * big:
                        out.append(f"{n}: {AXES[i]} is {min(a):.2f} to {max(a):.2f} in the view {w}, {min(b):.2f} to {max(b):.2f} in the view {v}")
        if p["mirror"] and 1 in e and (e[1][0] + e[1][1]) / 2 < 0:
            out.append(f"{n}: the left side is +Y, its outline lies on the right side")
        if p.get("round") and p["round"]["radius"] <= 0:
            out.append(f"{n}: its radius is not above 0")
    full = [[e[i] for p in all_parts(s) if p["name"] not in s["not_in_size"] and i in (e := extent(p))] for i in range(3)]
    for i, word in enumerate(("length", "width", "height")):
        if full[i]:
            got = max(b for _a, b in full[i]) - min(a for a, _b in full[i])
            if abs(got - s["size"][i]) > 0.04 * big:
                out.append(f"the parts together have a {word} of {got:.2f} m, size says {s['size'][i]:.2f} m")
    return out


def digits(s):
    return 2 if max(s["size"]) >= 2 else 3 if max(s["size"]) >= 0.2 else 4


# ---- the model against object.json -------------------------------------------------------------------------------------------------

def drawn(poly, x):
    """Lowest and highest point of a polygon in the column x, or None."""
    hits = []
    for (u1, v1), (u2, v2) in zip(poly, poly[1:] + poly[:1]):
        if u1 != u2 and min(u1, u2) <= x <= max(u1, u2):
            hits.append(v1 + (v2 - v1) * (x - u1) / (u2 - u1))
    return (min(hits), max(hits)) if hits else None


def made(view, x):
    n = len(view["low"])
    i = int((x - view["from"]) / max(1e-9, view["to"] - view["from"]) * n)
    return (view["low"][i], view["high"][i]) if 0 <= i < n and view["low"][i] is not None else None


def deviations(s, d):
    """[{name, stage, off, tol, text}]: how far the model is off, in metres as if the object were AS_LONG_AS m long; the text has the real metres."""
    out, big, n = [], max(s["size"]), digits(s)
    k = AS_LONG_AS / big

    def add(name, stage, off, tol, text):
        out.append({"name": name, "stage": stage, "off": off * k, "tol": tol * k, "text": text})
    for p in all_parts(s):
        name, stage, e = p["name"], p["stage"], extent(p)
        if not e:
            continue
        part, longest = d["parts"].get(name), max(b - a for a, b in e.values())
        tol = min(0.02 * big, max(0.007 * big, 0.12 * longest))
        if not part:
            add(f"{name}: place and size", stage, 0.1 * big, tol, f"{name}: no such object")
            continue
        box, words, r, centre = part["box"], [], p.get("round"), {}
        if r:  # the centre of a wheel or a rotor is its axle, and how far it reaches from there is its radius
            a = AXES.index(r["axis"])
            centre = {i: c for i, c in enumerate(r["centre"]) if i != a and c is not None}
            words = [(abs(part["origin"][i] - c), f"axle (origin) {AXES[i]}", part["origin"][i], c) for i, c in centre.items()]
            words.append((abs(part["reach"][a] - r["radius"]), "radius", part["reach"][a], r["radius"]))
        for i, (a, b) in e.items():
            if i not in centre:
                words += [(abs(box[j][i] - w), f"{'from' if j == 0 else 'to'} {AXES[i]}", box[j][i], w) for j, w in enumerate((a, b))]
        bad = [w for w in words if w[0] > tol] or [max(words)]
        add(f"{name}: place and size", stage, max(words)[0], tol, f"{name}: now " + ", ".join(f"{w[1]} {w[2]:.{n}f}" for w in bad) + "; the drawing has " + ", ".join(f"{w[1]} {w[3]:.{n}f}" for w in bad))
        if r or p.get("twin"):  # the outline of a turning part depends on its angle; the twin is compared by its box
            continue
        for w, (u, v) in VIEWS.items():
            if not p.get(w):
                continue
            us = [q[0] for q in p[w]]
            a, b, diffs = min(us), max(us), []
            for i in range(60):
                x = a + (b - a) * (0.03 + 0.94 * (i + 0.5) / 60)
                want, got = drawn(p[w], x), made(part["views"][w], x)
                if want and got:
                    diffs += [(abs(g - t), x, word, g, t) for g, t, word in zip(got, want, ("lower edge", "upper edge") if v == 2 else ("right edge", "left edge"))]
            if diffs:
                worst = max(diffs)
                add(f"{name}: outline from {'above' if w == 'top' else 'the ' + w}", stage, sum(x[0] for x in diffs) / len(diffs), 0.35 * tol,
                    f"{name}, outline from {'above' if w == 'top' else 'the ' + w}: on average {sum(x[0] for x in diffs) / len(diffs):.{n}f} m off, worst at {AXES[u]} {worst[1]:.{n}f}: "
                    f"its {worst[2]} is at {AXES[v]} {worst[3]:.{n}f}, the drawing has {worst[4]:.{n}f}")
    return out


def error(s, d):
    return sum(min(1.0, max(0.0, x["off"] - x["tol"])) for x in deviations(s, d))


def percent(e):
    """An error for people: all deviations together in percent of the length."""
    return f"{e / AS_LONG_AS * 100:.1f}% of the length"


def checks(s, d, say=lambda k, t: None):
    """{check: passed}. What holds for any object made of parts."""
    res, big, n, parts = {}, max(s["size"]), digits(s), all_parts(s)
    P, O, M = d["parts"], d["objects"], d["materials"]

    def put(key, ok, text):
        res[key] = bool(ok)
        say(key, text)
    missing = [p["name"] for p in parts if p["name"] not in P]
    put("parts_named", not missing, f"missing: {', '.join(missing) or 'none'}")
    now = [b - a for a, b in zip(*d["box"])]
    for i, word in enumerate(("length", "width", "height")):
        put(word, abs(now[i] - s["size"][i]) <= 0.04 * big, f"{now[i]:.{n}f} m ({s['size'][i]:.{n}f}), without {', '.join(s['not_in_size'] + ['antennas'])}")
    put("in_the_middle", abs(d["low"]) <= 0.01 * big and all(abs(sum(d["box"][j][i] for j in (0, 1)) / 2) <= 0.03 * big for i in (0, 1)), f"lowest point z {d['low']:.{n}f}, middle at x {(d['box'][0][0] + d['box'][1][0]) / 2:.{n}f}, y {(d['box'][0][1] + d['box'][1][1]) / 2:.{n}f}")
    far = []
    for p in parts:
        if p["name"] in P:
            box = P[p["name"]]["box"]
            if any(abs((box[0][i] + box[1][i]) / 2 - (a + b) / 2) > 0.10 * big for i, (a, b) in extent(p).items() if not p.get("round")):
                far.append(p["name"])
    put("parts_in_place", not far and not missing, f"far from their place: {', '.join(far) or 'none'}")
    loose = []
    for a in P:
        gap = lambda b: max(max(P[a]["all_box"][0][i] - P[b]["all_box"][1][i], P[b]["all_box"][0][i] - P[a]["all_box"][1][i]) for i in range(3))
        if len(P) > 1 and min(gap(b) for b in P if b != a) > 0.01 * big:
            loose.append(a)
    put("nothing_floats", not loose, f"no other part near them: {', '.join(loose) or 'none'}")
    wrong = [p["name"] for p in parts if p["parent"] and p["name"] in P and p["parent"] not in P[p["name"]]["parents"]]
    put("parents", not wrong, f"not below their parent: {', '.join(wrong) or 'none'}")
    off = []
    for p in parts:
        turn = p.get("round") or p.get("pivot")
        if turn and p["name"] in P:
            a = AXES.index(turn["axis"])
            me = P[p["name"]]
            tol = max(0.01 * big, 0.08 * (turn.get("radius") or 0))
            middle = lambda i: min(abs(me["origin"][i] - me["mean"][i]), abs(me["origin"][i] - (me["box"][0][i] + me["box"][1][i]) / 2))
            if p.get("round") and any(middle(i) > tol for i in range(3) if i != a) or p.get("pivot") and any(c is not None and abs(me["origin"][i] - c) > 0.03 * big for i, c in enumerate(turn["centre"]) if i != a):
                off.append(p["name"])
    put("turning_parts", not off and not missing, f"origin not on the axle or hinge: {', '.join(off) or 'none'}")
    uneven = []
    for p in parts:
        if p.get("twin") and p["name"] in P and p["twin"] in P:
            a, b = P[p["twin"]]["box"], P[p["name"]]["box"]
            if max(abs(a[j][0] - b[j][0]) + abs(a[j][2] - b[j][2]) + abs(a[j][1] + b[1 - j][1]) for j in (0, 1)) > 0.02 * big:
                uneven.append(p["twin"])
    put("pairs_mirrored", not uneven, f"left and right differ: {', '.join(uneven) or 'none'}")
    leaky = [k for k, x in P.items() if x["open"] > 0.03]
    put("closed_meshes", not leaky, f"more than 3% open edges: {', '.join(leaky[:6]) or 'none'}")
    inside_out = [k for k, x in P.items() if x["volume"] <= 0]
    put("normals_outward", not inside_out, f"turned inside out: {', '.join(inside_out[:6]) or 'none'}")
    tris = sum(o["tris"] for o in O.values())
    put("triangle_budget", 8000 <= tris <= 400000, f"{tris} triangles (8,000 to 400,000)")
    put("fine_detail", sum(o["pieces"] for o in O.values()) >= 100, f"{sum(o['pieces'] for o in O.values())} separate pieces (at least 100)")
    kinds = {(tuple(round(c, 1) for c in M[m]["color"]), M[m]["textured"], round(M[m]["rough"], 1), M[m]["metal"] > 0.5) for o in O.values() for m in o["materials"] if m in M}
    put("materials", len(kinds) >= 3 and not d["no_material"], f"{len(kinds)} different ones in use (at least 3); without any: {', '.join(d['no_material'][:5]) or 'none'}")
    return res


CHECKS = ["script_runs", "same_every_time", "parts_named", "length", "width", "height", "in_the_middle", "parts_in_place", "nothing_floats", "parents", "turning_parts",
          "pairs_mirrored", "closed_meshes", "normals_outward", "triangle_budget", "fine_detail", "materials"]
GOAL_STAGE = (3, 3, 2, 2)  # the stage of night_loop.py for each goal, in their order


def goal_list(s, d):
    """What the checks do not ask for, as (text, met)."""
    M, large = d["materials"], sorted(d["parts"], key=lambda k: -math.prod(b - a for a, b in zip(*d["parts"][k]["box"])))[:3]
    paint = [[M[m] for o in d["objects"].values() if o["part"] == k for m in o["materials"] if m in M] for k in large]
    stripes = max((m["image"]["streaks"] for m in M.values() if m.get("image")), default=None)
    pieces, tris = sum(o["pieces"] for o in d["objects"].values()), sum(o["tris"] for o in d["objects"].values())
    return [(f"the paint of the largest parts ({', '.join(large)}) uses images", bool(paint) and all(any(m["textured"] for m in ms) for ms in paint)),
            ("no hard parallel stripes in the images" + (f" (now in {stripes * 100:.0f}% of one, at most 5%)" if stripes is not None else ""), stripes is not None and stripes <= 0.05),
            (f"at least 400 small pieces (now {pieces})", pieces >= 400),
            (f"at least 40,000 triangles (now {tris})", tris >= 40000)]


# ---- running a script: the same steps as tasks_blender.run_blender_task ------------------------------------------------------------

def measured(glb, out, spec, shots):
    import tasks_blender as TB
    rc, log = TB.blender(HERE / "object_measure.py", glb, out, spec, *(["shots"] if shots else []), *(["draft"] if shots == "draft" else []), timeout=600)
    f = out / "measure.json"
    if rc != 0 or not f.exists():
        return None, TB.error_lines(log)
    d = json.loads(f.read_text(encoding="utf-8"))
    f.unlink()
    return d, []


def run(spec_file, code, wd, shots=True, checked=True, say=None):
    """Build the model with the script, measure and render it. Returns checks and notes."""
    import tasks_blender as TB
    s, say = load(spec_file), say or (lambda k, m: None)
    res, wd = {k: False for k in CHECKS}, Path(wd).resolve()
    wd.mkdir(parents=True, exist_ok=True)
    glb, secs, notes = TB.build(code, wd, "build1")
    res["script_runs"] = glb is not None
    say("script_runs", f"{secs:.0f} s")
    if glb is None:
        shutil.rmtree(wd / "build1", ignore_errors=True)
        return res, notes
    shutil.copy(glb, wd / "vehicle.glb")
    d, more = measured(glb, wd, Path(spec_file).resolve(), shots)
    notes += more
    if d and checked:
        say("_data", d)
        res.update(checks(s, d, say))
        glb2, _s, _n = TB.build(code, wd, "build2")
        d2 = measured(glb2, wd, Path(spec_file).resolve(), False)[0] if glb2 else None
        close = lambda a, b: all(abs(x - y) < 1e-3 for p, q in zip(a["box"], b["box"]) for x, y in zip(p, q))
        res["same_every_time"] = bool(d2) and d["names"] == d2["names"] and all(
            o["tris"] == d2["objects"][k]["tris"] and close(o, d2["objects"][k]) and abs(o["print"] - d2["objects"][k]["print"]) <= 1e-5 * (1 + o["print"]) for k, o in d["objects"].items())
        say("same_every_time", "built twice")
    for n in ("build1", "build2"):
        shutil.rmtree(wd / n, ignore_errors=True)
    return res, notes


# ---- texts for the builder ---------------------------------------------------------------------------------------------------------

def task_text(s):
    n, parts = digits(s), all_parts(s)
    turning = [p for p in parts if p.get("round") or p.get("pivot")]
    L, W, H = (f"{x:.{n}f}" for x in s["size"])
    small = "\n".join(f"- {x}" for x in s["details"])
    return f"""# Task

Write `build_vehicle.py` in this folder: one Blender 5.3 Python script that builds a realistic 3D model of this object, a game asset:

**{s['name']}**. {s['what']}

`reference.png`, if it is there, is the main photo: match its shapes, its proportions and its paint. `DIMENSIONS.md` holds the sizes and outlines of all parts in metres. The
result is judged by its likeness to the real object and its realism, seen from the front, the side, the rear and at an angle.

How it runs
- `blender --background --factory-startup --python-exit-code 1 --python build_vehicle.py`, in the folder it should write to, on a computer without a free graphics card. At most 120 seconds.
- It starts from an empty scene (delete the default objects), builds everything in code and exports `vehicle.glb` into the current folder with bpy.ops.export_scene.gltf, modifiers
  applied. The file has this name for every kind of object. No other input files, no downloads, no add-ons.
- The result must be the same every time (seed every random generator).
- No ground, no camera and no lights in the export. Procedural shader nodes do not survive the export: use plain Principled BSDF values, or images made in the script (packed; at
  most 2048 x 2048).

Coordinates: metres, Z up, the front of the object faces +X, its left side is +Y. {"It stands on the ground, z = 0." if s['ground'] else "Its lowest point is z = 0."} Its middle is x = 0, y = 0.

Size: length {L} m, width {W} m, height {H} m{', without ' + ', '.join(s['not_in_size']) if s['not_in_size'] else ''}. Name an antenna "antenna...": it does not count.

Object names (each an object of its own in the export)
- {', '.join(p['name'] for p in parts)}.
- The object with the name of a part holds the whole shape that `DIMENSIONS.md` gives for it (a rotor: hub and blades, joined). Small details that stand out from it (struts, bolts, handles,
  lamps, pipes) are objects of their own, parented to it: they are not counted in its outline.
- Parents: {'; '.join(f"{p['name']} below {p['parent']}" for p in parts if p['parent']) or 'none needed'}.
- Parts that turn have their origin on the axle or the hinge, so that a game can turn them: {', '.join(f"{p['name']} (axis {(p.get('round') or p.get('pivot'))['axis'].upper()})" for p in turning) or 'none'}.

Quality
- Closed meshes with normals pointing outwards, also for thin sheets: give them a thickness. Bevelled edges. 8,000 to 400,000 triangles in total; spend them where they are seen.
- At least 100 separate small pieces, at least three different materials. Every part touches the part that carries it: nothing floats.
{('Small parts that belong to it' + chr(10) + small + chr(10)) if small else ''}"""


def table(s):
    n, out = digits(s), []
    line = lambda poly: ", ".join(f"({u:.{n}f}, {v:.{n}f})" for u, v in poly)
    for p in s["parts"]:
        out.append(f"## {p['name']}" + (f" (and {other(p['name'])}, the same mirrored: y becomes -y)" if p["mirror"] else "") + "\n")
        if p["what"]:
            out.append(p["what"] + "\n")
        if p.get("round"):
            r = p["round"]
            out.append(f"- round, turns about {r['axis'].upper()}: radius {r['radius']:.{n}f}, axle at " + ", ".join(f"{AXES[i]} {c:.{n}f}" for i, c in enumerate(r["centre"]) if c is not None))
        if p.get("pivot"):
            out.append(f"- turns about {p['pivot']['axis'].upper()}, hinge or axle at " + ", ".join(f"{AXES[i]} {c:.{n}f}" for i, c in enumerate(p["pivot"]["centre"]) if c is not None))
        for w, (u, v) in VIEWS.items():
            if p.get(w):
                out.append(f"- seen from {'above' if w == 'top' else 'the ' + w}, corners ({AXES[u]}, {AXES[v]}): {line(p[w])}")
        e = extent(p)
        out.append("- " + ", ".join(f"{AXES[i]} {a:.{n}f} to {b:.{n}f}" for i, (a, b) in sorted(e.items())) + "".join(f"; its {AXES[i]} is not in the drawing, take it from the photos" for i in range(3) if i not in e) + "\n")
    L, W, H = s["size"]
    return f"""# Dimensions of {s['name']}, read from a drawing

Metres. X forward (0 = middle of the length), Y left, Z up. The points are the corners of outlines in order, each part as if it stood alone.
**These numbers come before the photos.** Build the shapes from them, not by eye. Between two corners a real surface may be curved: the photos show where.

Length {L:.{n}f}, width {W:.{n}f}, height {H:.{n}f}{' without ' + ', '.join(s['not_in_size']) if s['not_in_size'] else ''}.

{chr(10).join(out)}
`check.py` compares the model with these numbers and draws `shots/outline.png`: your parts from the side, from the front and from above in grey, the drawing as coloured lines.
"""


def picture(s, d, file):
    """Side and front in the upper row, the view from above below: the model's outlines in grey, the drawing in colour."""
    from PIL import Image, ImageDraw
    (x0, y0, z0), (x1, y1, z1) = s["box"]
    big = max(x1 - x0, y1 - y0, z1 - z0)
    k, m = 1100 / big, 0.06 * big
    wide, tall = round((x1 - x0 + 2 * m) * k), round((z1 - z0 + 2 * m) * k)
    img = Image.new("RGB", (wide + round((y1 - y0 + 2 * m) * k), tall + round((y1 - y0 + 2 * m) * k)), "white")
    g = ImageDraw.Draw(img, "RGBA")
    at = {"side": lambda u, v: ((x1 + m - u) * k, (z1 + m - v) * k), "front": lambda u, v: (wide + (u - y0 + m) * k, (z1 + m - v) * k), "top": lambda u, v: ((x1 + m - u) * k, tall + (v - y0 + m) * k)}
    lo, hi, step = (x0, y0, z0), (x1, y1, z1), nice(big / 8)
    for w, (u, v) in VIEWS.items():
        P = at[w]
        for q in range(math.ceil(lo[u] / step), math.floor(hi[u] / step) + 1):
            g.line([P(q * step, lo[v]), P(q * step, hi[v])], fill=(200, 215, 235))
            g.text(P(q * step, lo[v]), f"{AXES[u]} {q * step:g}", fill="black")
        for q in range(math.ceil(lo[v] / step), math.floor(hi[v] / step) + 1):
            g.line([P(lo[u], q * step), P(hi[u], q * step)], fill=(200, 215, 235))
            g.text(P(hi[u], q * step), f"{AXES[v]} {q * step:g}", fill="black")
        for part in d["parts"].values():
            o = part["views"][w]
            dx = (o["to"] - o["from"]) / len(o["low"])
            for i, (a, b) in enumerate(zip(o["low"], o["high"])):
                if a is not None:
                    p, q = P(o["from"] + i * dx, a), P(o["from"] + (i + 1) * dx, b)
                    g.rectangle([min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])], fill=(120, 120, 120, 90))
        for i, p in enumerate(all_parts(s)):
            for c in shapes(p, w):
                g.line([P(*q) for q in c + c[:1]], fill=COLOURS[i % len(COLOURS)], width=2)
    img.save(file)


def shapes(p, w):
    """The closed lines of a part in a view: its outline, or the circle of a round part seen along its axle."""
    r = p.get("round")
    if r and r["axis"] not in "".join(AXES[i] for i in VIEWS[w]):
        c = [r["centre"][i] for i in VIEWS[w]]
        if None not in c:
            return [[[c[0] + r["radius"] * math.cos(a * math.pi / 24), c[1] + r["radius"] * math.sin(a * math.pi / 24)] for a in range(48)]]
    return [p[w]] if p.get(w) else []


def nice(x):
    """The next round step above x: 1, 2 or 5 times a power of ten."""
    e = 10 ** math.floor(math.log10(x))
    return next(f * e for f in (1, 2, 5, 10) if f * e >= x * 0.999)


# ---- the drawing -------------------------------------------------------------------------------------------------------------------
# A view in the drawing: {"origin": [px, py] of the point (0, 0), "scale": pixels per metre, "nose": where the front points: left, right, up or down}

def to_px(w, view):
    """(u, v) in metres -> pixels of the drawing. From the front the object's left side (+Y) is on the right."""
    (ox, oy), k, nose = view["origin"], view["scale"], view.get("nose", "left")
    if w == "front":
        return lambda u, v: (ox + u * k, oy - v * k)
    if w == "side":
        return lambda u, v: (ox + (u if nose == "right" else -u) * k, oy - v * k)
    return {"left": lambda u, v: (ox - u * k, oy + v * k), "right": lambda u, v: (ox + u * k, oy - v * k),
            "up": lambda u, v: (ox - v * k, oy - u * k), "down": lambda u, v: (ox + v * k, oy + u * k)}[nose]


def overlay(folder, s):
    from PIL import Image, ImageDraw, ImageFont
    if not (folder / "drawing.png").exists() or not s["drawing"].get("views"):
        return None
    img = Image.open(folder / "drawing.png").convert("L").convert("RGB")
    g, font = ImageDraw.Draw(img), ImageFont.load_default(max(12, max(img.size) // 130))
    for w, view in s["drawing"]["views"].items():
        P = to_px(w, view)
        for i, p in enumerate(all_parts(s)):
            for c in shapes(p, w):
                g.line([P(*q) for q in c + c[:1]], fill=COLOURS[i % len(COLOURS)], width=3)
                if not p.get("twin"):
                    g.text(P(*c[0]), p["name"], fill=COLOURS[i % len(COLOURS)], font=font)
    img.save(folder / "overlay.png")
    return folder / "overlay.png"


def grid(img, w, view, box, s, lines=()):
    """A view cut out of the drawing and enlarged, with a grid in metres; lines: [(colour, name, corners)] to draw on it."""
    from PIL import Image, ImageDraw, ImageFont
    x0, y0, x1, y1 = box
    m = 0.07 * max(x1 - x0, y1 - y0)
    x0, y0, x1, y1 = max(0, x0 - m), max(0, y0 - m), min(img.width, x1 + m), min(img.height, y1 + m)
    k = 1700 / max(x1 - x0, y1 - y0)
    out = img.crop((round(x0), round(y0), round(x1), round(y1))).convert("RGB").resize((round((x1 - x0) * k), round((y1 - y0) * k)), Image.LANCZOS)
    g, font, P, step = ImageDraw.Draw(out, "RGBA"), ImageFont.load_default(17), to_px(w, view), nice(max(s["size"]) / 20)
    at = lambda u, v: tuple((a - b) * k for a, b in zip(P(u, v), (x0, y0)))
    for axis in (0, 1):
        for q in range(-60, 61):
            a, b = (at(*(c)) for c in (((q * step, -1e3), (q * step, 1e3)) if axis == 0 else ((-1e3, q * step), (1e3, q * step))))
            upright = abs(a[0] - b[0]) < 1
            if 0 <= (a[0] if upright else a[1]) <= (out.width if upright else out.height):
                heavy = q % 5 == 0
                a, b = ((a[0], 0), (a[0], out.height)) if upright else ((0, a[1]), (out.width, a[1]))
                g.line([a, b], fill=(220, 0, 0, 130) if q == 0 else (0, 90, 220, 120 if heavy else 55), width=2 if heavy else 1)
                if heavy or max(s["size"]) / step < 24:
                    t = f"{AXES[VIEWS[w][axis]]} {q * step:g}"
                    for pos in (((a[0] + 2, 2), (a[0] + 2, out.height - 20)) if upright else ((2, a[1] + 1), (out.width - 62, a[1] + 1))):
                        g.rectangle([pos[0] - 1, pos[1], pos[0] + 9 * len(t), pos[1] + 18], fill=(255, 255, 255, 210))
                        g.text(pos, t, fill=(0, 40, 160), font=font)
    for colour, name, corners in lines:
        pts = [at(*q) for q in corners]
        g.line(pts + pts[:1], fill=colour, width=3)
        g.text((pts[0][0] + 4, pts[0][1] + 2), name, fill=colour, font=font)
    return out


# ---- reading a drawing with a model that sees pictures -----------------------------------------------------------------------------

ASK_VIEWS = """The picture is a technical drawing of this object: {name}. Blue numbers from 0 to 1000 run along its edges, across and down; use them as coordinates.
Find the views of the whole object: from the side, from the front and from above. Leave out details, sections, views from the rear and from below, and views of other versions.
If the same view is there twice, take the larger one. For each give the box around the object itself, from its first to its last line, without dimension lines, arrows, text and the
ground line, and where the front of the object points in the picture: "left" or "right" from the side; "left", "right", "up" or "down" from above; "viewer" from the front.
Answer only with JSON: {{"views": [{{"view": "side", "box": [left, top, right, bottom], "nose": "left"}}]}}"""
ASK_BOX = """The picture is a part of a technical drawing: {name}, seen {word}. Blue numbers from 0 to 1000 run along its edges, across and down; use them as coordinates.
Give the box around the object itself exactly: its leftmost, highest, rightmost and lowest line. Dimension lines, arrows, text, the ground line and other views do not belong to it.
Without rotor blades, a gun or an antenna that reach beyond the body.{more}
Answer only with JSON: {{"box": [left, top, right, bottom]}}"""
ASK_PARTS = """Someone builds a 3D model of this object: {name}. {about}
{size}
The pictures show a technical drawing and, if there are more, photographs. List the parts that the model must have as separate objects, from large to small, at least 6 and at most 22: first
the large bodies that make the outline (stage 0), then the main parts that one sees at once, and everything that turns or opens (stage 1). Bolts, handles and lamps do not belong to this
list; name the most striking small things under "details".
For each part: "name" in English with small letters and _; one of a pair that is the same left and right: only the left one, with a name that ends with _L, and "mirror": true. Several wheels one
behind the other are separate parts: wheel_L1, wheel_L2. "what": one or two sentences about its shape, for someone who has to build it. "parent": the part that it turns with, such as the
turret of a gun, or null. "round": "x", "y" or "z" only for wheels, rotors, propellers and the like that turn about their middle, the axis of their axle (x forward, y to the left, z up; a
wheel of a vehicle y, a propeller in the nose x, a main rotor z, a tail rotor y), otherwise null. All blades of one rotor are one part together with the hub.
"about": two or three sentences about the whole object: kind, shape, colours and surfaces as in the photographs.
"not_in_size": names of parts that do not belong to the length, width and height above, such as a main rotor that is longer than the body; usually empty.
Answer only with JSON: {{"about": "...", "parts": [{{"name": "...", "what": "...", "stage": 0, "mirror": false, "parent": null, "round": null}}], "details": ["..."], "not_in_size": []}}"""
ASK_LINES = """The picture is a technical drawing of this object, seen {word}: {name}. The grid and its numbers are metres: {u} runs across, {v} {updown}. Read coordinates against the grid, to
about a tenth of a small square, and read between the lines.
Give the outline of each of these parts as corners [{u}, {v}] in order around the part, 4 to 24 corners, more where it is curved. Follow the drawn lines of the part exactly, and
give the whole part, also the piece that another part hides, if one can tell how it goes on. Only the part itself, never what is fixed to it and has a name of its own.
{parts}
{round}Leave out a part that cannot be seen in this view. The parts ending with _L: give {which}.
Answer only with JSON: {{"parts": {{"name": [[{u}1, {v}1], [{u}2, {v}2]]}}, "round": {{"name": {{"centre": [{u}, {v}], "radius": 0.0}}}}}}"""
ASK_AGAIN = """The picture is a technical drawing of this object, seen {word}: {name}. The grid and its numbers are metres: {u} runs across, {v} {updown}. Coloured lines with names show
where someone believes the outlines of some parts are. Compare each coloured line with the black lines of the drawing below it. These are the corners:
{parts}
For every part whose coloured line does not lie on the drawn part, or that is another part, give all its corners again, read against the grid. Leave out the ones that are right.
Answer only with JSON: {{"parts": {{"name": [[{u}1, {v}1], [{u}2, {v}2]]}}, "round": {{"name": {{"centre": [{u}, {v}], "radius": 0.0}}}}}}"""
WORD = {"side": "from the side", "front": "from the front", "top": "from above"}


def rulers(img, longest=1700):
    """The picture with numbers from 0 to 1000 along its edges."""
    from PIL import Image, ImageDraw, ImageFont
    k = longest / max(img.size)
    a = img.convert("RGB").resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    out = Image.new("RGB", (a.width + 50, a.height + 30), "white")
    out.paste(a, (50, 30))
    g, font = ImageDraw.Draw(out, "RGBA"), ImageFont.load_default(16)
    for i in range(0, 1001, 50):
        x, y = 50 + i / 1000 * a.width, 30 + i / 1000 * a.height
        g.line([(x, 20), (x, out.height)], fill=(0, 90, 220, 70))
        g.line([(40, y), (out.width, y)], fill=(0, 90, 220, 70))
        g.text((min(x - 10, out.width - 32), 2), str(i), fill=(0, 40, 160), font=font)
        g.text((2, min(y - 8, out.height - 18)), str(i), fill=(0, 40, 160), font=font)
    return out


def numbers(x, n):
    return [float(v) for v in x] if isinstance(x, (list, tuple)) and len(x) == n and all(isinstance(v, (int, float)) and math.isfinite(v) for v in x) else None


def must(server, text, pictures, key):
    for _ in range(3):
        r = server.ask(text, pictures, 24000)
        if isinstance(r, dict) and r.get(key):
            return r
        print("  an answer that cannot be read, asking again")
    sys.exit("The model gave no answer that can be read. Does it see pictures (basalt: --vision dynamic)?")


def snapped(img, box):
    """The box with each edge moved to the outermost drawn line near it: a model reads a place only to about one percent."""
    from PIL import Image
    g = img.convert("L").point(lambda v: 255 if v < 150 else 0)
    out = list(box)
    for e in range(4):
        x0, y0, x1, y1 = (round(c) for c in out)
        across = e % 2 == 0
        m = max(3, round(0.02 * max(x1 - x0, y1 - y0)))
        at, sign = round(out[e]), 1 if e < 2 else -1  # sign: the direction inwards
        cut = (at - m, y0, at + m, y1) if across else (x0, at - m, x1, at + m)
        strip = g.crop(cut)
        # the share of each line of pixels that is drawn, along the edge
        share = list((strip.resize((2 * m, 1), Image.BOX) if across else strip.resize((1, 2 * m), Image.BOX)).tobytes())
        order = range(2 * m) if sign > 0 else range(2 * m - 1, -1, -1)
        inner = next((i for i in order if share[i] > 0 and all(0 <= i + sign * j < 2 * m and share[i + sign * j] > 0 for j in range(min(3, m)))), None)
        if inner is not None:
            out[e] = at - m + inner
    return out


def find_views(server, name, img, length, width, height):
    """{view: the box in pixels, origin, scale, nose}"""
    r = must(server, ASK_VIEWS.format(name=name), [("The drawing:", rulers(img))], "views")
    found, seen = {}, [v for v in r["views"] if isinstance(v, dict)]
    missing = [w for w in VIEWS if w not in [v.get("view") for v in seen]]
    if missing:  # asked for one by one, a view that was overlooked is usually found
        for w in missing:
            more = server.ask(ASK_VIEWS.format(name=name) + f"\nLook only for the view \"{w}\", {WORD[w]}. An empty list if the drawing has none.", [("The drawing:", rulers(img))], 12000)
            seen += [v for v in (more.get("views") or []) if isinstance(v, dict) and v.get("view") == w] if isinstance(more, dict) else []
    for v in seen:
        box = numbers(v.get("box"), 4) if isinstance(v, dict) else None
        if box and v.get("view") in VIEWS and v["view"] not in found and box[2] > box[0] and box[3] > box[1]:
            x0, y0, x1, y1 = (c / 1000 * n for c, n in zip(box, (img.width, img.height) * 2))
            m = 0.08 * max(x1 - x0, y1 - y0)
            cut = (max(0, x0 - m), max(0, y0 - m), min(img.width, x1 + m), min(img.height, y1 + m))
            part = img.crop(tuple(round(c) for c in cut))
            b = numbers(must(server, ASK_BOX.format(name=name, word=WORD[v["view"]], more=f" Its length is {length:g} m." if v["view"] != "front" else ""), [("The view:", rulers(part))], "box").get("box"), 4)
            if b and b[2] > b[0] and b[3] > b[1]:
                w, h = cut[2] - cut[0], cut[3] - cut[1]
                x0, y0, x1, y1 = cut[0] + b[0] / 1000 * w, cut[1] + b[1] / 1000 * h, cut[0] + b[2] / 1000 * w, cut[1] + b[3] / 1000 * h
            x0, y0, x1, y1 = snapped(img, (x0, y0, x1, y1))
            nose = v.get("nose") if v.get("nose") in (("left", "right") if v["view"] == "side" else ("left", "right", "up", "down")) else "left"
            found[v["view"]] = {"box": [round(c) for c in (x0, y0, x1, y1)], "nose": "viewer" if v["view"] == "front" else nose}
    if "side" not in found:
        sys.exit("No view from the side was found in the drawing: cut the drawing so that the views are large, or write object.json by hand")
    for w, v in found.items():
        x0, y0, x1, y1 = v["box"]
        long = y1 - y0 if v["nose"] in ("up", "down") else x1 - x0
        side = found["side"]["box"]
        v["scale"] = (side[2] - side[0]) / length  # the views of a drawing have one scale
        if w == "top" and abs(long / length / v["scale"] - 1) > 0.03:
            print(f"  the view from above is {long / v['scale']:.2f} m long with the scale of the side view, not {length:g} m: one of the two boxes is wrong, look at it in the editor")
        v["origin"] = [(x0 + x1) / 2, (y0 + y1) / 2 if w == "top" else y1]
    if "front" in found:  # a known width tells when the front view has another scale
        f = found["front"]
        if width and abs((f["box"][2] - f["box"][0]) / width / f["scale"] - 1) > 0.06:
            print(f"  the front view is {(f['box'][2] - f['box'][0]) / f['scale']:.2f} m wide with the scale of the side view, not {width:g} m: it gets a scale of its own, look at it in the editor")
            f["scale"] = (f["box"][2] - f["box"][0]) / width
    return found


def read_lines(server, s, img, w, todo, photos):
    """Asks for the outlines of some parts in one view and writes them into the parts; a second look corrects them."""
    view, (i, j) = s["drawing"]["views"][w], VIEWS[w]
    words = {"word": WORD[w], "name": s["name"], "u": AXES[i], "v": AXES[j], "updown": "up" if w != "top" else "is the left side of the object"}
    which = "the one that faces you" if w == "side" else "the one on the left side of the object, where y is above 0"
    turning = {p["name"]: p for p in todo if p["turns"] and p["turns"] not in AXES[i] + AXES[j]}

    def take(r):
        n = 0
        for p in todo:
            poly = (r.get("parts") or {}).get(p["name"]) if isinstance(r.get("parts"), dict) else None
            poly = [numbers(q, 2) for q in poly] if isinstance(poly, list) else []
            if len(poly) >= 3 and None not in poly and p["name"] not in turning:
                p[w], n = [[round(c, 4) for c in q] for q in poly], n + 1
            c = (r.get("round") or {}).get(p["name"]) if isinstance(r.get("round"), dict) else None
            at = numbers(c.get("centre"), 2) if isinstance(c, dict) else None
            if p["name"] in turning and at and isinstance(c.get("radius"), (int, float)) and c["radius"] > 0:
                centre = [None, None, None]
                centre[i], centre[j] = at
                p["round"], n = {"axis": p["turns"], "centre": centre, "radius": float(c["radius"])}, n + 1
        return n
    text = ASK_LINES.format(**words, parts="\n".join(f"- {p['name']}: {p['what']}" for p in todo if p["name"] not in turning), which=which,
                            round=f"These turn and are round or reach a circle with their tips: give centre and radius under \"round\": {', '.join(turning)}.\n" if turning else "")
    r = server.ask(text, [("The drawing with a grid in metres:", grid(img, w, view, view["box"], s))] + photos, 24000)
    got = take(r) if isinstance(r, dict) else 0
    seen = [(p, c) for p in todo for c in shapes(p, w)]
    fixed = 0
    if seen:
        lines = [(COLOURS[n % len(COLOURS)], p["name"], c) for n, (p, c) in enumerate(seen)]
        text = ASK_AGAIN.format(**words, parts="\n".join(f"- {p['name']}: " + (json.dumps(p[w]) if p["name"] not in turning else json.dumps({"centre": [p["round"]["centre"][i], p["round"]["centre"][j]], "radius": p["round"]["radius"]})) for p, _c in seen))
        r = server.ask(text, [("The drawing with the coloured lines:", grid(img, w, view, view["box"], s, lines))], 24000)
        fixed = take(r) if isinstance(r, dict) else 0
    print(f"  {WORD[w]}: {got} of {len(todo)} parts read, {fixed} corrected on a second look", flush=True)


def read_views(server, folder, a):
    """object.json with the size and the views, without parts."""
    from PIL import Image
    img = Image.open(folder / "drawing.png").convert("RGB")
    print("Looking for the views in the drawing ...", flush=True)
    views = find_views(server, a.name, img, a.length, a.width, a.height)
    for w, v in views.items():
        print(f"  {WORD[w]}: {v['box']}, {v['scale']:.1f} pixels per metre")
    across = lambda v, n: (v["box"][n + 2] - v["box"][n]) / v["scale"]
    top_width = (lambda v: across(v, 0 if v["nose"] in ("up", "down") else 1))(views["top"]) if "top" in views else None
    size = [a.length, a.width or (across(views["front"], 0) if "front" in views else top_width) or a.length / 3, a.height or across(views["side"], 1)]
    size = [round(x, 4) for x in size]
    return {"name": a.name, "what": a.about, "size": size, "ground": not a.no_ground, "camera": [33, 9], "drawing": {"views": views}, "parts": []}


def read_parts(server, folder, s):
    """Adds the parts and their outlines."""
    from PIL import Image
    img, size, views = Image.open(folder / "drawing.png").convert("RGB"), s["size"], s["drawing"]["views"]
    photos = [(f"Photograph, {p.stem}:", Image.open(p)) for p in sorted((folder / "photos").glob("*.png"), key=lambda p: (p.stem != "reference", p.name))]
    print("Listing the parts ...", flush=True)
    r = must(server, ASK_PARTS.format(name=s["name"], about=s["what"], size=f"Length {size[0]:g} m, width {size[1]:g} m, height {size[2]:g} m."), [("The drawing:", img)] + photos[:3], "parts")
    used = set()
    for p in r["parts"]:
        name = re.sub(r"[^A-Za-z0-9]+", "_", str(p.get("name", "")) if isinstance(p, dict) else "").strip("_")
        name = re.sub(r"_l(\d*)$", r"_L\1", name.lower())
        if name and name not in used:
            used.add(name)
            s["parts"].append({"name": name, "what": str(p.get("what", "")), "stage": 1 if p.get("stage") else 0, "mirror": bool(p.get("mirror")) and other(name) != name, "parent": p.get("parent"),
                               "turns": p.get("round") if p.get("round") in ("x", "y", "z") else None})
    for p in s["parts"]:
        parent = re.sub(r"_l(\d*)$", r"_L\1", str(p["parent"] or "").lower())
        p["parent"] = parent if parent in used and parent != p["name"] else None
    s["what"] = " ".join(x for x in (s["what"], str(r.get("about", ""))) if x)
    s["details"] = [str(x) for x in r.get("details") or []][:20]
    s["not_in_size"] = [x for x in r.get("not_in_size") or [] if x in used]
    print(f"  {len(s['parts'])} parts: {', '.join(p['name'] for p in s['parts'])}")
    for w in views:
        for n in range(0, len(s["parts"]), 6):
            read_lines(server, s, img, w, s["parts"][n:n + 6], [])
    for p in s["parts"]:  # the third coordinate of an axle comes from the other views
        axis = p.pop("turns")
        if p.get("round"):
            k = AXES.index(axis)
            for w, axes in VIEWS.items():
                if p.get(w) and k in axes and p["round"]["centre"][k] is None:
                    q = [c[axes.index(k)] for c in p[w]]
                    p["round"]["centre"][k] = round((min(q) + max(q)) / 2, 4)
    for p in s["parts"]:  # the left one of a pair lies at y above 0: a model often takes the one on the left of the picture
        for w, n in (("front", 0), ("top", 1)):
            if p["mirror"] and p.get(w) and sum(c[n] for c in p[w]) < 0:
                p[w] = [[-u, v] if n == 0 else [u, -v] for u, v in p[w]]
    return s


# ---- commands ----------------------------------------------------------------------------------------------------------------------

def save(folder, s):
    """One part per line of numbers: easy to correct by hand."""
    text = json.dumps({k: v for k, v in s.items() if k not in ("box", "cameras")}, indent=1, ensure_ascii=False)
    text = re.sub(r"\[\s+((?:-?[\d.e-]+|null)(?:,\s+(?:-?[\d.e-]+|null))*)\s+\]", lambda m: "[" + re.sub(r"\s+", " ", m[1]) + "]", text)
    text = re.sub(r"\[\s+(\[[^\[\]]*\](?:,\s+\[[^\[\]]*\])*)\s+\]", lambda m: "[" + re.sub(r"\s+", " ", m[1]) + "]", text)
    (folder / "object.json").write_text(text + "\n", encoding="utf-8")


def new(a):
    from PIL import Image
    folder = a.folder.expanduser().resolve()
    if (folder / "object.json").exists():
        sys.exit(f"{folder} already holds an object: choose a new folder, or use edit")
    (folder / "photos").mkdir(parents=True, exist_ok=True)
    for name, f in {"reference": a.photo, **{f"reference_{v}": getattr(a, v) for v in ("side", "front", "rear", "top")}, **{f"reference_extra{i}": f for i, f in enumerate(a.extra, 1)}}.items():
        if f:
            img = Image.open(f).convert("RGB")
            img.thumbnail((1600, 1600))
            img.save(folder / "photos" / f"{name}.png")
    if a.drawing:
        img = Image.open(a.drawing).convert("RGB")
        img.thumbnail((4000, 4000))
        img.save(folder / "drawing.png")
        s = read_views(reader(a), folder, a)
    else:
        s = {"name": a.name, "what": a.about, "size": [a.length, a.width or a.length / 3, a.height or a.length / 3], "ground": not a.no_ground, "camera": [33, 9], "parts": [], "details": []}
        print("No --drawing: write the parts into object.json by hand")
    save(folder, s)
    me = f"{sys.executable} {Path(__file__).resolve()}"
    if a.drawing and a.auto:
        return parts(folder, a)
    if a.drawing:
        print(f"\nNow check the scale and the point (0, 0) of every view in the browser, then let the parts be read:\n  {me} edit {folder}\n  {me} parts {folder}" + (f" --claude {a.claude}" if a.claude else ""))


def reader(a):
    import night_loop as N
    server = N.Account(a.claude, a.effort) if a.claude else N.Server(a.url)
    print(f"Reading the drawing with {server.model}")
    return server


def parts(folder, a):
    s = json.loads((folder / "object.json").read_text(encoding="utf-8"))
    if not s.get("drawing", {}).get("views"):
        sys.exit("object.json has no views of a drawing")
    if s["parts"]:
        shutil.copy(folder / "object.json", folder / "object.before.json")
        print("The parts that were there are replaced; the old file is object.before.json")
        s["parts"] = []
    save(folder, read_parts(reader(a), folder, s))
    view(folder)
    print(f"\nNow look at the outlines and correct them:\n  {sys.executable} {Path(__file__).resolve()} edit {folder}")


def view(folder):
    s = load(folder / "object.json")
    f = overlay(folder, s)
    bad = problems(s)
    print(f"{s['name']}: {len(all_parts(s))} parts" + (f", the outlines on the drawing: {f}" if f else ""))
    for p in bad:
        print("  look at this:", p)
    return bad


def edit(folder, port):
    """A page on this computer only, to drag the corners on the drawing."""
    from http.server import BaseHTTPRequestHandler, HTTPServer
    if not (folder / "drawing.png").exists():
        sys.exit(f"{folder} has no drawing.png")
    page = (HERE / "object_editor.html").read_text(encoding="utf-8").replace("/*COLOURS*/[]", json.dumps(COLOURS))

    class H(BaseHTTPRequestHandler):
        def send(self, body, kind, code=200):
            self.send_response(code)
            self.send_header("content-type", kind)
            self.send_header("content-length", str(len(body)))
            self.send_header("cache-control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                self.send(page.encode(), "text/html; charset=utf-8")
            elif self.path == "/drawing.png":
                self.send((folder / "drawing.png").read_bytes(), "image/png")
            elif self.path == "/object.json":
                self.send((folder / "object.json").read_bytes(), "application/json")
            else:
                self.send(b"not found", "text/plain", 404)

        def do_POST(self):
            host = f"127.0.0.1:{port}"
            if self.headers.get("content-type") != "application/json" or self.headers.get("host") != host or self.headers.get("origin", f"http://{host}") != f"http://{host}":
                return self.send(b"refused", "text/plain", 403)  # only the page itself may save
            try:
                s = json.loads(self.rfile.read(int(self.headers["content-length"])))
                if not isinstance(s.get("parts"), list) or not numbers(s.get("size"), 3):
                    raise ValueError("no parts or no size")
                shutil.copy(folder / "object.json", folder / "object.before.json")
                save(folder, s)
                bad = problems(load(folder / "object.json"))
                overlay(folder, load(folder / "object.json"))
                self.send(json.dumps(bad).encode(), "application/json")
            except (ValueError, KeyError, TypeError, AttributeError) as e:
                if (folder / "object.before.json").exists():
                    shutil.copy(folder / "object.before.json", folder / "object.json")
                self.send(json.dumps([f"not saved: {e}"]).encode(), "application/json")

        def log_message(self, *_a):
            pass
    server = HTTPServer(("127.0.0.1", port), H)
    print(f"Open http://127.0.0.1:{port} in the browser. Ctrl+C ends it.")
    webbrowser.open(f"http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    n = sub.add_parser("new", help="read a drawing into a new folder")
    n.add_argument("folder", type=Path)
    n.add_argument("--name", required=True, help="what it is, as exactly as possible")
    n.add_argument("--length", type=float, required=True, help="metres, from the front end to the rear end, without a rotor or gun that reaches further")
    n.add_argument("--width", type=float, help="metres; otherwise from the drawing")
    n.add_argument("--height", type=float, help="metres; otherwise from the drawing")
    n.add_argument("--about", default="", help="what the model should look like: colour, state, which version")
    n.add_argument("--no-ground", action="store_true", help="it does not stand on the ground: no ground in the pictures")
    for v in ("drawing", "photo", "side", "front", "rear", "top"):
        n.add_argument(f"--{v}", type=Path)
    n.add_argument("--extra", type=Path, nargs="+", default=[])
    n.add_argument("--auto", action="store_true", help="read the parts at once, without a look at the views first")
    for word in ("edit", "view"):
        e = sub.add_parser(word)
        e.add_argument("folder", type=Path)
        e.add_argument("--port", type=int, default=8123)
    r = sub.add_parser("parts", help="let a model list the parts and read their outlines")
    r.add_argument("folder", type=Path)
    for p in (n, r):
        p.add_argument("--url", default="http://127.0.0.1:8080")
        p.add_argument("--claude", metavar="MODEL", help="use the Claude account of this computer with this model, not a local server")
        p.add_argument("--effort", default="medium")
    a = ap.parse_args()
    if a.do == "new":
        for f in [a.drawing, a.photo, a.side, a.front, a.rear, a.top, *a.extra]:
            if f and not f.is_file():
                ap.error(f"no such file: {f}")
        return new(a)
    folder = a.folder.expanduser().resolve()
    if not (folder / "object.json").exists():
        ap.error(f"{folder} has no object.json")
    edit(folder, a.port) if a.do == "edit" else parts(folder, a) if a.do == "parts" else view(folder)


if __name__ == "__main__":
    main()
