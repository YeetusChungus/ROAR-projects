import copy
import xml.etree.ElementTree as ET
import pytest
from simtools import compose

GOOD = {
    "room": {"width_m": 5, "length_m": 4},
    "door": {"wall": "south", "offset_m": 0.0, "width_m": 0.9},
    "objects": [
        {"id": "bed_queen", "x": -1.2, "y": 0.8, "yaw": 0.0},
        {"id": "desk", "x": 1.4, "y": -1.2, "yaw": 1.5708},
        {"id": "chair", "x": 0.3, "y": -1.3, "yaw": 3.1416},
    ],
    "robot_start": {"x": 0.0, "y": -1.7, "yaw": 1.5708},
    "stations": [{"name": "bed_left", "x": -1.2, "y": -0.5}],
}


def build(spec, tmp_path):
    return compose.compose_scene(spec, str(tmp_path / "scene.xml"))


def test_writes_valid_xml_with_expected_parts(tmp_path):
    result = build(GOOD, tmp_path)
    root = ET.parse(result["xml_path"]).getroot()
    names = [g.get("name") for g in root.iter("geom") if g.get("name")]
    assert "floor" in names and "robot_marker" in names and "station_0" in names
    assert sum(n.startswith("wall_") for n in names) == 5  # door splits one wall in two
    assert [b.get("name") for b in root.iter("body")] == [
        "bed_queen_0", "desk_1", "chair_2", "robot_start"]
    assert result["warnings"] == [] and result["objects"] == 3


def test_movable_objects_get_a_freejoint_and_static_do_not(tmp_path):
    root = ET.parse(build(GOOD, tmp_path)["xml_path"]).getroot()
    bodies = {b.get("name"): b for b in root.iter("body")}
    assert bodies["chair_2"].find("freejoint") is not None
    assert bodies["bed_queen_0"].find("freejoint") is None


def test_xml_loads_and_steps_in_mujoco(tmp_path):
    mujoco = pytest.importorskip("mujoco")
    model = mujoco.MjModel.from_xml_path(build(GOOD, tmp_path)["xml_path"])
    data = mujoco.MjData(model)
    for _ in range(100):
        mujoco.mj_step(model, data)


def test_refusal_cannot_be_built(tmp_path):
    with pytest.raises(ValueError, match="refused"):
        compose.compose_scene({"refuse": "A king bed does not fit in a 2 x 2 m room."},
                              str(tmp_path / "x.xml"))


def test_object_outside_room_is_rejected(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["room"] = {"width_m": 2, "length_m": 2}
    bad["objects"] = [{"id": "bed_king", "x": 0, "y": 0, "yaw": 0}]
    bad["door"] = {"wall": "south", "offset_m": 0.0, "width_m": 0.9}
    bad["robot_start"] = {"x": 0, "y": -0.9, "yaw": 0}
    bad["stations"] = []
    with pytest.raises(ValueError, match="does not fit"):
        build(bad, tmp_path)


def test_unknown_asset_is_rejected(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["objects"][0]["id"] = "ufo"
    with pytest.raises(ValueError, match="Valid ids"):
        build(bad, tmp_path)


def test_door_wider_than_wall_is_rejected(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["door"] = {"wall": "south", "offset_m": 2.4, "width_m": 0.9}
    with pytest.raises(ValueError, match="door"):
        build(bad, tmp_path)


def test_overlap_is_a_warning_not_an_error(tmp_path):
    over = copy.deepcopy(GOOD)
    over["objects"].append({"id": "chair", "x": 1.4, "y": -1.2, "yaw": 0.0})
    result = build(over, tmp_path)
    assert any("overlaps" in w for w in result["warnings"])
