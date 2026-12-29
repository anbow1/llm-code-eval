#!/usr/bin/env python3
"""Runs DeepSeek Harness (dsh) on a task folder made with make_game_kit.py --harness dsh, with the model of a local server.

    ./run_dsh.sh         in the task folder: works in this terminal, shows every step and stops at the time limit
    ./run_dsh.sh web     the same settings in the browser version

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
    if tokens:
        (kit / ".check" / "usage.json").write_text(json.dumps({"tokens": tokens, "reasoning_tokens": round(tokens * chars["thinking"] / allc)}))


def main():
    kit = Path(sys.argv[1]).resolve()
    web = "web" in sys.argv[2:]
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
    if web:
        print(f"In the browser: Choose workspace, add {kit}, start a session and send:\n  {PROMPT}\nStop it yourself after {limit} minutes; Ctrl+C here ends dsh.")
        try:
            return subprocess.run([str(bins / "dsh"), "--profile", "web", "--patch", str(patches / "dsh.patch.yml"), "--patch", str(patches / "web.patch.yml")], cwd=kit, env=env).returncode
        except KeyboardInterrupt:
            return 0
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
