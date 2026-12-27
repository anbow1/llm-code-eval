"""
Game-building task set (run with --suite game): one small, realistic 3D game scene with real physics, for a model
alone or for a coding agent (see make_game_kit.py). 60 minutes.

g1_amphibious   a BMP-1 / BWP-1 infantry fighting vehicle that drives down a river bank, swims across and climbs out.
                It must float because of its volume and mass, not because of an animation: the checks change the mass,
                the start position and the attitude, and measure draught, damping, speed and the crossing.

The checks read the simulation through window.__game. How real it looks is rated by eye from the saved pictures.
Uses the same system prompt as tasks.py.
"""
import math

from tasks import THREE_SYSTEM  # noqa: F401  (re-exported)

VIEWPORT = (1280, 720)
RAD = math.pi / 180

# One evaluate per scenario, so one that fails does not take the others with it.
HELPERS = r"""
  const g = window.__game;
  const run = (secs, f, dt = 1 / 60) => {
    const n = Math.round(secs / dt), out = [];
    for (let i = 0; i < n; i++) { g.step(dt); if (f) out.push(f(g.state())); }
    return out;
  };
  const start = o => { g.paused = true; g.reset({ waves: false, autopilot: false, ...o });
                       g.control({ throttle: 0, steer: 0 }); };
  const find = n => { let r = null; g.vehicle.traverse(o => { if (o.name === n) r = o; }); return r; };
  const box = (root, skip) => {
    // world bounding box of the visible meshes below root, without the parts in skip
    root.updateWorldMatrix(true, true);
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    const walk = o => {
      if (skip.includes(o.name) || !o.visible) return;
      const p = o.isMesh && o.geometry && o.geometry.attributes.position;
      if (p) {
        const mats = [];
        if (o.isInstancedMesh) for (let i = 0; i < o.count; i++) {
          const m = o.matrixWorld.clone(); o.getMatrixAt(i, m); mats.push(m.premultiply(o.matrixWorld));
        } else mats.push(o.matrixWorld);
        const v = o.position.clone(), st = Math.max(1, Math.floor(p.count / 3000));
        for (const m of mats) for (let i = 0; i < p.count; i += st) {
          v.fromBufferAttribute(p, i).applyMatrix4(m);
          [v.x, v.y, v.z].forEach((c, k) => { lo[k] = Math.min(lo[k], c); hi[k] = Math.max(hi[k], c); });
        }
      }
      o.children.forEach(walk);
    };
    walk(root);
    return { lo, hi };
  };
  const frame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
"""


def _js(body):
    return "async () => {" + HELPERS + body + "}"


