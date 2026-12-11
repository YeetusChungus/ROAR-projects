import copy
import pytest
from simtools import compose

pytest.importorskip("mujoco")
from simtools import robot

# chair kept clear of the doorway so the robot has a way in
ROOM = {
    "room": {"width_m": 5, "length_m": 4},
    "door": {"wall": "south", "offset_m": 0.0, "width_m": 0.9},
    "objects": [
        {"id": "bed_queen", "x": -1.2, "y": 0.8, "yaw": 0.0},
        {"id": "desk", "x": 1.4, "y": -1.2, "yaw": 1.5708},
        {"id": "chair", "x": 1.0, "y": 0.4, "yaw": 0.0},
    ],
    "robot_start": {"x": 0.0, "y": -1.5, "yaw": 1.5708},
    "stations": [{"name": "bed_left", "x": -1.2, "y": -0.5}],
}


def build(spec, tmp_path):
    return compose.compose_scene(spec, str(tmp_path / "scene.xml"))["xml_path"]


def outside(spec):
    spec = copy.deepcopy(spec)
    spec["robot_start"] = {"x": 0.0, "y": -2.6, "yaw": 1.5708}  # just outside the south wall
    return spec


def test_robot_inside_reaches_the_station(tmp_path):
    result = robot.run_robot_check(build(ROOM, tmp_path))
    assert result["pass"] is True, result
    assert result["stations"][0]["path_m"] > 0


def test_robot_outside_gets_in_through_the_door(tmp_path):
    result = robot.run_robot_check(build(outside(ROOM), tmp_path))
    assert result["pass"] is True, result


def test_narrow_door_keeps_the_robot_out(tmp_path):
    bad = outside(ROOM)
    bad["door"]["width_m"] = 0.6
    result = robot.run_robot_check(build(bad, tmp_path))
    assert result["pass"] is False and not result["stations"][0]["reached"]


def test_station_inside_the_bed_is_blocked(tmp_path):
    bad = copy.deepcopy(ROOM)
    bad["stations"] = [{"name": "inside_bed", "x": -1.2, "y": 0.8}]
    result = robot.run_robot_check(build(bad, tmp_path))
    assert result["pass"] is False and result["stations"][0]["why"] == "station is blocked"


def test_missing_file_raises(tmp_path):
    with pytest.raises(ValueError, match="does not load"):
        robot.run_robot_check(str(tmp_path / "nope.xml"))
