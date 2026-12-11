"""Code gate: numeric checks on a scene spec BEFORE the builder or verifier model runs.
Uses the spec keys from scene_spec.schema.json (width_m, length_m, offset_m, id, ...)."""
import math

from simtools import core, spec_checks
from simtools.compose import ROBOT_RADIUS_M

DOOR_WORDS = ("door",)
STATION_WORDS = ("reach", "path")
MIN_GAP_M = 0.02
MIN_STATION_DIST_M = 0.5  # a station closer than this to the robot start tests nothing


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


def _door_msg(spec, door, radius):
    """Say exactly what is wrong and which robot_start would pass."""
    room, d = spec["room"], spec["door"]
    W, L, wall, off = room["width_m"], room["length_m"], d["wall"], d["offset_m"]
    x, y = {"south": (off, -L / 2 + 0.5), "north": (off, L / 2 - 0.5),
            "west": (-W / 2 + 0.5, off), "east": (W / 2 - 0.5, off)}[wall]
    return (f'robot start is not inside the doorway: it is {door["depth_from_door_m"]} m from the door wall '
            f'(must be {radius}-{door["max_depth_m"]} m) and {door["lateral_offset_m"]} m sideways from the door centre '
            f'(must be within +-{round(d["width_m"] / 2 - radius, 2)} m). The door is on the {wall} wall at offset {off} m, '
            f'so set robot_start x={round(x, 2)}, y={round(y, 2)}.')


CORRIDOR_WORDS = ("corridor",)
MIN_PATH_M = 0.8  # a corridor must keep at least this much free width past every object


def _corridor_problems(spec):
    """In a corridor every object must leave MIN_PATH_M of free width on at least one side."""
    cs = _to_checker(spec)
    W, L = cs["room"]["width"], cs["room"]["length"]
    across_x = W <= L
    half = (W if across_x else L) / 2
    out = []
    for name, poly in spec_checks.footprints(cs, _sizes(spec)).items():
        v = [p[0] if across_x else p[1] for p in poly]
        lo, hi = min(v), max(v)
        best = max(lo + half, half - hi)
        if best < MIN_PATH_M:
            c = half - (hi - lo) / 2 - 0.02
            axis = "x" if across_x else "y"
            out.append(f"{name} leaves only {round(best * 100)} cm free on its wider side; the path past it must be at least "
                       f"{round(MIN_PATH_M * 100)} cm. Push it against a wall: set {axis} to {round(c, 2)} or {round(-c, 2)}.")
    return out


def gate(request, spec, robot_radius=ROBOT_RADIUS_M):
    """Short report. The robot-at-door rule applies only if the request mentions the door;
    stations are required only if the request asks the robot to reach something."""
    r = request.lower()
    rep = spec_checks.check_spec(
        _to_checker(spec), _sizes(spec), robot_radius, min_gap_m=MIN_GAP_M,
        require_stations=any(w in r for w in STATION_WORDS))
    problems = list(rep["problems"])
    if any(w in r for w in STATION_WORDS):
        rs = spec["robot_start"]
        for s in spec.get("stations", []):
            d = math.hypot(s["x"] - rs["x"], s["y"] - rs["y"])
            if d < MIN_STATION_DIST_M:
                problems.append(f'station {s["name"]} is only {round(d * 100)} cm from the robot start; '
                                f'put it at least {round(MIN_STATION_DIST_M * 100)} cm away so the robot check tests a real path')
    if not any(w in r for w in DOOR_WORDS):
        problems = [p for p in problems if p != "robot start is not inside the doorway"]
    else:
        problems = [_door_msg(spec, rep["robot_door"], robot_radius)
                    if p == "robot start is not inside the doorway" else p for p in problems]
    if any(w in r for w in CORRIDOR_WORDS):
        problems += _corridor_problems(spec)
    return {"pass": not problems, "problems": problems,
            "min_wall_clearance_cm": min(rep["wall_clearance_cm"].values(), default=None),
            "min_gap_cm": min(rep["gaps_cm"].values(), default=None),
            "robot_door": rep["robot_door"]}


def normalize(request, spec):
    """Drop stations the request did not ask for (the planner sometimes invents them)."""
    if not any(w in request.lower() for w in STATION_WORDS):
        spec["stations"] = []
    return spec
