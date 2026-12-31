"""The shape of the M2A2 Bradley in numbers (bradley_dimensions.json, read from a drawing) against a measured model (blender_measure.py).

deviations(m)          what differs from the drawing, in metres: [{name, stage, off, tol, text}]
table()                the numbers as Markdown for the builder: DIMENSIONS.md
picture(m, file)       the side of the model without perspective in grey, with the outline of the drawing in colour
"""
import json
from pathlib import Path

D = json.loads((Path(__file__).resolve().parent / "bradley_dimensions.json").read_text(encoding="utf-8"))


def height(line, x):
    """The upper edge of an outline at x."""
    zs = []
    for (x0, z0), (x1, z1) in zip(line, line[1:] + line[:1]):
        if min(x0, x1) <= x <= max(x0, x1) and x0 != x1:
            zs.append(z0 + (z1 - z0) * (x - x0) / (x1 - x0))
    return max(zs) if zs else None


def deviations(m):
    O, S, out = m["objects"], m["outline"], []

    def add(name, stage, now, want, tol, what, unit="m"):
        if now is None:
            out.append({"name": name, "stage": stage, "off": 0.5, "tol": tol, "text": f"{what}: nothing found there, the drawing has {want:.2f} {unit}"})
            return
        out.append({"name": name, "stage": stage, "off": abs(now - want), "tol": tol, "text": f"{what}: {now:.2f} {unit}, the drawing has {want:.2f} ({now - want:+.2f})"})

    def several(name, stage, pairs, tol, what):
        """Several numbers of one part as one entry: {word: (now, want)}; the largest difference counts."""
        if any(n is None for n, _w in pairs.values()):
            return add(name, stage, None, 0, tol, what)
        out.append({"name": name, "stage": stage, "off": max(abs(n - w) for n, w in pairs.values()), "tol": tol,
                    "text": f"{what}: now " + ", ".join(f"{k} {n:.2f}" for k, (n, _w) in pairs.items()) + "; the drawing has " + ", ".join(f"{k} {w:.2f}" for k, (_n, w) in pairs.items())})

    def line(name, stage, pairs, tol, what):
        """The worst place of a line; pairs: (x, now, want)."""
        pairs = [(x, n, w) for x, n, w in pairs if w is not None]
        miss = [x for x, n, _w in pairs if n is None]
        if len(miss) > len(pairs) / 3:
            out.append({"name": name, "stage": stage, "off": 0.5, "tol": tol, "text": f"{what}: missing at x {miss[0]:.1f} to {miss[-1]:.1f}"})
            return
        x, n, w = max((p for p in pairs if p[1] is not None), key=lambda p: abs(p[1] - p[2]))
        mean = sum(abs(p[1] - p[2]) for p in pairs if p[1] is not None) / max(1, len(pairs) - len(miss))
        out.append({"name": name, "stage": stage, "off": mean + 0.3 * abs(n - w), "tol": tol,
                    "text": f"{what}: on average {mean:.2f} m off, worst at x {x:.1f}: {n:.2f}, the drawing has {w:.2f} ({n - w:+.2f})"})
    at = dict(zip([round(x, 1) for x in S["x"]], zip(S["hull_top"], S["turret_top"])))
    line("front plate", 0, [(x, at[x][0], height(D["hull_side"], x)) for x in (3.0, 2.8, 2.6, 2.4, 2.2)], 0.12, "height z of the front plate in the middle of the vehicle")
    line("deck", 0, [(x, at[x][0], height(D["hull_side"], x)) for x in (1.8, 1.4, 1.0, 0.0, -0.8, -1.6)], 0.10, "height z of the hull roof")
    line("turret roof", 0, [(x, at[x][1], height(D["turret_side"], x)) for x in (0.2, 0.0, -0.4, -0.8, -1.2, -1.6)], 0.14, "height z of the turret roof")
    cells = {k: [(3.475 - 0.05 * i, 3.175 - 0.05 * j) for j, row in enumerate(S["side"]) for i, c in enumerate(row) if c == k] for k in "gtl"}
    tur = [c for c in cells["t"] if c[1] > 2.25]
    pts = lambda key, i, f: f(p[i] for p in D[key])
    add("turret front", 0, max((x for x, z in tur if z < 2.6), default=None), pts("turret_side", 0, max) + 0.05, 0.25, "front end x of the turret, without the mantlet and the gun")
    add("turret rear", 0, min((x for x, _z in tur), default=None), pts("turret_side", 0, min), 0.20, "rear end x of the turret with its stowage box")
    b = O["launcher"]["box"] if "launcher" in O else None
    want = {"front x": (1, 0, max), "rear x": (0, 0, min), "top z": (1, 2, max), "bottom z": (0, 2, min)}
    several("launcher", 1, {k: (b and b[i][a], pts("launcher_side", a // 2, f)) for k, (i, a, f) in want.items()}, 0.12, "ends of the launcher box")
    g = O["gun_barrel"]["box"] if "gun_barrel" in O else None
    add("gun muzzle", 0, g and g[1][0], pts("gun_side", 0, max), 0.25, "muzzle x of the gun")
    add("gun height", 1, g and (g[0][2] + g[1][2]) / 2, 2.51, 0.10, "height z of the gun")
    k = O.get("skirt_L", {}).get("box")
    several("skirt", 0, {"front x": (k and k[1][0], 3.18), "rear x": (k and k[0][0], -2.80), "bottom z": (k and k[0][2], 0.69)}, 0.10, "ends of the lower skirt (skirt_L)")
    low, high = (dict(zip([round(x, 1) for x in S["x"]], S["flank"][z])) for z in ("1.35", "1.75"))
    plane = sorted(v for x, v in low.items() if v and -2.5 <= x <= 1.0)
    plane = plane[len(plane) // 2] if plane else None
    if plane:  # the upper row of the side armour begins behind the driver; in front of it the hull is narrower
        start = max((x for x, v in high.items() if v and v >= plane - 0.12 and x <= 2.4), default=-3.0)
        add("upper side armour", 0, start, 0.65, 0.30, "front end x of the upper row of the side armour (z 1.55 to 1.94); in front of it the side is lower and the hull lies further in")
        front = max((x for x, v in low.items() if v and v >= plane - 0.15), default=-3.0)
        add("lower side armour", 0, front, 3.0, 0.25, "front end x of the lower row of the side armour (z 1.16 to 1.55)")
    axle = lambda n, i: O[n]["origin"][i] if n in O else None
    several("road wheels", 1, {f"wheel {i}": (axle(f"wheel_L{i}", 0), x) for i, x in enumerate(D["wheels_x"], 1)}, 0.08, "axles of the road wheels, x")
    for n, where in (("sprocket", "at the front"), ("idler", "at the rear")):
        several(n, 1, {"x": (axle(f"{n}_L", 0), D[n][0]), "z": (axle(f"{n}_L", 2), D[n][1])}, 0.14, f"axle of the {n} ({where})")
    return out


def error(m):
    """All deviations beyond their tolerance together, in metres: the smaller, the closer the shape is to the drawing."""
    return sum(min(1.0, max(0.0, d["off"] - d["tol"])) for d in deviations(m))


def table():
    line = lambda key: ", ".join(f"({x:g}, {z:g})" for x, z in D[key])
    return f"""# Dimensions of the M2A2, read from a drawing

Metres. X forward (0 = middle of the vehicle), Y left, Z up from the ground. The points are the corners of outlines seen from the side, in order.
**These numbers come before the photos.** Build the shapes from them, not by eye.

| Part, seen from the side | Corners (x, z) |
|---|---|
| hull without skirts, tracks and headlights | {line("hull_side")} |
| lower row of the side armour | {line("lower_armour_side")} |
| upper row of the side armour, begins behind the driver | {line("upper_armour_side")} |
| lower skirt, 7 plates with one handle each | {line("skirt_side")} |
| turret with the stowage box at its rear | {line("turret_side")} |
| launcher on the left side of the turret | {line("launcher_side")} |
| sight housing on the turret roof | {line("sight_side")} |
| gun, without the cone-shaped mantlet from x 0.97 to 0.71 | {line("gun_side")} |

| Place | Value |
|---|---|
| axles of the road wheels, x | {", ".join(f"{x:g}" for x in D["wheels_x"])}; the gap between wheel 3 and 4 is larger |
| sprocket (toothed, drives the track, at the front) and idler (open wheel with spokes, at the rear), axle (x, z) | ({D["sprocket"][0]:g}, {D["sprocket"][1]:g}) and ({D["idler"][0]:g}, {D["idler"][1]:g}) |
| turret, from right to left, y | -1.33 to 0.72 at its base, its right side leans in towards the roof |
| launcher, y | 0.82 to 1.20 |
| gun, y | -0.2 |
| sight housing, y | 0.0 to 0.6 |
| driver's hatch, middle (x, y) | (1.45, 0.7), about 0.85 x 0.8 |
| cargo hatch on the rear deck, x and y | -1.8 to -2.6 and -0.75 to 0.65, a flat pyramid up to z 2.3 |
| tiles on the front plate | 3 rows of 8, from z 1.35 to 1.95, y -1.3 to 1.3 |
| headlight boxes, middle (y, z) | (1.3, 1.66) and (-1.3, 1.66), x 2.65 to 2.9 |
| lower hull between the tracks | y -0.94 to 0.94, bottom z 0.5 |
| ramp | 1.62 wide, z 0.6 to 1.94 |
| oval door in the ramp | middle y 0.33, 0.71 wide, z 0.78 to 1.92 |
| loop of cable on the ramp | middle y -0.46, z 1.45, 0.68 across |
| rear boxes | y 0.86 to 1.48 on both sides, z 1.1 to 1.75, x back to -3.29; above them the tail lights |

`check.py` compares the model with these numbers and draws `shots/outline.png`: your model from the side in grey, the drawing as coloured lines.
"""


def picture(m, file):
    from PIL import Image, ImageDraw
    k, S = 200, m["outline"]  # pixels per metre
    P = lambda x, z: (round((3.6 - x) * k), round((3.3 - z) * k))
    img = Image.new("RGB", (7 * k + 40, round(3.4 * k)), "white")
    d = ImageDraw.Draw(img)
    grey = {"h": (190, 190, 190), "t": (150, 150, 150), "l": (120, 120, 120), "g": (90, 90, 90)}
    for j, row in enumerate(S["side"]):
        for i, c in enumerate(row):
            if c in grey:
                x, y = P(3.5 - 0.05 * i, 3.2 - 0.05 * j)
                d.rectangle([x, y, x + 9, y + 9], fill=grey[c])
    for v in range(-3, 4):
        d.line([P(v, 3.3), P(v, 0)], fill=(215, 225, 240))
        d.text((P(v, 0)[0] + 3, P(v, 0)[1] + 4), f"x {v}", fill="black")
    for v in range(0, 4):
        d.line([P(3.6, v), P(-3.6, v)], fill=(215, 225, 240))
        d.text((3, P(0, v)[1] - 12), f"z {v}", fill="black")
    for key, colour in (("hull_side", "red"), ("upper_armour_side", "darkorange"), ("lower_armour_side", "purple"), ("skirt_side", "brown"), ("turret_side", "blue"),
                        ("launcher_side", "green"), ("sight_side", "magenta"), ("gun_side", "blue")):
        d.line([P(*p) for p in D[key] + D[key][:1]], fill=colour, width=3)
    for x, z, r in [(x, 0.36, 0.305) for x in D["wheels_x"]] + [(*D["sprocket"], 0.27), (*D["idler"], 0.25)]:
        a, b = P(x, z)
        d.ellipse([a - r * k, b - r * k, a + r * k, b + r * k], outline="red", width=3)
    img.save(file)
