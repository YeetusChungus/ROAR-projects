"""validate_scene: load a scene XML, check overlaps, run 2 s of physics, check the door."""
import math
import mujoco
import numpy as np
from simtools import layout
from simtools.compose import ROBOT_RADIUS_M

SIM_SECONDS = 2.0
STABLE_M = 0.01


def _name(model, kind, i):
    return mujoco.mj_id2name(model, kind, i)


def _load(xml_path):
    try:
        return mujoco.MjModel.from_xml_path(str(xml_path))
    except ValueError as e:
        raise ValueError(f"scene does not load: {e}") from e


def _footprint(model, b):
    g = model.body_geomadr[b]
    sx, sy, _ = model.geom_size[g]
    cx, cy, _ = model.body_pos[b]
    qw, qz = model.body_quat[b][0], model.body_quat[b][3]
    return layout.footprint_corners(cx, cy, 2 * sx, 2 * sy, 2 * math.atan2(qz, qw))


def _door_gap(model):
    segments = {}
    for g in range(model.ngeom):
        name = _name(model, mujoco.mjtObj.mjOBJ_GEOM, g)
        if name and name.startswith("wall_"):
            _, side, k = name.split("_")
            segments.setdefault(side, {})[int(k)] = g
    for side, parts in segments.items():
        if len(parts) == 2:
            axis = 0 if side in ("north", "south") else 1
            lo, hi = sorted(parts.values(), key=lambda g: model.geom_pos[g][axis])
            gap = ((model.geom_pos[hi][axis] - model.geom_size[hi][axis])
                   - (model.geom_pos[lo][axis] + model.geom_size[lo][axis]))
            return side, float(gap)
    raise ValueError("scene has no door gap in its walls")


def validate_scene(xml_path: str) -> dict:
    model = _load(xml_path)
    bodies = [(b, _name(model, mujoco.mjtObj.mjOBJ_BODY, b)) for b in range(1, model.nbody)
              if _name(model, mujoco.mjtObj.mjOBJ_BODY, b) != "robot_start"]

    overlaps = []
    feet = [(name, _footprint(model, b)) for b, name in bodies]
    for i in range(len(feet)):
        for j in range(i + 1, len(feet)):
            if layout.rects_overlap(feet[i][1], feet[j][1]):
                overlaps.append(f"{feet[i][0]} overlaps {feet[j][0]}")

    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    start = data.xpos.copy()
    for _ in range(int(SIM_SECONDS / model.opt.timestep)):
        mujoco.mj_step(model, data)
    finite = bool(np.isfinite(data.qpos).all())
    moved = {name: float(np.linalg.norm(data.xpos[b] - start[b])) if finite else float("inf")
             for b, name in bodies}
    unstable = [n for n, m in moved.items() if m > STABLE_M]

    side, gap = _door_gap(model)
    diameter = 2 * ROBOT_RADIUS_M
    door_fits = gap >= diameter - 1e-9

    return {
        "pass": not overlaps and not unstable and door_fits,
        "overlaps": overlaps,
        "stable": not unstable,
        "unstable": unstable,
        "moved_cm": {n: round(m * 100, 2) for n, m in moved.items()},
        "door": {"wall": side, "gap_m": round(gap, 3),
                 "robot_diameter_m": diameter, "fits": door_fits},
    }
