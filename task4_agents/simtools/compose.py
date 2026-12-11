"""compose_scene: turn a scene spec into a MuJoCo XML file.

Room centred on the origin, metres, Z up, x along width, y along length, yaw in radians.
"""
import hashlib, json, pathlib
from simtools import core, layout, spec as spec_module

SCENES = pathlib.Path(__file__).resolve().parent.parent / "scenes"
WALL_T = 0.1
DEFAULT_HEIGHT = 2.5
ROBOT_RADIUS_M = 0.35  # stand-in until Task 3 gives the W2 size
COLOURS = {
    "bed": "0.6 0.5 0.8", "desk": "0.7 0.5 0.3", "chair": "0.8 0.3 0.3",
    "wardrobe": "0.5 0.4 0.3", "bedside_table": "0.7 0.6 0.4",
    "basket": "0.3 0.7 0.7", "trolley": "0.5 0.5 0.5",
}


def _n(*vals):
    return " ".join(f"{v:.4f}" for v in vals)


def _walls(room, door, h):
    """Return (name, pos, half_size) for each wall box. The door leaves a gap in its wall."""
    W, L, t = room["width_m"], room["length_m"], WALL_T
    out = []
    for wall in ("north", "south", "east", "west"):
        along_x = wall in ("north", "south")
        half_len = (W if along_x else L) / 2
        ext = half_len + t
        sign = 1 if wall in ("north", "east") else -1
        across = sign * ((L if along_x else W) / 2 + t / 2)
        spans = [(-ext, ext)]
        if door["wall"] == wall:
            lo = door["offset_m"] - door["width_m"] / 2
            hi = door["offset_m"] + door["width_m"] / 2
            if lo < -half_len or hi > half_len:
                raise ValueError(f"door ({door['width_m']} m wide, offset {door['offset_m']} m) "
                                 f"does not fit the {wall} wall ({2 * half_len:g} m long)")
            spans = [(-ext, lo), (hi, ext)]
        for k, (a, b) in enumerate(spans):
            if b - a < 1e-6:
                continue
            mid, half = (a + b) / 2, (b - a) / 2
            if along_x:
                out.append((f"wall_{wall}_{k}", (mid, across, h / 2), (half, t / 2, h / 2)))
            else:
                out.append((f"wall_{wall}_{k}", (across, mid, h / 2), (t / 2, half, h / 2)))
    return out


def compose_scene(scene_spec: dict, out_path: str | None = None) -> dict:
    """Write a MuJoCo XML for the spec. Raises ValueError if the spec cannot be built."""
    spec_module.validate_spec(scene_spec)
    if "refuse" in scene_spec:
        raise ValueError(f"cannot build a refused request: {scene_spec['refuse']}")
    problems = layout.check_layout(scene_spec)
    errors = [p for p in problems if "outside" in p]
    if errors:
        raise ValueError("layout does not fit the room: " + "; ".join(errors))
    warnings = [p for p in problems if "outside" not in p]

    room, door = scene_spec["room"], scene_spec["door"]
    W, L = room["width_m"], room["length_m"]
    h = room.get("height_m", DEFAULT_HEIGHT)
    rs = scene_spec["robot_start"]
    if abs(rs["x"]) > W / 2 or abs(rs["y"]) > L / 2:
        warnings.append("robot_start is outside the room")

    lines = [
        '<mujoco model="scene">',
        '  <compiler angle="radian"/>',
        '  <option timestep="0.002"/>',
        '  <visual><global offwidth="1280" offheight="960"/></visual>',
        '  <worldbody>',
        '    <light pos="0 0 3" dir="0 0 -1"/>',
        f'    <geom name="floor" type="plane" size="{_n(W / 2, L / 2)} 0.05" rgba="0.82 0.82 0.78 1"/>',
    ]
    for name, pos, half in _walls(room, door, h):
        lines.append(f'    <geom name="{name}" type="box" size="{_n(*half)}" pos="{_n(*pos)}" rgba="0.92 0.92 0.92 1"/>')
    for i, o in enumerate(scene_spec["objects"]):
        a = core.get_asset_info(o["id"])
        sx, sy, sz = a["size_m"]
        rgba = COLOURS.get(a["category"], "0.6 0.6 0.6")
        lines.append(f'    <body name="{o["id"]}_{i}" pos="{_n(o["x"], o["y"], sz / 2)}" euler="0 0 {o["yaw"]:.4f}">')
        if not a.get("static", False):
            lines.append('      <freejoint/>')
        lines.append(f'      <geom type="box" size="{_n(sx / 2, sy / 2, sz / 2)}" mass="{a["mass_kg"]}" '
                     f'friction="{a.get("friction", 0.5)} 0.005 0.0001" rgba="{rgba} 1"/>')
        lines.append('    </body>')
    lines.append(f'    <body name="robot_start" pos="{_n(rs["x"], rs["y"], 0.4)}" euler="0 0 {rs["yaw"]:.4f}">')
    lines.append(f'      <geom name="robot_marker" type="cylinder" size="{_n(ROBOT_RADIUS_M, 0.4)}" '
                 'contype="0" conaffinity="0" rgba="0.2 0.4 0.9 0.8"/>')
    lines.append(f'      <geom name="robot_front" type="box" size="0.1 0.05 0.05" pos="{ROBOT_RADIUS_M:.4f} 0 0" '
                 'contype="0" conaffinity="0" rgba="1 1 1 1"/>')
    lines.append('    </body>')
    for i, s in enumerate(scene_spec["stations"]):
        lines.append(f'    <geom name="station_{i}" type="cylinder" size="0.15 0.005" pos="{_n(s["x"], s["y"], 0.005)}" '
                     'contype="0" conaffinity="0" rgba="0.1 0.8 0.3 0.9"/>')
    lines += ['  </worldbody>', '</mujoco>', '']

    if out_path is None:
        digest = hashlib.sha1(json.dumps(scene_spec, sort_keys=True).encode()).hexdigest()[:10]
        path = SCENES / f"scene_{digest}.xml"
    else:
        path = pathlib.Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines))
    return {"xml_path": str(path), "warnings": warnings,
            "objects": len(scene_spec["objects"]),
            "stations": [s["name"] for s in scene_spec["stations"]]}
