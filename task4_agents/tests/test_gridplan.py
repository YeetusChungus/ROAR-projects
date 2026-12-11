from simtools import gridplan
from simtools.compose import _walls

BOUNDS_CORRIDOR = (-2.0, 2.0, -6.0, 6.0)
R = 0.35


def corridor_boxes(*furniture):
    room = {"width_m": 2, "length_m": 10}
    door = {"wall": "south", "offset_m": 0.0, "width_m": 1.0}
    walls = [(p[0], p[1], h[0], h[1], 0.0) for _, p, h in _walls(room, door, 2.5)]
    return walls + list(furniture)


def reach(boxes, bounds=BOUNDS_CORRIDOR, goal=(0.0, 4.0)):
    results, problems = gridplan.check_reach(boxes, (0.0, -4.4), [("goal", goal)], bounds, R)
    return results[0], problems


def test_empty_corridor_is_reachable():
    r, problems = reach(corridor_boxes())
    assert r["reached"] and not problems
    assert 8.0 < r["path_m"] < 9.5


def test_trolley_turned_sideways_leaves_room_to_pass():
    r, _ = reach(corridor_boxes((0, 0, 0.25, 0.5, 0.0)))  # 0.5 m across, 0.75 m free each side
    assert r["reached"]


def test_trolley_across_corridor_blocks_it():
    r, _ = reach(corridor_boxes((0, 0, 0.5, 0.25, 0.0)))  # 1.0 m across, 0.5 m free each side
    assert not r["reached"] and r["why"] == "no free path"


def test_station_inside_furniture_is_blocked():
    r, _ = reach(corridor_boxes((0, 4.0, 0.5, 0.25, 0.0)))
    assert not r["reached"] and r["why"] == "station is blocked"


def test_robot_start_in_a_wall_is_reported():
    results, problems = gridplan.check_reach(corridor_boxes(), (-0.98, 0.0), [("goal", (0.0, 4.0))],
                                             BOUNDS_CORRIDOR, R)
    assert problems and not results[0]["reached"]


def door_walls(door_width):
    room = {"width_m": 2, "length_m": 10}
    door = {"wall": "south", "offset_m": 0.0, "width_m": door_width}
    return [(p[0], p[1], h[0], h[1], 0.0) for _, p, h in _walls(room, door, 2.5)]


def test_robot_outside_gets_in_through_a_wide_door():
    results, _ = gridplan.check_reach(door_walls(1.0), (0.0, -5.7), [("goal", (0.0, 4.0))], BOUNDS_CORRIDOR, R)
    assert results[0]["reached"]


def test_door_narrower_than_robot_keeps_it_out():
    results, _ = gridplan.check_reach(door_walls(0.6), (0.0, -5.7), [("goal", (0.0, 4.0))], BOUNDS_CORRIDOR, R)
    assert not results[0]["reached"]
