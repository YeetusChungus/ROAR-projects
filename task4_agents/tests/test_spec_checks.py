from simtools.spec_checks import (wall_clearance_cm, pair_gaps_cm, robot_door_check,
                                  station_check, check_spec)

SIZES = {"bed": (1.6, 2.1), "desk": (1.2, 0.6), "chair": (0.5, 0.5)}


def spec(objects, robot=(0.0, -1.5, 1.5708), stations=None):
    return {"room": {"width": 5.0, "length": 4.0},
            "door": {"wall": "south", "offset": 0.0, "width": 0.9},
            "objects": [{"asset_id": a, "x": x, "y": y, "yaw": yw} for a, x, y, yw in objects],
            "robot_start": {"x": robot[0], "y": robot[1], "yaw": robot[2]},
            "stations": stations or []}


def test_good_scene_passes():
    s = spec([("bed", -1.5, 0.5, 0), ("desk", 1.5, 1.2, 0)])
    assert check_spec(s, SIZES)["pass"] is True


def test_object_through_wall_fails():
    s = spec([("bed", 0.0, 1.5, 0)])
    assert wall_clearance_cm(s, SIZES)["bed_0"] < 0
    assert check_spec(s, SIZES)["pass"] is False


def test_same_place_fails():
    s = spec([("desk", 1.0, 1.0, 0), ("desk", 1.0, 1.0, 0)])
    assert list(pair_gaps_cm(s, SIZES).values())[0] < 0
    assert check_spec(s, SIZES)["pass"] is False


def test_tiny_gap_fails_but_wide_gap_passes():
    near = spec([("desk", 0.0, 1.0, 0), ("chair", 0.62, 1.0, 0)])
    far = spec([("desk", 0.0, 1.0, 0), ("chair", 1.0, 1.0, 0)])
    assert check_spec(near, SIZES)["pass"] is False
    assert check_spec(far, SIZES)["pass"] is True


def test_robot_far_from_door_fails():
    s = spec([("desk", 1.5, 1.2, 0)], robot=(0.0, 0.5, 0.0))
    assert robot_door_check(s)["in_doorway"] is False


def test_robot_in_doorway_passes():
    assert robot_door_check(spec([("desk", 1.5, 1.2, 0)]))["in_doorway"] is True


def test_missing_stations_flagged_and_blocked_station_fails():
    s = spec([("desk", 1.5, 1.2, 0)])
    assert check_spec(s, SIZES, require_stations=True)["pass"] is False
    s2 = spec([("desk", 1.5, 1.2, 0)], stations=[{"name": "desk", "x": 1.5, "y": 1.2}])
    assert station_check(s2, SIZES) != []
