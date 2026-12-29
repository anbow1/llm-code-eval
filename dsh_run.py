#!/usr/bin/env python3
"""Runs DeepSeek Harness (dsh) on a task folder made with make_game_kit.py --harness dsh, with the model of a local server.

    ./run_dsh.sh         in the task folder: works in this terminal, shows every step and stops at the time limit
    ./run_dsh.sh web     the same settings in the browser version
    ./run_dsh.sh app     the same settings in the desktop app (Linux: DSH_APP, or the newest ~/AppImages/deepseek-harness*.AppImage)
                         web and app: send the sentence yourself and stop after the time limit; the tokens are counted at the end

The server must speak the OpenAI API with tools and pictures (basalt, llama-server, ...). Settings: DSH_URL (default
http://127.0.0.1:8080), DSH_CONTEXT (131072) and DSH_OUTPUT (32768, thinking included), DSH_DIR (where dsh is installed).
dsh needs Node 24: both are installed once from npm into DSH_DIR; the Node of the system stays as it is.
"""
import collections
import json
import os
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = "0.4.0-rc.1"
PROMPT = "Read AGENTS.md and TASK.md, then do the task in TASK.md."


def install():
    where = Path(os.environ.get("DSH_DIR") or f"~/.local/share/dsh-{VERSION}").expanduser()
    bins = where / "node_modules" / ".bin"
    if not (bins / "dsh").exists() or not (bins / "node").exists():
        print(f"Installing dsh {VERSION} and Node 24 into {where} (once, about a minute) ...")
        where.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["npm", "install", "--no-audit", "--no-fund", "--loglevel=error", "--prefix", str(where), "node@24", f"@deepseek-ai/dsh@{VERSION}"])
        if r.returncode:
            sys.exit("npm could not install it")
    return bins


def short(x, n=170):
    s = " ".join(str(x).split())
    return s if len(s) <= n else s[:n] + " ..."


def show(e, minute):
    kind, at = e.get("type"), f"[{minute:5.1f}]"
    if kind == "thinking":
        print(f"\033[2m{at} thinks: {short(e.get('text'), 300)}\033[0m")
    elif kind == "text":
        print(f"{at} {e.get('text')}")
    elif kind == "tool_call":
        i = e.get("input") or {}
        print(f"\033[36m{at} {e.get('tool')}: {short(i.get('command') or i.get('path') or i.get('file_path') or i.get('pattern') or json.dumps(i))}\033[0m")
    elif kind == "tool_result":
        t = str(e.get("result") or "").strip().splitlines()
        bad = e.get("status") != "completed"
        print(f"\033[{31 if bad else 32}m{at}   {'ERROR ' if bad else ''}{short(t[0]) if t else 'done'}" + (f" ... {short(t[-1])}" if len(t) > 1 else "") + "\033[0m")
    sys.stdout.flush()


def summary(events, kit):
    """The same figures as analyze_agent.py, from the events with the second at which each one arrived."""
    model = tools = 0.0
    chars, calls, tokens, last = collections.Counter(), collections.Counter(), 0, 0.0
    for e in events:
        kind, t = e.get("type"), e["t"]
        if kind == "tool_result":
            tools += t - last
        elif kind in ("thinking", "text", "tool_call") or e.get("phase") == "step_end":
            model += t - last
        last = t
        if kind in ("thinking", "text"):
            chars[kind] += len(e.get("text") or "")
        elif kind == "tool_call":
            chars["code"] += len(json.dumps(e.get("input"), ensure_ascii=False))
            calls[e.get("tool")] += 1
        elif e.get("phase") == "step_end":
            tokens += (e.get("usage") or {}).get("outputTokens") or 0
    allc = sum(chars.values()) or 1
    print(f"\ntotal {last / 60:.1f} min: model {model / 60:.1f} min, tools {tools / 60:.1f} min")
    print(f"output tokens {tokens}, {tokens / model if model else 0:.0f} tok/s while the model works (with prompt reading)")
    for k in ("thinking", "code", "text"):
        print(f"  {k:9} {100 * chars[k] / allc:3.0f}%  ~{tokens * chars[k] / allc:,.0f} tokens")
    print("  tool calls:", ", ".join(f"{k} {v}" for k, v in calls.most_common()))
    f = kit / ".check" / "usage.json"
    if tokens and f.exists() and json.loads(f.read_text())["tokens"] > tokens:  # started once more after the real run
        print(f"  (an earlier run in this folder used more tokens: --grade keeps its count, {json.loads(f.read_text())['tokens']})")
    elif tokens:
        f.write_text(json.dumps({"tokens": tokens, "reasoning_tokens": round(tokens * chars["thinking"] / allc)}))


