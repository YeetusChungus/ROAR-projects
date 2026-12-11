import pathlib, shutil, sys
ROOT = pathlib.Path(".")
assert (ROOT / "orchestrator.py").exists() and (ROOT / "simtools").is_dir(), "run this in ~/sprint_dec26/task4_agents"

NEW_FILES = {
    'simtools/gate.py': r'''"""Code gate: numeric checks on a scene spec BEFORE the builder or verifier model runs.
Uses the spec keys from scene_spec.schema.json (width_m, length_m, offset_m, id, ...)."""
from simtools import core, spec_checks
from simtools.compose import ROBOT_RADIUS_M

DOOR_WORDS = ("door",)
STATION_WORDS = ("reach", "path")
MIN_GAP_M = 0.02


def _sizes(spec):
    return {o["id"]: tuple(core.get_asset_info(o["id"])["size_m"][:2]) for o in spec["objects"]}


def _to_checker(spec):
    room, door = spec["room"], spec["door"]
    return {"room": {"width": room["width_m"], "length": room["length_m"]},
            "door": {"wall": door["wall"], "offset": door["offset_m"], "width": door["width_m"]},
            "objects": [{"asset_id": o["id"], "x": o["x"], "y": o["y"], "yaw": o["yaw"]}
                        for o in spec["objects"]],
            "robot_start": spec["robot_start"],
            "stations": spec.get("stations", [])}


def gate(request, spec, robot_radius=ROBOT_RADIUS_M):
    """Short report. The robot-at-door rule applies only if the request mentions the door;
    stations are required only if the request asks the robot to reach something."""
    r = request.lower()
    rep = spec_checks.check_spec(
        _to_checker(spec), _sizes(spec), robot_radius, min_gap_m=MIN_GAP_M,
        require_stations=any(w in r for w in STATION_WORDS))
    problems = list(rep["problems"])
    if not any(w in r for w in DOOR_WORDS):
        problems = [p for p in problems if p != "robot start is not inside the doorway"]
    return {"pass": not problems, "problems": problems,
            "min_wall_clearance_cm": min(rep["wall_clearance_cm"].values(), default=None),
            "min_gap_cm": min(rep["gaps_cm"].values(), default=None),
            "robot_door": rep["robot_door"]}
''',
    'simtools/plan.py': r'''"""Exact-scale, labelled top-down plan of a scene. No perspective, so sizes and gaps are true.
draw_plan() is pure drawing (testable without MuJoCo); write_plan() reads shapes from a model."""
import math
import pathlib
from PIL import Image, ImageDraw

PX_PER_M = 120
MARGIN_M = 0.6


def _poly(cx, cy, hx, hy, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(cx + dx * c - dy * s, cy + dx * s + dy * c)
            for dx, dy in [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]]


def draw_plan(shapes, half_w, half_l, path):
    """shapes: dicts with kind in {box, circle}, x, y, yaw, size, colour, label, role."""
    W = int((2 * half_w + 2 * MARGIN_M) * PX_PER_M)
    H = int((2 * half_l + 2 * MARGIN_M) * PX_PER_M)
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    def px(x, y):
        return (W / 2 + x * PX_PER_M, H / 2 - y * PX_PER_M)

    d.rectangle([px(-half_w, half_l), px(half_w, -half_l)], fill=(238, 238, 230))
    k = math.ceil(-half_w)
    while k <= half_w:                         # 1 m grid
        d.line([px(k, -half_l), px(k, half_l)], fill=(214, 214, 206))
        k += 1
    k = math.ceil(-half_l)
    while k <= half_l:
        d.line([px(-half_w, k), px(half_w, k)], fill=(214, 214, 206))
        k += 1
    for s in shapes:
        if s["kind"] == "box":
            hx, hy = s["size"]
            pts = [px(*p) for p in _poly(s["x"], s["y"], hx, hy, s["yaw"])]
            d.polygon(pts, fill=s["colour"], outline=(30, 30, 30))
            if s["role"] == "object":
                cx, cy = px(s["x"], s["y"])
                d.text((cx, cy - 7), s["label"], fill=(0, 0, 0), anchor="mm")
                d.text((cx, cy + 7), f'({s["x"]:.2f}, {s["y"]:.2f})', fill=(0, 0, 0), anchor="mm")
        else:
            r = s["size"][0]
            cx, cy = px(s["x"], s["y"])
            d.ellipse([cx - r * PX_PER_M, cy - r * PX_PER_M, cx + r * PX_PER_M, cy + r * PX_PER_M],
                      fill=s["colour"], outline=(30, 30, 30))
            if s["role"] == "robot":           # heading line
                d.line([(cx, cy), px(s["x"] + r * math.cos(s["yaw"]), s["y"] + r * math.sin(s["yaw"]))],
                       fill=(255, 255, 255), width=3)
            d.text((cx, cy), s["label"], fill=(0, 0, 0), anchor="mm")
    d.text((6, 4), f"plan {2 * half_w:g} x {2 * half_l:g} m, grid 1 m, x right, y up", fill=(0, 0, 0))
    img.save(path)
    return str(path)


def write_plan(model, data, xml_path):
    import mujoco
    shapes = []
    floor = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
    half_w, half_l = (float(v) for v in model.geom_size[floor][:2])
    for g in range(model.ngeom):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, g) or ""
        if name in ("floor", "robot_front"):
            continue
        R = data.geom_xmat[g].reshape(3, 3)
        base = {"x": float(data.geom_xpos[g][0]), "y": float(data.geom_xpos[g][1]),
                "yaw": math.atan2(R[1, 0], R[0, 0]),
                "size": (float(model.geom_size[g][0]), float(model.geom_size[g][1]))}
        rgb = tuple(int(255 * float(c)) for c in model.geom_rgba[g][:3])
        if name.startswith("station_"):
            shapes.append({**base, "kind": "circle", "colour": (90, 200, 120), "label": name,
                           "role": "station"})
        elif name == "robot_marker":
            shapes.append({**base, "kind": "circle", "colour": (90, 120, 230), "label": "robot",
                           "role": "robot"})
        elif model.geom_type[g] == mujoco.mjtGeom.mjGEOM_BOX:
            body = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, int(model.geom_bodyid[g]))
            wall = name.startswith("wall_")
            shapes.append({**base, "kind": "box", "colour": (70, 70, 70) if wall else rgb,
                           "label": body or name, "role": "wall" if wall else "object"})
    xml = pathlib.Path(xml_path)
    return draw_plan(shapes, half_w, half_l, xml.with_name(f"{xml.stem}_plan.png"))
''',
    'tests/test_gate.py': r'''import pytest
from simtools import core, gate

SIZES = {"bed_queen": (1.6, 2.1, 0.5), "desk": (1.2, 0.6, 0.75), "chair": (0.5, 0.5, 0.9)}


@pytest.fixture(autouse=True)
def fake_assets(monkeypatch):
    monkeypatch.setattr(core, "get_asset_info", lambda i: {"size_m": SIZES[i]})


def spec(objects, robot=(0.0, -1.5, 1.5708), stations=None):
    return {"room": {"width_m": 5.0, "length_m": 4.0},
            "door": {"wall": "south", "offset_m": 0.0, "width_m": 0.9},
            "objects": [{"id": a, "x": x, "y": y, "yaw": yw} for a, x, y, yw in objects],
            "robot_start": {"x": robot[0], "y": robot[1], "yaw": robot[2]},
            "stations": stations or []}


def test_good_scene_passes():
    s = spec([("bed_queen", -1.5, 0.5, 0), ("desk", 1.5, 1.2, 0)])
    assert gate.gate("hotel room with a bed and desk, W2 starts at the door", s)["pass"] is True


def test_bed_through_wall_fails():
    s = spec([("bed_queen", 0.0, 1.5, 0)])
    out = gate.gate("a bed", s)
    assert out["pass"] is False and "wall" in out["problems"][0]


def test_robot_start_only_checked_when_request_mentions_door():
    s = spec([("desk", 1.5, 1.2, 0)], robot=(0.0, 0.5, 0.0))
    assert gate.gate("a room with a desk", s)["pass"] is True
    assert gate.gate("a room with a desk, the W2 starts at the door", s)["pass"] is False


def test_stations_required_when_request_asks_to_reach():
    s = spec([("desk", 1.5, 1.2, 0)])
    assert gate.gate("a room where the robot can reach the desk", s)["pass"] is False
    s2 = spec([("desk", 1.5, 1.2, 0)], stations=[{"name": "desk", "x": 0.0, "y": 0.0}])
    assert gate.gate("a room where the robot can reach the desk", s2)["pass"] is True
''',
    'tests/test_plan.py': r'''import pathlib
import pytest
from PIL import Image
from simtools.plan import draw_plan


def test_draw_plan_writes_an_image(tmp_path):
    shapes = [
        {"kind": "box", "x": 0, "y": -2.05, "yaw": 0, "size": (2.5, 0.05), "colour": (70, 70, 70),
         "label": "wall_south_0", "role": "wall"},
        {"kind": "box", "x": -1.0, "y": 0.5, "yaw": 0, "size": (0.8, 1.05), "colour": (150, 120, 200),
         "label": "bed_queen_0", "role": "object"},
        {"kind": "circle", "x": 0, "y": -1.5, "yaw": 1.57, "size": (0.35, 0.35), "colour": (90, 120, 230),
         "label": "robot", "role": "robot"},
    ]
    out = draw_plan(shapes, 2.5, 2.0, tmp_path / "p.png")
    img = Image.open(out)
    assert img.size == (int((5 + 1.2) * 120), int((4 + 1.2) * 120))


def test_write_plan_on_a_real_scene(tmp_path):
    mujoco = pytest.importorskip("mujoco")
    from simtools.plan import write_plan
    xml = tmp_path / "s.xml"
    xml.write_text("""<mujoco><worldbody>
      <geom name="floor" type="plane" size="2.5 2 0.05"/>
      <geom name="wall_south_0" type="box" size="1 0.05 1" pos="-1.5 -2.05 1"/>
      <body name="desk_0" pos="1 1 0.4" euler="0 0 0.5"><geom type="box" size="0.6 0.3 0.4"/></body>
      <body name="robot_start" pos="0 -1.5 0.4"><geom name="robot_marker" type="cylinder" size="0.35 0.4"/>
        <geom name="robot_front" type="box" size="0.1 0.05 0.05" pos="0.35 0 0"/></body>
      <geom name="station_0" type="cylinder" size="0.15 0.005" pos="1 0 0.005"/>
    </worldbody></mujoco>""")
    model = mujoco.MjModel.from_xml_path(str(xml))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    out = write_plan(model, data, xml)
    assert pathlib.Path(out).exists()
''',
}
VERIFIER = r'''You are the verifier. Judge one built scene against the user's request.
You are given the spec, the builder's report, and two PNG paths: a labelled, exact-scale top-down
PLAN (the "plan" path) and an angled view. The report holds numbers computed by tested code:
validate (overlaps, stability, door), robot, and checks (wall clearance, gaps, robot at the door).

TRUST THESE NUMBERS. Never estimate sizes, gaps or wall clearance from the images: the angled view
is perspective and misleads. Use the plan image only to confirm what is where.

Read both images with the Read tool, then check only this:
1. Every object the request names is present, with the right count.
2. validate.pass, robot.pass and checks.pass are all true.
3. The request's own conditions hold, judged from the spec numbers and the plan
   (for example "bed against the left wall" means that wall clearance is about 0 cm).

Fail only for a specific problem you can point to, and name the object and the number.
Do not fail because something cannot be seen in a picture.
Reply with JSON only: {"pass": true or false, "problems": ["short problem", ...],
"fixes": ["specific change to the spec, e.g. move chair to x=0.3", ...]}.
'''

