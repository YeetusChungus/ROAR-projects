import pytest
from simtools import layout


def spec(width, length, *objects):
    return {"room": {"width_m": width, "length_m": length}, "objects": list(objects)}


def obj(asset, x, y, yaw=0.0):
    return {"id": asset, "x": x, "y": y, "yaw": yaw}


def test_valid_layout_has_no_problems():
    s = spec(5, 4, obj("bed_queen", -1.2, 0.8), obj("desk", 1.4, -1.2, 1.5708),
             obj("chair", 0.3, -1.3, 3.1416), obj("wardrobe", 1.9, 1.6))
    assert layout.check_layout(s) == []


def test_touching_objects_are_fine():
    s = spec(5, 4, obj("desk", 0, 0), obj("desk", 1.2, 0))
    assert layout.check_layout(s) == []


def test_two_objects_in_same_place_fail():
    problems = layout.check_layout(spec(5, 4, obj("bed_queen", 0, 0), obj("desk", 0.2, 0.1)))
    assert any("overlaps" in p for p in problems)


def test_king_bed_does_not_fit_2_by_2_room():
    problems = layout.check_layout(spec(2, 2, obj("bed_king", 0, 0)))
    assert any("outside" in p for p in problems)


def test_king_bed_rotated_still_does_not_fit():
    assert layout.check_layout(spec(2, 2, obj("bed_king", 0, 0, 1.5708)))


def test_unknown_asset_raises():
    with pytest.raises(ValueError, match="Valid ids"):
        layout.check_layout(spec(5, 4, obj("ufo", 0, 0)))
