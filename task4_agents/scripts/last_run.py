"""Print a short summary of the newest trace (or the one named): python scripts/last_run.py [trace.jsonl]"""
import glob
import json
import os
import sys

t = sys.argv[1] if len(sys.argv) > 1 else max(glob.glob("traces/*.jsonl"), key=os.path.getmtime)
roles, end, gates = [], None, []
for line in open(t):
    try:
        e = json.loads(line)
    except json.JSONDecodeError:
        continue
    if e.get("event") == "role":
        roles.append(e)
    elif e.get("event") == "gate":
        gates.append(e["checks"])
    elif e.get("event") == "end":
        end = e
print("trace:", os.path.basename(t))
if not end:
    print("run did not finish (no end event)")
    sys.exit()
print("outcome:", end.get("outcome"), "| repairs:", end.get("repairs"), "| model calls:", len(roles),
      "| model seconds:", round(sum(float(r.get("seconds") or 0) for r in roles), 1))
if end.get("reason"):
    print("reason:", end["reason"])
for p in end.get("problems") or []:
    print("problem:", p)
for i, g in enumerate(gates, 1):
    print(f"gate {i}:", "pass" if g["pass"] else "FAIL", g["problems"] or "")
spec = end.get("spec") or {}
if spec:
    print("objects:", [(o["id"], o["x"], o["y"]) for o in spec.get("objects", [])])
    print("stations:", [(s["name"], s["x"], s["y"]) for s in spec.get("stations", [])])
    print("robot_start:", spec.get("robot_start"))
robot = (end.get("report") or {}).get("robot")
if robot:
    print("robot check:", "pass" if robot["pass"] else "FAIL",
          [(s["name"], s["reached"], s["path_m"]) for s in robot["stations"]])
