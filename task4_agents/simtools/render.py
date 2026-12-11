"""render_preview: top-down and angled PNGs of a scene XML (headless, needs MUJOCO_GL=osmesa)."""
import pathlib
import mujoco
import numpy as np
from PIL import Image
from simtools.validate import _load
from simtools.plan import write_plan


def _camera(extent, view):
    cam = mujoco.MjvCamera()
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    cam.lookat[:] = [0.0, 0.0, 0.0]
    cam.azimuth = 90
    if view == "top":
        cam.distance, cam.elevation = 1.45 * extent, -90
    else:
        cam.distance, cam.elevation = 1.6 * extent, -50
    return cam


def render_preview(xml_path: str, width: int = 640, height: int = 480) -> dict:
    """Write <scene>_top.png and <scene>_angled.png next to the XML. Returns their paths."""
    model = _load(xml_path)
    floor = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
    if floor < 0:
        raise ValueError("scene has no floor geom, cannot frame the camera")
    extent = 2 * float(max(model.geom_size[floor][:2]))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)

    xml = pathlib.Path(xml_path)
    out = {}
    renderer = mujoco.Renderer(model, height=height, width=width)
    try:
        for view in ("top", "angled"):
            if view == "angled":  # see through the walls so the room is visible
                for g in range(model.ngeom):
                    name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, g)
                    if name and name.startswith("wall_"):
                        model.geom_rgba[g, 3] = 0.25
            renderer.update_scene(data, camera=_camera(extent, view))
            path = xml.with_name(f"{xml.stem}_{view}.png")
            Image.fromarray(renderer.render()).save(path)
            out[view] = str(path)
    finally:
        renderer.close()
    out["plan"] = write_plan(model, data, xml_path)
    return out
