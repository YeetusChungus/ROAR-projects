import numpy as np
import pytest
from PIL import Image
from simtools import compose

pytest.importorskip("mujoco")
from simtools import render
from tests.test_compose import GOOD


def build(tmp_path):
    return compose.compose_scene(GOOD, str(tmp_path / "scene.xml"))["xml_path"]


def test_writes_two_pngs_that_are_not_blank(tmp_path):
    paths = render.render_preview(build(tmp_path))
    assert set(paths) == {"top", "angled", "plan"}
    for p in (paths["top"], paths["angled"]):
        img = np.asarray(Image.open(p))
        assert img.shape == (480, 640, 3)
        assert img.std() > 5


def test_custom_size(tmp_path):
    paths = render.render_preview(build(tmp_path), width=320, height=240)
    assert Image.open(paths["top"]).size == (320, 240)


def test_missing_file_raises(tmp_path):
    with pytest.raises(ValueError, match="does not load"):
        render.render_preview(str(tmp_path / "nope.xml"))
