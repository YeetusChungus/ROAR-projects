import pytest
from simtools import core


def test_known_asset():
    info = core.get_asset_info("bed_queen")
    assert info["size_m"] == [2.0, 1.6, 0.5]
    assert info["static"] is True


def test_unknown_asset_lists_valid_ids():
    with pytest.raises(ValueError, match="Valid ids"):
        core.get_asset_info("sofa")


def test_empty_id_fails():
    with pytest.raises(ValueError):
        core.get_asset_info("")