API_JS = _js(r"""
  if (!g) return null;
  const s = g.state(), num = ['t', 'x', 'y', 'z', 'heading', 'pitch', 'roll', 'vx', 'vy', 'vz', 'mass',
                              'submergedVolume', 'wheelAngle'];
  return { fns: ['reset', 'step', 'state', 'control', 'groundHeight'].every(k => typeof g[k] === 'function'),
           nums: num.every(k => Number.isFinite(s[k])), afloat: typeof s.afloat === 'boolean',
           vehicle: !!(g.vehicle && g.vehicle.isObject3D) };
""")
LAND_JS = _js(r"""
  start({ x: -120, z: 0, heading: 0 }); run(4);
  const s = g.state(), ground = g.groundHeight(s.x, s.z);
  await frame();
  const b = box(g.vehicle, ['gun_barrel', 'antenna', 'wake']), tb = box(g.vehicle, []);
  const w = g.vehicle.getWorldPosition(g.vehicle.position.clone());
  const names = []; g.vehicle.traverse(o => { if (o.name) names.push(o.name); });
  const wk = window.__scene.getObjectByName('wake');
  return { s, ground, b, low: tb.lo[1], w: [w.x, w.y, w.z], names, wake: !!wk && wk.visible };
""")
DRIVE_JS = _js(r"""
  start({ x: -120, z: -60, heading: -Math.PI / 2 }); run(3);   // heading -90 deg: towards +z, along the river
  const q0 = find('wheel_L1') ? find('wheel_L1').getWorldQuaternion(g.vehicle.quaternion.clone()) : null;
  g.control({ throttle: 1, steer: 0 });
  const v = run(8, s => [s.x, s.z, Math.hypot(s.vx, s.vz), s.wheelAngle]);
  await frame();
  const w = find('wheel_L1'), q1 = w ? w.getWorldQuaternion(g.vehicle.quaternion.clone()) : null;
  g.control({ throttle: 0.5, steer: 1 });
  const h0 = g.state().heading; run(2); const h1 = g.state().heading;
  return { v, turned: q0 && q1 ? q0.angleTo(q1) : 0, dh: h1 - h0 };
""")
FLOAT_JS = _js(r"""
  const out = {};
  for (const m of [10500, 13200, 15000]) {
    start({ x: 0, z: 0, y: 0.2, heading: 0, mass: m }); run(40);
    const s = g.state(); await frame();
    const w = g.vehicle.getWorldPosition(g.vehicle.position.clone());
    out[m] = { s, w: [w.x, w.y, w.z], hull: find('hull') ? box(find('hull'), []) : null };
  }
  start({ x: 0, z: 0, y: 0.2, heading: 0, mass: 21000 }); run(40);
  out.heavy = { s: g.state(), bed: g.groundHeight(0, 0) };
  return out;
""")
DAMP_JS = _js(r"""
  start({ x: 0, z: 0, y: 0.2, heading: 0 }); run(40); const y0 = g.state().y;
  start({ x: 0, z: 0, y: y0 + 0.5, heading: 0 });
  const y = run(25, s => s.y - y0);
  start({ x: 0, z: 0, y: y0, heading: 0, roll: 0.2 });
  const r = run(25, s => s.roll);
  start({ x: 0, z: 0, y: y0, heading: 0, pitch: 0.12 }); const p = run(25, s => s.pitch);
  return { y, r, p, y0 };
""")
SWIM_JS = _js(r"""
  start({ x: 0, z: -80, y: 0, heading: -Math.PI / 2 }); run(15);
  g.control({ throttle: 1, steer: 0 });
  const v = run(45, s => Math.hypot(s.vx, s.vz));
  await frame();
  const wk = window.__scene.getObjectByName('wake'), wake = !!wk && wk.visible;
  g.control({ throttle: 0, steer: 0 });
  const c = run(40, s => Math.hypot(s.vx, s.vz));
  start({ x: 0, z: 0, y: 0, heading: 0 }); run(10);
  g.control({ throttle: 0.6, steer: 1 }); const h0 = g.state().heading; run(10); const right = g.state().heading - h0;
  start({ x: 0, z: 0, y: 0, heading: 0 }); run(10);
  g.control({ throttle: 0.6, steer: -1 }); const h2 = g.state().heading; run(10); const left = g.state().heading - h2;
  return { v, c, wake, right, left };
""")
CROSS_JS = _js(r"""
  start({ autopilot: true });
  const s0 = g.state();
  const p = run(150, s => [s.x, s.y, s.z, s.pitch, s.afloat, g.groundHeight(s.x, s.z), s.submergedVolume, s.roll]);
  return { s0, p };
""")
SPLIT_JS = _js(r"""
  // the same 1.5 s while it still bobs, 12 s of swimming and 5 s on land, in one step, at 60 fps and at 24 fps
  const all = f => {
    const out = [];
    for (const [secs, o] of [[1.5, { x: 0, y: 0.6 }], [12, { x: 0, y: 0.6 }], [5, { x: -120, y: 2.3 }]]) {
      start({ z: 0, heading: 0.3, roll: 0.1, mass: 12100, ...o }); g.control({ throttle: 0.8, steer: 0.2 });
      f(secs); const s = g.state(); out.push([s.x, s.y, s.z, s.heading, s.t - secs]);
    }
    return out;
  };
  return [all(t => g.step(t)), all(t => run(t)), all(t => run(t, null, 1 / 24))];
""")
WAVES_JS = _js(r"""
  start({ x: 0, z: 0, y: 0, heading: 0.4, waves: true }); run(15);
  const s = run(40, s => [s.y, s.pitch, s.roll, s.afloat]);
  return s;
""")
PICTURES = [  # file, seconds of the crossing or a rule for when to stop
    ("land.png", "s => s.t >= 2"),
    ("entry.png", "s => s.submergedVolume > 3"),
    ("river.png", "s => s.afloat && s.x > -4"),
    ("exit.png", "s => s.x > 0 && !s.afloat && s.submergedVolume < 5"),
]
COVER_JS = r"""
() => {
  // share of the frame covered by the vehicle's bounding box, and whether its centre is in view
  const g = window.__game, cam = window.__camera; cam.updateMatrixWorld(true); g.vehicle.updateWorldMatrix(true, true);
  let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
  g.vehicle.traverse(o => {
    const p = o.isMesh && !o.isInstancedMesh && o.visible && o.name !== 'wake' && o.geometry.attributes.position; if (!p) return;
    const v = o.position.clone(), st = Math.max(1, Math.floor(p.count / 200));
    for (let i = 0; i < p.count; i += st) {
      v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld).project(cam); if (v.z > 1) continue;
      x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); y0 = Math.min(y0, v.y); y1 = Math.max(y1, v.y);
    }
  });
  return { w: (x1 - x0) / 2, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 };
}
"""

