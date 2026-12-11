import pathlib, sys

g = pathlib.Path("simtools/gate.py")
t = g.read_text()
if "MIN_STATION_DIST_M" in t:
    print("already patched: simtools/gate.py")
else:
    pairs = [
        ("from simtools import core, spec_checks\n", "import math\n\nfrom simtools import core, spec_checks\n"),
        ("MIN_GAP_M = 0.02\n", "MIN_GAP_M = 0.02\nMIN_STATION_DIST_M = 0.5  # a station closer than this to the robot start tests nothing\n"),
        ("    problems = list(rep[\"problems\"])\n",
         "    problems = list(rep[\"problems\"])\n"
         "    if any(w in r for w in STATION_WORDS):\n"
         "        rs = spec[\"robot_start\"]\n"
         "        for s in spec.get(\"stations\", []):\n"
         "            d = math.hypot(s[\"x\"] - rs[\"x\"], s[\"y\"] - rs[\"y\"])\n"
         "            if d < MIN_STATION_DIST_M:\n"
         "                problems.append(f'station {s[\"name\"]} is only {round(d * 100)} cm from the robot start; '\n"
         "                                f'put it at least {round(MIN_STATION_DIST_M * 100)} cm away so the robot check tests a real path')\n"),
    ]
    for old, new in pairs:
        if old not in t:
            sys.exit("CANNOT PATCH simtools/gate.py: expected text not found:\n" + old)
        t = t.replace(old, new, 1)
    pathlib.Path("simtools/gate.py.bak").write_text(g.read_text())
    g.write_text(t)
    print("patched: simtools/gate.py")

tp = pathlib.Path("tests/test_gate.py")
tt = tp.read_text()
if "test_station_at_robot_start" in tt:
    print("already patched: tests/test_gate.py")
else:
    tt += '''

def test_station_at_robot_start_fails_when_request_asks_to_reach():
    s = spec([("desk", 1.5, 1.2, 0)], stations=[{"name": "door", "x": 0.0, "y": -1.5}])
    out = gate.gate("a room where the robot can reach the desk", s)
    assert out["pass"] is False
    assert "robot start" in " ".join(out["problems"])
'''
    tp.write_text(tt)
    print("patched: tests/test_gate.py")
print("Done. Now run: python -m pytest -q")