UNPACK = """const z=require("zlib"),b=require("fs").readFileSync(process.argv[1]),m=Buffer.from([0x28,0xb5,0x2f,0xfd]);
let a=0;while(a<b.length){let e=b.indexOf(m,a+4);for(;;){try{process.stdout.write(z.zstdDecompressSync(b.subarray(a,e<0?b.length:e)));break}
catch(x){if(e<0)break;e=b.indexOf(m,e+4)}}if(e<0)break;a=e}"""  # a session file is a row of zstd frames


def session_events(home, bins):
    """The longest session that dsh stored in this home, as the events that summary() reads."""
    best = []
    for f in home.glob("sessions/**/session.*.jsonl*"):
        text = subprocess.run([str(bins / "node"), "-e", UNPACK, str(f)], capture_output=True).stdout.decode("utf-8", "replace") if f.suffix == ".zstd" else f.read_text(encoding="utf-8")
        out, t0 = [], None
        for line in text.splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            kind, d = e.get("type"), e.get("data") or {}
            if kind == "turn/start" and t0 is None:
                t0 = e["time"]
            if t0 is None or kind not in ("step/start", "assistant/message", "tool/result"):
                continue
            t = (e["time"] - t0) / 1000
            if kind == "assistant/message":
                m = d.get("message") or {}
                for b in m.get("content") or []:
                    if b.get("type") in ("reasoning", "text"):
                        out.append({"type": "thinking" if b["type"] == "reasoning" else "text", "text": b.get("text"), "t": t})
                    elif b.get("type") == "tool-call":
                        out.append({"type": "tool_call", "tool": b.get("name"), "input": b.get("arguments"), "t": t})
                out.append({"phase": "step_end", "usage": d.get("usage") or m.get("usage"), "t": t})
            else:
                out.append({"type": "tool_result" if kind == "tool/result" else "status", "t": t})
        best = max(best, out, key=len)
    return best


def desktop(env, home, patches, kit):
    """The command of the desktop app. It takes no --patch, so the settings go into the patch of its own, separate home folder."""
    given = os.environ.get("DSH_APP")
    found = [Path(given).expanduser()] if given else sorted(Path("~/AppImages").expanduser().glob("deepseek-harness*.AppImage"), key=lambda f: f.stat().st_mtime)
    if not found or not found[-1].is_file():
        sys.exit("No desktop app: set DSH_APP to its AppImage")
    if subprocess.run(["pgrep", "-f", "deepseek-harness.*AppImage|/dsh-desktop"], capture_output=True).returncode == 0:
        sys.exit("DeepSeek Harness is already open: end it first (menu Application, Exit; closing the window only hides it)")
    text = (patches / "dsh.patch.yml").read_text(encoding="utf-8") + (patches / "web.patch.yml").read_text(encoding="utf-8")
    for a, b in (("!!js process.env.DSH_LOCAL_URL + '/v1'", json.dumps(env["DSH_LOCAL_URL"] + "/v1")), ("!!js process.env.DSH_LOCAL_MODEL", json.dumps(env["DSH_LOCAL_MODEL"])),
                 ("!!js Number(process.env.DSH_LOCAL_CONTEXT)", env["DSH_LOCAL_CONTEXT"]), ("!!js Number(process.env.DSH_LOCAL_OUTPUT)", env["DSH_LOCAL_OUTPUT"])):
        text = text.replace(a, b)
    home.mkdir(parents=True, exist_ok=True)
    (home / "cordis.patch.yml").write_text(text, encoding="utf-8")
    if not os.access(found[-1], os.X_OK):
        sys.exit(f"Make it executable first: chmod +x {found[-1]}")
    return [str(found[-1])]


