"""run_robot_check: can the robot drive from its start to every station?"""
import math
import mujoco
from simtools import gridplan
from simtools.compose import ROBOT_RADIUS_M
from simtools.validate import _load

MARGIN = 1.0  # map extends this far beyond the floor so the doorway and outside are reachable


def run_robot_check(xml_path: str, robot_radius: float = ROBOT_RADIUS_M) -> dict:
    model = _load(xml_path)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)

    floor = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
    robot = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "robot_start")
    if floor < 0 or robot < 0:
        raise ValueError("scene needs a 'floor' geom and a 'robot_start' body")
    hx, hy = model.geom_size[floor][:2]
    bounds = (-hx - MARGIN, hx + MARGIN, -hy - MARGIN, hy + MARGIN)

    boxes, stations = [], []
    for g in range(model.ngeom):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, g) or ""
        if name.startswith("station_"):
            stations.append((name, (data.geom_xpos[g][0], data.geom_xpos[g][1])))
        elif model.geom_type[g] == mujoco.mjtGeom.mjGEOM_BOX and model.geom_contype[g] != 0:
            R = data.geom_xmat[g].reshape(3, 3)
            boxes.append((data.geom_xpos[g][0], data.geom_xpos[g][1],
                          model.geom_size[g][0], model.geom_size[g][1],
                          math.atan2(R[1, 0], R[0, 0])))

    start = (data.xpos[robot][0], data.xpos[robot][1])
    results, problems = gridplan.check_reach(boxes, start, stations, bounds, robot_radius)
    return {"pass": not problems and all(r["reached"] for r in results),
            "robot_radius_m": robot_radius, "stations": results, "problems": problems}
