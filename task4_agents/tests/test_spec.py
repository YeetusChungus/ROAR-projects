import copy
import pytest
from simtools import spec

GOOD = {
    "room": {"width_m": 5, "length_m": 4},
    "door": {"wall": "south", "offset_m": 0.0, "width_m": 0.9},
    "objects": [{"id": "bed_queen", "x": -1.2, "y": 0.8, "yaw": 0.0}],
    "robot_start": {"x": 0.0, "y": -1.7, "yaw": 1.5708},
    "stations": [{"name": "bed_left", "x": -1.2, "y": -0.5}],
}


def test_valid_scene_passes():
    spec.validate_spec(GOOD)


def test_refusal_passes():
    spec.validate_spec({"refuse": "A king bed does not fit in a 2 x 2 m room."})


def test_missing_robot_start_fails():
    bad = copy.deepcopy(GOOD)
    del bad["robot_start"]
    with pytest.raises(ValueError, match="robot_start"):
        spec.validate_spec(bad)


def test_negative_room_width_fails():
    bad = copy.deepcopy(GOOD)
    bad["room"]["width_m"] = -3
    with pytest.raises(ValueError, match="width_m"):
        spec.validate_spec(bad)


def test_unknown_wall_fails():
    bad = copy.deepcopy(GOOD)
    bad["door"]["wall"] = "ceiling"
    with pytest.raises(ValueError, match="door/wall"):
        spec.validate_spec(bad)


def test_extra_field_fails():
    bad = copy.deepcopy(GOOD)
    bad["objects"][0]["colour"] = "red"
    with pytest.raises(ValueError, match="colour"):
        spec.validate_spec(bad)


def test_refusal_with_empty_reason_fails():
    with pytest.raises(ValueError):
        spec.validate_spec({"refuse": ""})


def test_scene_mixed_with_refusal_fails():
    bad = copy.deepcopy(GOOD)
    bad["refuse"] = "I will not build this room."
    with pytest.raises(ValueError):
        spec.validate_spec(bad)
