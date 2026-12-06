#!/usr/bin/env python3
import json, re, sys
from pathlib import Path

def parse_log(log_path: Path):
    text = log_path.read_text(errors="ignore")
    steps = re.findall(r"step:(\S+)\s+smpl:(\S+).*?loss:([\d.]+).*?step_s:([\d.]+)\s+smp/s:([\d.]+)\s+mem_gb:([\d.]+)", text)
    if not steps:
        print(f"No training step metrics found in {log_path}")
        return
    last = steps[-1]
    peak_vram = max(float(s[5]) for s in steps)
    print(f"### Log Summary: `{log_path.name}`")
    print(f"- **Last Step / Samples:** `{last[0]}` (`{last[1]}` samples)")
    print(f"- **Final Loss:** `{last[2]}`")
    print(f"- **Throughput:** `{last[3]} s/step` (`{last[4]} samples/s`)")
    print(f"- **Peak VRAM:** `{peak_vram:.2f} GB`\n")

def parse_eval(eval_path: Path):
    data = json.loads(eval_path.read_text())
    overall = data.get("overall", {})
    print(f"### Eval Summary: `{eval_path}`")
    for k, v in overall.items():
        print(f"- **{k}:** `{v}`")

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.suffix == ".json":
            parse_eval(p)
        elif p.exists():
            parse_log(p)