def main():
    kit = Path(sys.argv[1]).resolve()
    mode = next((m for m in ("web", "app") if m in sys.argv[2:]), "")
    (kit / ".check").mkdir(exist_ok=True)
    limit = json.loads((kit / "kit.json").read_text(encoding="utf-8")).get("limit", 60)
    url = (os.environ.get("DSH_URL") or "http://127.0.0.1:8080").rstrip("/")
    try:
        model = json.load(urllib.request.urlopen(url + "/v1/models", timeout=10))["data"][0]["id"]
    except (OSError, ValueError, LookupError) as e:
        sys.exit(f"No model at {url}: start the server first ({e})")
    bins = install()
    context, output = os.environ.get("DSH_CONTEXT") or "131072", os.environ.get("DSH_OUTPUT") or "32768"
    env = {**os.environ, "PATH": f"{bins}{os.pathsep}{os.environ['PATH']}", "DSH_HOME": str(kit / ".check" / "dsh"),
           "DSH_TELEMETRY_DISABLED": "1", "DSH_TELEMETRY_MODE": "DISABLED", "DSH_PERMISSION_MODE": "danger-full-access",
           "DSH_LOCAL_URL": url, "DSH_LOCAL_KEY": os.environ.get("DSH_KEY") or "local", "DSH_LOCAL_MODEL": model,
           "DSH_LOCAL_CONTEXT": context, "DSH_LOCAL_OUTPUT": output}
    patches = HERE / "prompts" / "game" / "dsh"
    print(f"Model {model}, context {context}, output {output}, folder {kit}")
    if mode:
        home = kit / ".check" / f"dsh-{mode}"
        env["DSH_HOME"] = str(home)
        cmd = desktop(env, home, patches, kit) if mode == "app" else [str(bins / "dsh"), "--profile", "web", "--patch", str(patches / "dsh.patch.yml"), "--patch", str(patches / "web.patch.yml")]
        print(f"Choose the workspace {kit}, check that the model is {model} and the permission is Full access, start a session and send:\n\n  {PROMPT}\n\n"
              f"Stop it after {limit} minutes. Then end the program, or press Ctrl+C here: the tokens are counted.")
        try:
            subprocess.run(cmd, cwd=kit, env=env)
        except KeyboardInterrupt:
            time.sleep(3)  # dsh writes the end of its session
        events = session_events(home, bins)
        if events:
            summary(events, kit)
        else:
            print("No session was stored.")
        return 0
    if (kit / ".check" / "dsh.jsonl").exists():  # keep the steps of an earlier run
        old = kit / ".check" / "dsh.jsonl"
        old.rename(old.with_name(time.strftime("dsh-%Y%m%d-%H%M%S.jsonl", time.localtime(old.stat().st_mtime))))
    log, err, t0, events = kit / ".check" / "dsh.jsonl", open(kit / ".check" / "dsh.err", "w"), time.time(), []
    p = subprocess.Popen([str(bins / "dsh"), "--profile", "headless", "--patch", str(patches / "dsh.patch.yml"), "--json", PROMPT],
                         cwd=kit, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err, text=True, encoding="utf-8", errors="replace", start_new_session=True)

    def stop(sig=signal.SIGTERM):
        if p.poll() is None:
            os.killpg(p.pid, sig)

    def late():
        print(f"\nThe time limit of {limit} minutes is over: stopping dsh.")
        stop()
        time.sleep(10)
        stop(signal.SIGKILL)
    timer = threading.Timer(limit * 60 + 30, late)
    timer.daemon = True
    timer.start()
    try:
        with open(log, "w", encoding="utf-8") as f:
            for line in p.stdout:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                e["t"] = round(time.time() - t0, 2)
                events.append(e)
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
                f.flush()
                show(e, e["t"] / 60)
        p.wait()
    except KeyboardInterrupt:
        print("\nStopped by you.")
        stop()
    timer.cancel()
    if p.returncode and p.returncode > 0:
        print(f"dsh ended with code {p.returncode}; the end of .check/dsh.err:\n" + "\n".join((kit / ".check" / "dsh.err").read_text(errors="replace").splitlines()[-15:]))
    summary(events, kit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
