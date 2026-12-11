import mujoco

def test_headless_render():
    m = mujoco.MjModel.from_xml_string('<mujoco><worldbody><geom size=".1"/></worldbody></mujoco>')
    d = mujoco.MjData(m)
    r = mujoco.Renderer(m, 64, 64)
    mujoco.mj_forward(m, d)
    r.update_scene(d)
    assert r.render().shape == (64, 64, 3)
