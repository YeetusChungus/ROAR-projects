"""Build RESULTS.md from the newest final/runs_*.tsv (columns: run no., prompt id, trace file)."""
import glob, pathlib, re, subprocess, sys, datetime

root = pathlib.Path(__file__).resolve().parent
logs = sorted(glob.glob(str(root / "final" / "runs_*.tsv")))
if not logs:
    sys.exit("no final/runs_*.tsv found")
rows = [l.rstrip("\n").split("\t") for l in open(logs[-1]) if l.strip()]


def cell(md, label):
    m = re.search(r"^\|\s*" + label + r"[^|]*\|\s*(.*?)\s*\|\s*$", md, re.M)
    return m.group(1).replace("*", "") if m else "?"


def run(script, trace):
    return subprocess.run([sys.executable, str(root / script), str(trace)],
                          capture_output=True, text=True, cwd=root).stdout


res = []
for n, pid, trace in rows:
    t = root / trace
    out = run("report.py", t).strip().splitlines()
    mdp = pathlib.Path(out[-1]) if out else None
    md = mdp.read_text() if mdp and mdp.exists() else ""
    lr = run("scripts/last_run.py", t)
    reason = ""
    m = re.search(r"^reason: (.*)$", lr, re.M)
    if m:
        reason = m.group(1)
    probs = re.findall(r"^problem: (.*)$", lr, re.M)
    if probs:
        reason += (" - " if reason else "") + "; ".join(probs[:2])
    outcome = cell(md, "Outcome")
    ok = outcome == "pass" or (pid == "9" and outcome.startswith("refus"))
    res.append(dict(n=n, pid=pid, outcome=outcome, ok=ok, repairs=cell(md, "Repair rounds"),
                    calls=cell(md, "Model calls"), turns=sum(int(x) for x in re.findall(r"(\d+) turns", md)),
                    secs=cell(md, "Total time"), tokens=cell(md, "Tokens"), cost=cell(md, "Cost"),
                    reason=reason.replace("|", "/"), trace=pathlib.Path(trace).name))

L = ["# Task 4 results", "",
     f"Built {datetime.datetime.now():%a %d %b %Y %H:%M} from {pathlib.Path(logs[-1]).name}.", "",
     "| Run | Prompt | Outcome | Repairs | Calls | Turns | Time | Tokens in / out | Cost | Main failure reason | Trace |",
     "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in res:
    L.append(f"| {r['n']} | {r['pid']} | {r['outcome']} | {r['repairs']} | {r['calls']} | {r['turns']} | "
             f"{r['secs']} | {r['tokens']} | {r['cost']} | {r['reason'] or '-'} | {r['trace']} |")
L += ["", "## Passes per prompt", "", "| Prompt | Runs | Passed |", "|---|---|---|"]
for pid in sorted({r["pid"] for r in res}, key=int):
    rs = [r for r in res if r["pid"] == pid]
    L.append(f"| {pid} | {len(rs)} | {sum(r['ok'] for r in rs)} / {len(rs)} |")
L += ["", "## Notes", "",
      "- Official runs were done on Fri 11 Dec in the daytime, not Thu 10 Dec after 18:00.",
      "- Prompt 2 was given the full room description plus the under-desk sentence (each run starts fresh).",
      "- For prompt 9, a clear refusal counts as a pass.",
      "- Cost is the figure Claude Code reports (an estimate on a Pro plan).", ""]
extra = root / "final" / "notes_extra.md"
if extra.exists():
    L += ["", extra.read_text()]
(root / "RESULTS.md").write_text("\n".join(L))
print("\n".join(L))
