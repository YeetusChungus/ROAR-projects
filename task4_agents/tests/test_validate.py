import copy
import pathlib
import pytest
from simtools import compose

mujoco = pytest.importorskip("mujoco")
from simtools import validate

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
    return compose.compose_scene(spec, str(tmp_path / "scene.xml"))["xml_path"]


def test_good_scene_passes(tmp_path):
    result = validate.validate_scene(build(GOOD, tmp_path))
    assert result["pass"] is True, result
    assert result["door"]["fits"] is True


def test_overlapping_objects_fail(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["objects"].append({"id": "chair", "x": 0.3, "y": -1.3, "yaw": 0.0})
    result = validate.validate_scene(build(bad, tmp_path))
    assert result["overlaps"] and result["pass"] is False


def test_door_narrower_than_robot_fails(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["door"]["width_m"] = 0.6
    result = validate.validate_scene(build(bad, tmp_path))
    assert result["door"]["fits"] is False and result["pass"] is False


def test_object_in_the_air_is_unstable(tmp_path):
    path = build(GOOD, tmp_path)
    p = pathlib.Path(path)
    p.write_text(p.read_text().replace("0.3000 -1.3000 0.4500", "0.3000 -1.3000 1.4500"))
    result = validate.validate_scene(path)
    assert "chair_2" in result["unstable"] and result["pass"] is False


def test_broken_xml_raises(tmp_path):
    bad = tmp_path / "bad.xml"
    bad.write_text("<mujoco><bogus/></mujoco>")
    with pytest.raises(ValueError, match="does not load"):
        validate.validate_scene(str(bad))


def test_missing_file_raises(tmp_path):
    with pytest.raises(ValueError, match="does not load"):
        validate.validate_scene(str(tmp_path / "nope.xml"))
