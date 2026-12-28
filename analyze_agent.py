#!/usr/bin/env python3
"""Where the time of a Claude Code run went: thinking, code and text, or tools.

    python3 analyze_agent.py bwp-1214-b [more folder names]

Reads the transcripts in ~/.claude/projects whose folder name contains the given text. Tokens per kind are estimated from
the length of the text, scaled to the output tokens the server reported.
"""
import datetime as dt
import glob
import json
import os
import sys


def main():
    root = os.path.expanduser("~/.claude/projects")
    for want in sys.argv[1:] or ["bwp"]:
        for d in sorted(glob.glob(f"{root}/*{want}*")):
            rows = []
            for f in glob.glob(d + "/**/*.jsonl", recursive=True):
                for line in open(f, encoding="utf-8"):
                    try:
                        o = json.loads(line)
                    except ValueError:
                        continue
                    if o.get("type") in ("user", "assistant") and o.get("timestamp") and isinstance(o.get("message"), dict):
                        rows.append((dt.datetime.fromisoformat(o["timestamp"].replace("Z", "+00:00")), o["type"], o["message"]))
            rows.sort(key=lambda r: r[0])
            if not rows:
                continue
            model_s = tool_s = 0.0
            chars, tokens, calls, longest = {"thinking": 0, "code": 0, "text": 0}, {}, {}, []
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
                        longest.append(n)
                    elif b.get("type") == "tool_use":
                        chars["code"] += len(json.dumps(b.get("input"), ensure_ascii=False))
                        calls[b.get("name")] = calls.get(b.get("name"), 0) + 1
                    elif b.get("type") == "text":
                        chars["text"] += len(b.get("text") or "")
            total, allc = sum(tokens.values()), sum(chars.values()) or 1
            span = (rows[-1][0] - rows[0][0]).total_seconds()
            print(f"\n{os.path.basename(d)}")
            print(f"  total {span / 60:.1f} min: model {model_s / 60:.1f} min, tools {tool_s / 60:.1f} min")
            print(f"  output tokens {total}, {total / model_s if model_s else 0:.0f} tok/s while the model works (with prompt reading)")
            for k, n in chars.items():
                print(f"  {k:9} {100 * n / allc:3.0f}%  ~{total * n / allc:,.0f} tokens")
            if longest:
                print(f"  longest thought: {100 * max(longest) / allc:.0f}% of all output; {len(longest)} thoughts")
            print("  tool calls:", ", ".join(f"{k} {v}" for k, v in sorted(calls.items(), key=lambda x: -x[1])))


if __name__ == "__main__":
    main()
