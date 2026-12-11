import pytest
from simtools import core


def test_lists_all_assets():
    ids = {a["id"] for a in core.list_assets()}
    assert {"bed_queen", "bed_king", "desk", "chair", "wardrobe", "trolley"} <= ids


def test_category_filter():
    assert [a["id"] for a in core.list_assets("bed")] == ["bed_king", "bed_queen", "bed_single"]


def test_unknown_category_is_empty():
    assert core.list_assets("spaceship") == []


def test_empty_string_means_no_filter():
    assert len(core.list_assets("")) == len(core.list_assets())


def test_missing_folder_raises(monkeypatch, tmp_path):
    monkeypatch.setattr(core, "ASSETS", tmp_path / "nope")
    with pytest.raises(FileNotFoundError):
        core.list_assets()
