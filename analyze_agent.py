#!/usr/bin/env python3
"""Where the time of a Claude Code run went: thinking, code and text, or tools.

    python3 analyze_agent.py bwp-1214-b [more folder names]
    python3 analyze_agent.py ~/runs/bradley-loop        a folder of night_loop.py: every round, and the sum

Reads the transcripts in ~/.claude/projects whose folder name contains the given text. Tokens per kind are estimated from
the length of the text, scaled to the output tokens the server reported.
"""
import datetime as dt
import glob
import json
import os
import re
import sys
from pathlib import Path


ROOT = os.path.expanduser("~/.claude/projects")


def stats(d):
    """The figures of the transcripts in one project folder, or None."""
    rows = []
    for f in glob.glob(d + "/**/*.jsonl", recursive=True):
        for line in open(f, encoding="utf-8", errors="replace"):
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if o.get("type") in ("user", "assistant") and o.get("timestamp") and isinstance(o.get("message"), dict):
                rows.append((dt.datetime.fromisoformat(o["timestamp"].replace("Z", "+00:00")), o["type"], o["message"]))
    rows.sort(key=lambda r: r[0])
    if not rows:
        return None
    model_s = tool_s = 0.0
    chars, tokens, calls, longest, thoughts = {"thinking": 0, "code": 0, "text": 0}, {}, {}, 0, 0
    for (t0, _k0, _m0), (t1, kind, msg) in zip(rows, rows[1:]):
        if kind == "assistant":  # the time up to an assistant entry is the model's, up to a user entry the tool's
            model_s += (t1 - t0).total_seconds()
        else:
            tool_s += (t1 - t0).total_seconds()
    for _t, kind, msg in rows:
        if kind != "assistant":
            continue
        mid = msg.get("id") or id(msg)
        tokens[mid] = max(tokens.get(mid, 0), (msg.get("usage") or {}).get("output_tokens") or 0)
        for b in msg.get("content") if isinstance(msg.get("content"), list) else []:
            if b.get("type") == "thinking":
                n = len(b.get("thinking") or "")
                chars["thinking"] += n
                longest, thoughts = max(longest, n), thoughts + 1
            elif b.get("type") == "tool_use":
                chars["code"] += len(json.dumps(b.get("input"), ensure_ascii=False))
                calls[b.get("name")] = calls.get(b.get("name"), 0) + 1
            elif b.get("type") == "text":
                chars["text"] += len(b.get("text") or "")
    total, allc = sum(tokens.values()), sum(chars.values()) or 1
    return {"span": (rows[-1][0] - rows[0][0]).total_seconds(), "model": model_s, "tools": tool_s, "tokens": total,
            "kinds": {k: total * n / allc for k, n in chars.items()}, "longest": 100 * longest / allc, "thoughts": thoughts, "calls": calls}


def show(name, x):
    print(f"\n{name}")
    print(f"  total {x['span'] / 60:.1f} min: model {x['model'] / 60:.1f} min, tools {x['tools'] / 60:.1f} min")
    print(f"  output tokens {x['tokens']}, {x['tokens'] / x['model'] if x['model'] else 0:.0f} tok/s while the model works (with prompt reading)")
    for k, n in x["kinds"].items():
        print(f"  {k:9} {100 * n / (x['tokens'] or 1):3.0f}%  ~{n:,.0f} tokens")
    if x["thoughts"]:
        print((f"  longest thought: {x['longest']:.0f}% of all output; " if "longest" in x else "  ") + f"{x['thoughts']} thoughts")
    print("  tool calls:", ", ".join(f"{k} {v}" for k, v in sorted(x["calls"].items(), key=lambda c: -c[1])))


def loop(out):
    """A folder of night_loop.py: the builder of every round, the sum, and what the reviewer and the judge used."""
    state = json.loads((out / "state.json").read_text(encoding="utf-8"))
    print(f"\n{out.name}: {state['model']}, {state['minutes']:.0f} min, {state['tokens']} output tokens, {sum(r['kept'] for r in state['rounds'])} of {len(state['rounds'])} rounds kept")
    print("\nround  kept  minutes  builder: model  tools  tokens  tok/s  thinking  tool calls   reviewer + judge: tokens")
    acc = {"span": 0.0, "model": 0.0, "tools": 0.0, "tokens": 0, "kinds": {"thinking": 0, "code": 0, "text": 0}, "thoughts": 0, "calls": {}}
    rest = 0
    for r in state["rounds"]:
        x = stats(os.path.join(ROOT, re.sub(r"[^A-Za-z0-9]", "-", str(out / "rounds" / f"{r['n']:02d}"))))
        if not x:
            print(f"{r['n']:5}  {'yes' if r['kept'] else 'no':4}  {r['minutes']:7.0f}  no transcript in {ROOT}")
            continue
        other = max(0, r["tokens"] - x["tokens"])
        rest += other
        print(f"{r['n']:5}  {'yes' if r['kept'] else 'no':4}  {r['minutes']:7.0f}  {x['model'] / 60:14.1f}  {x['tools'] / 60:5.1f}  {x['tokens']:6}  {x['tokens'] / x['model'] if x['model'] else 0:5.0f}  "
              f"{100 * x['kinds']['thinking'] / (x['tokens'] or 1):7.0f}%  {sum(x['calls'].values()):10}  {other:25}")
        for k in ("span", "model", "tools", "tokens", "thoughts"):
            acc[k] += x[k]
        for k in acc["kinds"]:
            acc["kinds"][k] += x["kinds"][k]
        for k, v in x["calls"].items():
            acc["calls"][k] = acc["calls"].get(k, 0) + v
    show("The builder, all rounds together", acc)
    print(f"  reviewer and judge: {rest} tokens; checks, renders, reviews and votes outside the builder: {state['minutes'] - acc['span'] / 60:.0f} min")


def main():
    for want in sys.argv[1:] or ["bwp"]:
        folder = Path(want).expanduser()
        if (folder / "state.json").exists():
            loop(folder.resolve())
            continue
        for d in sorted(glob.glob(f"{ROOT}/*{want}*")):
            x = stats(d)
            if x:
                show(os.path.basename(d), x)


if __name__ == "__main__":
    main()