def backup(p):
    b = p.with_name(p.name + ".bak")
    if not b.exists():
        shutil.copy(p, b)


def patch(path, pairs):
    p = ROOT / path
    t = p.read_text()
    if all(new in t for _, new in pairs):
        print("already patched:", path)
        return
    backup(p)
    for old, new in pairs:
        if old not in t:
            sys.exit(f"CANNOT PATCH {path}: expected text not found:\n{old}\nNothing changed in this file.")
        t = t.replace(old, new, 1)
    p.write_text(t)
    print("patched:", path)


for name, text in NEW_FILES.items():
    p = ROOT / name
    if p.exists() and p.read_text() != text:
        backup(p)
    p.write_text(text)
    print("wrote:", name)

vp = ROOT / "prompts/verifier.md"
backup(vp)
vp.write_text(VERIFIER)
print("wrote: prompts/verifier.md")

patch("simtools/render.py", [
    ("from simtools.validate import _load\n",
     "from simtools.validate import _load\nfrom simtools.plan import write_plan\n"),
    ("    finally:\n        renderer.close()\n    return out",
     "    finally:\n        renderer.close()\n    out[\"plan\"] = write_plan(model, data, xml_path)\n    return out"),
])

patch("orchestrator.py", [
    ("from simtools import core, layout\n", "from simtools import core, gate, layout\n"),
    ("{render.get('top')} and {render.get('angled')}",
     "{render.get('plan') or render.get('top')} and {render.get('angled')}"),
    ("        try:\n            report = build(spec, trace)\n            verdict = verify(request, spec, report, trace)\n",
     "        try:\n"
     "            checks = gate.gate(request, spec)   # code checks first; no model runs if they fail\n"
     "            log(trace, \"gate\", checks=checks)\n"
     "            if not checks[\"pass\"]:\n"
     "                report = None\n"
     "                verdict = {\"pass\": False, \"problems\": checks[\"problems\"],\n"
     "                           \"fixes\": [\"change the spec so every object is inside the walls with a gap of at \"\n"
     "                                     \"least 2 cm to its neighbours, the robot start is inside the doorway, \"\n"
     "                                     \"and every station is at least 0.35 m from objects and walls\"]}\n"
     "            else:\n"
     "                report = build(spec, trace)\n"
     "                report[\"checks\"] = checks\n"
     "                verdict = verify(request, spec, report, trace)\n"),
])
print("\nDone. Now run: python -m pytest -q")
