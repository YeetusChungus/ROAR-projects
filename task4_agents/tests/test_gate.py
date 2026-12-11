import pytest
from simtools import core, gate

SIZES = {"bed_queen": (1.6, 2.1, 0.5), "desk": (1.2, 0.6, 0.75), "chair": (0.5, 0.5, 0.9)}


@pytest.fixture(autouse=True)
def fake_assets(monkeypatch):
    monkeypatch.setattr(core, "get_asset_info", lambda i: {"size_m": SIZES[i]})


def spec(objects, robot=(0.0, -1.5, 1.5708), stations=None):
    return {"room": {"width_m": 5.0, "length_m": 4.0},
            "door": {"wall": "south", "offset_m": 0.0, "width_m": 0.9},
            "objects": [{"id": a, "x": x, "y": y, "yaw": yw} for a, x, y, yw in objects],
            "robot_start": {"x": robot[0], "y": robot[1], "yaw": robot[2]},
            "stations": stations or []}


def test_good_scene_passes():
    s = spec([("bed_queen", -1.5, 0.5, 0), ("desk", 1.5, 1.2, 0)])
    assert gate.gate("hotel room with a bed and desk, W2 starts at the door", s)["pass"] is True


def test_bed_through_wall_fails():
    s = spec([("bed_queen", 0.0, 1.5, 0)])
    out = gate.gate("a bed", s)
    assert out["pass"] is False and "wall" in out["problems"][0]


def test_robot_start_only_checked_when_request_mentions_door():
    s = spec([("desk", 1.5, 1.2, 0)], robot=(0.0, 0.5, 0.0))
    assert gate.gate("a room with a desk", s)["pass"] is True
    assert gate.gate("a room with a desk, the W2 starts at the door", s)["pass"] is False


def test_stations_required_when_request_asks_to_reach():
    s = spec([("desk", 1.5, 1.2, 0)])
    assert gate.gate("a room where the robot can reach the desk", s)["pass"] is False
    s2 = spec([("desk", 1.5, 1.2, 0)], stations=[{"name": "desk", "x": 0.0, "y": 0.0}])
    assert gate.gate("a room where the robot can reach the desk", s2)["pass"] is True


def test_station_at_robot_start_fails_when_request_asks_to_reach():
    s = spec([("desk", 1.5, 1.2, 0)], stations=[{"name": "door", "x": 0.0, "y": -1.5}])
    out = gate.gate("a room where the robot can reach the desk", s)
    assert out["pass"] is False
    assert "robot start" in " ".join(out["problems"])


def test_normalize_drops_unrequested_stations():
    from simtools import gate
    spec = {"stations": [{"name": "x", "x": 0, "y": 0}]}
    assert gate.normalize("a small room with a bed", spec)["stations"] == []


def test_normalize_keeps_stations_when_reach_is_asked():
    from simtools import gate
    spec = {"stations": [{"name": "x", "x": 0, "y": 0}]}
    assert len(gate.normalize("a room where a robot can reach the bed", spec)["stations"]) == 1


def test_door_message_gives_exact_robot_start():
    from simtools import gate
    spec = {"room": {"width_m": 5, "length_m": 4},
            "door": {"wall": "south", "offset_m": 0.0, "width_m": 0.9},
            "objects": [{"id": "bed_queen", "x": -1.6, "y": 0.0, "yaw": 0.0}],
            "robot_start": {"x": 1.5, "y": -1.5, "yaw": 1.5708}, "stations": []}
    rep = gate.gate("the robot starts at the door", spec)
    assert not rep["pass"]
    assert any("set robot_start x=0.0, y=-1.5" in p for p in rep["problems"])


def test_corridor_needs_free_path_past_object(monkeypatch):
    monkeypatch.setattr(core, "get_asset_info", lambda i: {"size_m": (1.0, 0.5, 1.0)})

    def sp(x):
        return {"room": {"width_m": 2.0, "length_m": 10.0},
                "door": {"wall": "south", "offset_m": 0.0, "width_m": 0.9},
                "objects": [{"id": "trolley", "x": x, "y": 1.5, "yaw": 0.0}],
                "robot_start": {"x": 0.0, "y": -4.0, "yaw": 1.5708}, "stations": []}
    bad = gate.gate("hotel corridor with a housekeeping trolley", sp(0.0))
    assert not bad["pass"] and "free" in " ".join(bad["problems"])
    assert gate.gate("hotel corridor with a housekeeping trolley", sp(0.48))["pass"]
