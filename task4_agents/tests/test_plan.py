import pathlib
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
