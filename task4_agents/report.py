"""report.py: turn one trace (traces/*.jsonl) into a readable Markdown page.

Usage:  python report.py traces/<run>.jsonl      -> writes reports/<run>.md and prints its path
        python report.py                         -> uses the newest trace
Raw Claude Code lines come BEFORE the 'role' event of the call they belong to, so they are grouped
by that event. Tool calls are paired with their results; images come from the verdict's render paths.
"""
import datetime as dt
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
SHORT = 300


def short(x, n=SHORT):
    s = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "..."


def tokens(usage):
    usage = usage or {}
    tin = sum(int(usage.get(k) or 0) for k in
              ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return tin, int(usage.get("output_tokens") or 0)


def tool_steps(raw):
    """Pair each tool call with its result, from raw stream-json lines."""
    calls, order = {}, []
    for e in raw:
        msg = e.get("message") if isinstance(e, dict) else None
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use":
                calls[b["id"]] = {"tool": str(b.get("name", "")).replace("mcp__simtools__", ""),
                                  "input": b.get("input"), "output": ""}
                order.append(b["id"])
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in calls:
                out = b.get("content")
                if isinstance(out, list):
                    out = " ".join(x.get("text", "") for x in out if isinstance(x, dict))
                calls[b["tool_use_id"]]["output"] = out
    return [calls[i] for i in order]


def load(path):
    events = []
    for line in pathlib.Path(path).read_text().splitlines():
        if line.strip():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return events


def parse(path):
    steps, raw, start, end = [], [], None, None
    for e in load(path):
        kind = e.get("event")
        if kind is None:
            raw.append(e)
        elif kind == "start":
            start = e
        elif kind == "end":
            end = e
        elif kind == "role":
            reply = next((r.get("result") for r in reversed(raw) if r.get("type") == "result"), "")
            steps.append({**e, "tools": tool_steps(raw), "reply": reply or ""})
            raw = []
        else:
            steps.append(e)
    return start, steps, end


def _seconds(start, end):
    try:
        a = dt.datetime.fromisoformat(start["time"])
        b = dt.datetime.fromisoformat(end["time"])
        return round((b - a).total_seconds(), 1)
    except (TypeError, KeyError, ValueError):
        return None


def render_md(path, out_dir=REPORTS):
    start, steps, end = parse(path)
    out_dir = pathlib.Path(out_dir)
    roles = [s for s in steps if s["event"] == "role"]
    tin = sum(tokens(s.get("usage"))[0] for s in roles)
    tout = sum(tokens(s.get("usage"))[1] for s in roles)
    cost = sum(float(s.get("cost_usd") or 0) for s in roles)
    models = sorted({f'{s["role"]}={s["model"]}' for s in roles})
    L = [f"# Run report: {pathlib.Path(path).stem}", ""]
    if start:
        L += [f'**Request:** {start.get("request", "")}', ""]
    outcome = (end or {}).get("outcome", "unfinished")
    L += ["| | |", "|---|---|",
          f"| Outcome | **{outcome}** |",
          f'| Repair rounds | {(end or {}).get("repairs", "-")} |',
          f"| Total time | {_seconds(start, end)} s |",
          f"| Model calls | {len(roles)} |",
          f"| Tokens in / out | {tin} / {tout} |",
          f"| Cost (as reported by Claude Code) | ${cost:.4f} |",
          f'| Models | {", ".join(models)} |', ""]
    if end and end.get("reason"):
        L += [f'**Reason:** {end["reason"]}', ""]
    L += ["## Step by step", ""]
    for n, s in enumerate(steps, 1):
        ev = s["event"]
        t = str(s.get("time", ""))[11:19]
        if ev == "role":
            i, o = tokens(s.get("usage"))
            L += [f'### {n}. {s["role"].capitalize()} ({s["model"]}) - {t}',
                  f'{s.get("seconds")} s, {s.get("turns")} turns, tokens in/out {i}/{o}, '
                  f'${float(s.get("cost_usd") or 0):.4f}', ""]
            for c in s["tools"]:
                L.append(f'- `{c["tool"]}` input: {short(c["input"], 200)}  \n  output: {short(c["output"], 200)}')
            if s["tools"]:
                L.append("")
            if s["reply"]:
                L += [f'Reply: {short(s["reply"])}', ""]
        elif ev == "gate":
            c = s.get("checks", {})
            L += [f'### {n}. Code gate - {"PASS" if c.get("pass") else "FAIL"} - {t}',
                  f'min wall clearance {c.get("min_wall_clearance_cm")} cm, min gap {c.get("min_gap_cm")} cm, '
                  f'robot at door: {c.get("robot_door")}', ""]
            L += [f"- {p}" for p in c.get("problems", [])] + ([""] if c.get("problems") else [])
        elif ev == "spec_rejected":
            L += [f'### {n}. Spec rejected (attempt {s.get("attempt")}) - {t}', short(s.get("reason", "")), ""]
        elif ev == "verdict":
            v = s.get("verdict", {})
            L += [f'### {n}. Verdict - {"PASS" if v.get("pass") else "FAIL"} - {t}']
            L += [f"- problem: {p}" for p in v.get("problems", [])]
            L += [f"- fix: {f}" for f in v.get("fixes", [])] + [""]
            render = ((s.get("report") or {}).get("render")) or {}
            for key in ("plan", "angled"):
                if render.get(key):
                    L.append(f"![{key}]({os.path.relpath(render[key], out_dir).replace(os.sep, '/')})")
            L.append("")
        else:
            L += [f"### {n}. {ev} - {t}", short(s), ""]
    return "\n".join(L)


def main(argv):
    if len(argv) > 1:
        trace = pathlib.Path(argv[1])
    else:
        found = sorted((ROOT / "traces").glob("*.jsonl"))
        if not found:
            sys.exit("no traces found in traces/")
        trace = found[-1]
    REPORTS.mkdir(exist_ok=True)
    out = REPORTS / f"{trace.stem}.md"
    out.write_text(render_md(trace, REPORTS))
    print(out)


if __name__ == "__main__":
    main(sys.argv)