KEYS = ["game_api", "stands_on_ground", "size_bwp1", "parts_named", "drawn_where_simulated", "land_speed",
        "wheels_roll", "land_turns", "floats_at_rest", "volume_equals_mass", "deeper_when_loaded", "deck_above_water",
        "sinks_when_too_heavy", "heave_damped", "roll_and_pitch_return", "water_speed_7kmh", "coasts_to_stop",
        "water_turns_both_ways", "wake_only_when_swimming", "crosses_the_river", "bank_changes_pitch", "no_jumps",
        "same_for_any_step", "moves_with_waves", "vehicle_in_frame"]


def check_amphibious(ctx, say=None):
    """say(key, measured): called with what was measured, for the kit's check.py."""
    say = say or (lambda k, m: None)
    res = {k: False for k in KEYS}

    def put(key, ok, measured=""):
        res[key] = bool(ok)
        say(key, measured)

    def section(js, fn):
        d = ctx.eval(js)
        if d:
            try:
                fn(d)
            except (KeyError, TypeError, IndexError, ValueError, ZeroDivisionError):
                pass  # a missing or null value: the keys of this section stay failed

    api = ctx.eval(API_JS) or {}
    put("game_api", bool(api) and all(api.values()), api or "no window.__game, or it throws")
    if not api:
        return res

    def land(d):
        s, lo, hi = d["s"], d["b"]["lo"], d["b"]["hi"]
        off = s["y"] - d["ground"]
        put("stands_on_ground", abs(off) <= 0.12 and abs(s["vy"]) < 0.02 and s["submergedVolume"] < 0.01
            and not s["afloat"] and abs(d["low"] - d["ground"]) <= 0.2,
            f"y - ground = {off:.2f} m, lowest drawn point - ground = {d['low'] - d['ground']:.2f} m")
        size = [hi[i] - lo[i] for i in range(3)]
        put("size_bwp1", 6.4 <= size[0] <= 7.1 and 2.75 <= size[2] <= 3.15 and 1.75 <= size[1] <= 2.35,
            f"length {size[0]:.2f}, width {size[2]:.2f}, height {size[1]:.2f} m without gun and antenna")
        need = ["hull", "turret", "gun_barrel", "track_L", "track_R"] + [f"wheel_{a}{i}" for a in "LR" for i in range(1, 7)]
        missing = [n for n in need if n not in d["names"]]
        put("parts_named", not missing, f"missing: {', '.join(missing) or 'none'}")
        dist = math.dist(d["w"], [s["x"], s["y"], s["z"]])
        put("drawn_where_simulated", dist <= 0.05, f"vehicle object is {dist:.2f} m from state()")
        res["_wake_land"] = d["wake"]
    section(LAND_JS, land)

    def drive(d):
        v = d["v"]
        top = max(r[2] for r in v)
        put("land_speed", 5 <= top <= 18.5 and v[29][2] < 0.7 * top, f"{top * 3.6:.0f} km/h after 8 s of full throttle")
        a, b = v[len(v) // 2], v[-1]
        dist, ang = math.hypot(b[0] - a[0], b[1] - a[1]), abs(b[3] - a[3])
        put("wheels_roll", dist > 3 and abs(ang * 0.3 / dist - 1) <= 0.1 and d["turned"] > 0.01,
            f"{dist:.1f} m driven, wheels rolled {ang * 0.3:.1f} m")
        put("land_turns", -4 < d["dh"] < -0.15, f"steer 1 for 2 s: heading {d['dh'] / RAD:.0f} deg (must be negative)")
    section(DRIVE_JS, drive)

    def floats(d):
        rows = [d[k] for k in ("10500", "13200", "15000")]
        off = max(math.dist(r["w"], [r["s"]["x"], r["s"]["y"], r["s"]["z"]]) for r in rows)
        put("drawn_where_simulated", res["drawn_where_simulated"] and off <= 0.05,
            f"vehicle object is up to {off:.2f} m from state() afloat")
        rest = all(abs(r["s"]["vy"]) < 0.02 and abs(r["s"]["pitch"]) < 4 * RAD and abs(r["s"]["roll"]) < 2 * RAD
                   and r["s"]["afloat"] for r in rows)
        put("floats_at_rest", rest, "; ".join(f"{r['s']['mass'] / 1000:.1f} t: vy {r['s']['vy']:.3f}, pitch "
                                              f"{r['s']['pitch'] / RAD:.1f}, roll {r['s']['roll'] / RAD:.1f} deg" for r in rows))
        put("volume_equals_mass", all(abs(r["s"]["submergedVolume"] / (r["s"]["mass"] / 1000) - 1) <= 0.03 for r in rows)
            and [r["s"]["mass"] for r in rows] == [10500, 13200, 15000],
            "; ".join(f"{r['s']['mass'] / 1000:.1f} t: {r['s']['submergedVolume']:.2f} m3" for r in rows))
        y = [r["s"]["y"] for r in rows]
        # waterplane about 6 x 2.7 m: 1 t more is about 6 cm deeper
        put("deeper_when_loaded", 0.08 <= y[0] - y[1] <= 0.35 and 0.05 <= y[1] - y[2] <= 0.25,
            f"y at 10.5 / 13.2 / 15 t: {y[0]:.2f} / {y[1]:.2f} / {y[2]:.2f} m")
        h = rows[1]["hull"]
        put("deck_above_water", 0.05 <= h["hi"][1] <= 0.9 and h["lo"][1] <= -0.4,
            f"drawn hull from {h['lo'][1]:.2f} to {h['hi'][1]:.2f} m around the water level")
        hv = d["heavy"]
        put("sinks_when_too_heavy", not hv["s"]["afloat"] and hv["s"]["y"] - hv["bed"] <= 0.3 and hv["s"]["y"] <= -2.5,
            f"21 t: y {hv['s']['y']:.2f} m, river bed {hv['bed']:.2f} m")
    section(FLOAT_JS, floats)

    def damp(d):
        y, r, p = d["y"], d["r"], d["p"]
        end = lambda a: max(abs(v) for v in a[-180:])
        put("heave_damped", min(y) < -0.03 and max(y) < 0.6 and end(y) < 0.03 and min(y) > -0.6,
            f"dropped from 0.5 m: lowest {min(y):.2f} m, last 3 s within {end(y):.3f} m of rest")
        rest = sum(p[-180:]) / 180
        put("roll_and_pitch_return", end(r) < 0.03 and abs(rest) < 4 * RAD and max(abs(v - rest) for v in p[-180:]) < 0.02
            and abs(r[29]) > 0.02,  # it takes time: an attitude that is reset at once is not physics
            f"roll 0.2 -> {end(r):.3f}, pitch 0.12 -> {rest:.3f} rad")
    section(DAMP_JS, damp)

    def swim(d):
        v, c = d["v"], d["c"]
        put("water_speed_7kmh", 1.65 <= v[-1] <= 2.25 and v[59] < 0.8 * v[-1],
            f"{v[-1] * 3.6:.1f} km/h at full throttle, {v[59] * 3.6:.1f} after 1 s")
        put("coasts_to_stop", c[59] > 0.25 * v[-1] and c[-1] < 0.35, f"{c[59]:.2f} m/s after 1 s without throttle, {c[-1]:.2f} after 40 s")
        put("water_turns_both_ways", -3.5 < d["right"] < -0.15 and 0.15 < d["left"] < 3.5,
            f"steer 1: {d['right'] / RAD:.0f} deg, steer -1: {d['left'] / RAD:.0f} deg in 10 s")
        put("wake_only_when_swimming", d["wake"] and not res.get("_wake_land"),
            f"visible when swimming: {d['wake']}, on land: {res.get('_wake_land')}")
    section(SWIM_JS, swim)

    def cross(d):
        p = d["p"]
        aflo = [i for i, r in enumerate(p) if r[4]]
        done = next((i for i, r in enumerate(p) if aflo and i > aflo[0] and r[0] >= 40 and not r[4] and r[6] < 0.01), None)
        put("crosses_the_river", d["s0"]["x"] <= -40 and not d["s0"]["afloat"] and len(aflo) >= 600 and done is not None,
            f"start x {d['s0']['x']:.0f} m, afloat {len(aflo) / 60:.0f} s, far bank after "
            f"{'never' if done is None else f'{done / 60:.0f} s'}")
        q = p[:done + 1] if done else p
        lo, hi = min(r[3] for r in q), max(r[3] for r in q)
        put("bank_changes_pitch", -35 * RAD <= lo <= -5 * RAD and 5 * RAD <= hi <= 35 * RAD and max(abs(r[7]) for r in q) < 0.3,
            f"pitch from {lo / RAD:.0f} to {hi / RAD:.0f} deg")
        step = max(math.dist(a[:3], b[:3]) for a, b in zip(q, q[1:]))
        turn = max(abs(a[3] - b[3]) for a, b in zip(q, q[1:]))
        below = min(r[1] - r[5] for r in q)
        put("no_jumps", step <= 0.35 and turn <= 0.06 and below >= -0.35,
            f"largest move in 1/60 s {step:.2f} m, pitch {turn / RAD:.1f} deg, deepest below the ground {below:.2f} m")
    section(CROSS_JS, cross)

    def split(d):
        # y must agree better than x and z: one internal step of 1/120 s more or less is 0.1 m at 13 m/s
        tol = (0.15, 0.02, 0.15, 0.02, 0.02)
        diff = [[abs(a - b) for a, b in zip(d[0][k], o[k])] for o in d[1:] for k in range(3)]
        put("same_for_any_step", all(x <= t for r in diff for x, t in zip(r, tol)) and all(abs(r[4]) < 0.02 for r in d[0]),
            "largest difference in x, y, z, heading: " + ", ".join(f"{max(r[i] for r in diff):.3f}" for i in range(4)))
    section(SPLIT_JS, split)

    def waves(d):
        rng = [max(r[i] for r in d) - min(r[i] for r in d) for i in range(3)]
        put("moves_with_waves", all(r[3] for r in d) and 0.02 <= rng[0] <= 0.8 and 0.01 <= max(rng[1:]) <= 0.6,
            f"heave {rng[0]:.2f} m, pitch {rng[1] / RAD:.1f}, roll {rng[2] / RAD:.1f} deg")
    section(WAVES_JS, waves)

    cover = pictures(ctx)
    good = [c for c in cover if c and 0.2 <= c["w"] <= 0.85 and abs(c["cx"]) < 0.5 and abs(c["cy"]) < 0.6]
    put("vehicle_in_frame", len(good) >= 3 and len(cover) == 4,
        "width of the vehicle in the frame: " + ", ".join("–" if not c else f"{c['w'] * 100:.0f}%" for c in cover))
    res.pop("_wake_land", None)
    return res


def pictures(ctx):
    """Four moments of the crossing, saved next to the screenshot; returns the vehicle's place in each frame."""
    out = []
    ctx.eval("() => { const g = window.__game; g.paused = true; g.reset({ autopilot: true, waves: true }); }")
    for name, rule in PICTURES:
        ok = ctx.eval("() => { const g = window.__game, f = " + rule + "; for (let i = 0; i < 9000; i++) {"
                      " if (f(g.state())) return true; g.step(1 / 60); } return false; }")
        if not ok:
            out.append(None)
            continue
        ctx.eval("() => { window.__game.paused = false; }")   # let the camera and the spray catch up
        ctx.page.wait_for_timeout(1200)
        ctx.eval("() => { window.__game.paused = true; }")
        ctx.page.wait_for_timeout(300)
        (ctx.workdir / name).write_bytes(ctx.page.screenshot())
        out.append(ctx.eval(COVER_JS))
    ctx.eval("() => { window.__game.paused = false; }")
    return out


THREE_TASKS = [
    {
        "id": "g1_amphibious",
        "viewport": VIEWPORT,
        "resize_wait": 3000,
        "standalone": True,
        "check": check_amphibious,
        "prompt": """Build a small, realistic game scene: a BMP-1 (Polish BWP-1) infantry fighting vehicle drives down a river bank, swims
across the river and climbs out on the other side. It must float because of its volume and its mass. The checks change
the mass, the start position and the attitude, so a prepared animation fails. No shooting in this scene.

Units: metres, kilograms, seconds, radians. Y is up. Calm water level: y = 0. Water density 1000 kg/m3, g = 9.81.

World
- The river runs along z, at least from z = -200 to z = 200. Its bed is at y = -4 for |x| <= 12.
- The banks rise from the bed to y = 2 between |x| = 12 and |x| = 45, with a slope of 8 to 25 degrees where the vehicle
  drives (z near 0). For 60 <= |x| <= 200 the ground is flat (y = 2, bumps of at most 3 cm).
- groundHeight(x, z) returns the ground or river bed height that is drawn and that the tracks touch.
- Surroundings: grass, mud at the water line, reeds, trees and bushes, a far tree line, sky, a light haze.

Vehicle (real data)
- Mass 13 200 kg, length 6.74 m, width over the tracks 2.94 m, height about 2.0 m with the turret, ground clearance
  0.37 m. The watertight hull has a volume of 18 m3, spread over its length and width, so above 18 t it must sink.
- Six road wheels on each side (radius 0.3 m), a front drive sprocket, a rear idler, three support rollers, tracks with
  visible links. A low hull with a long, very flat ribbed front plate and a sharp nose, a small flat cone-shaped turret
  in the middle with a short gun barrel, a raised trim vane at the nose when swimming, hatches, rear doors, side skirts over the tracks.
- Model origin: the centre of the vehicle at the height of the bottom of the tracks. At heading 0 it faces +x. A
  positive heading turns it to the left (rotation about +y), positive pitch is nose up, positive roll is right side
  down. Apply them in the order heading, pitch, roll.
- Object names in the vehicle: hull, turret, gun_barrel, track_L, track_R, wheel_L1 ... wheel_L6, wheel_R1 ... wheel_R6.
  Name an antenna "antenna". The hull is the watertight body without the turret and the running gear.

Physics (fixed internal step of 1/120 s; compute it from forces, not from a path)
- Buoyancy: the submerged part of the 18 m3 at the current height, pitch and roll, split into many cells, so that it
  also gives the righting moments. At rest: submerged volume = mass / 1000. Heave, pitch and roll are damped: dropped
  from 0.5 m above its rest height, the vehicle dips below it and is calm after about 15 s.
- Ground: springs and dampers along both tracks, so that it follows the slope. Both can act at once at the water's edge.
- Drive: on land it accelerates over several seconds, up to 65 km/h. In the water the tracks push it to 7 km/h
  (1.94 m/s) at full throttle, against a drag that grows with speed. Without throttle it slows down gradually.
- Steering: steer = 1 turns right (the heading decreases), -1 turns left, on land and in the water.
- Waves of a few centimetres when waves are on; the vehicle moves with them.

window.__game = {
  paused,                 // boolean; the render loop calls step(delta) only while it is false; drawing never stops
  vehicle,                // the vehicle's THREE.Object3D, placed and rotated as in state()
  reset({ x, y, z, heading, pitch, roll, mass, waves, autopilot }),
                          // every field optional; t = 0, all speeds 0, controls 0. Without y the vehicle starts on the
                          // ground, or at its rest height in deep water. Defaults: x = -55, z = 0, the angles 0,
                          // mass 13 200, waves true, autopilot true
  control({ throttle, steer }),   // -1 to 1 each; used while autopilot is false
  step(dt),               // advances the simulation by dt seconds, for any dt from 0.001 to 60
  state(),                // { t, x, y, z, heading, pitch, roll, vx, vy, vz, mass, submergedVolume (m3), afloat,
                          //   wheelAngle (radians rolled by the road wheels) }
  groundHeight(x, z)
}
- afloat is true when the water carries the vehicle and the tracks do not touch the ground.
- step() also moves the drawn objects, or the next frame does. The result must not depend on how the time is split.
- Autopilot: drives from the near bank to x = 60 on the far side at a careful speed in less than 150 s, then stops there.
  On the page, start the crossing again after a few seconds. Do not restart it inside step().

Picture
- As realistic as possible, like a photograph: physically based materials, an environment map, ACES tone mapping, a sun with
  soft shadows. Olive green paint with dust, mud near the tracks, worn edges and wet sides after the swim.
- Water with moving waves, reflections, a colour that depends on depth and foam at the banks. An object named "wake" in the
  scene (bow wave, foam trail and churned water behind the tracks) that is visible only while it swims and moves.
- A chase camera from the side and slightly above. The vehicle fills 30 to 60 % of the width of the frame, and the camera
  never goes under the water or the ground.
- Keys: W A S D take over from the autopilot, R restarts. A small line of text shows speed, draught and "afloat" / "on tracks".""",
    },
]
