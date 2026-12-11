"""Exact-scale, labelled top-down plan of a scene. No perspective, so sizes and gaps are true.
draw_plan() is pure drawing (testable without MuJoCo); write_plan() reads shapes from a model."""
import math
import pathlib
from PIL import Image, ImageDraw

PX_PER_M = 120
MARGIN_M = 0.6


def _poly(cx, cy, hx, hy, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(cx + dx * c - dy * s, cy + dx * s + dy * c)
            for dx, dy in [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]]


def draw_plan(shapes, half_w, half_l, path):
    """shapes: dicts with kind in {box, circle}, x, y, yaw, size, colour, label, role."""
    W = int((2 * half_w + 2 * MARGIN_M) * PX_PER_M)
    H = int((2 * half_l + 2 * MARGIN_M) * PX_PER_M)
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    def px(x, y):
        return (W / 2 + x * PX_PER_M, H / 2 - y * PX_PER_M)

    d.rectangle([px(-half_w, half_l), px(half_w, -half_l)], fill=(238, 238, 230))
    k = math.ceil(-half_w)
    while k <= half_w:                         # 1 m grid
        d.line([px(k, -half_l), px(k, half_l)], fill=(214, 214, 206))
        k += 1
    k = math.ceil(-half_l)
    while k <= half_l:
        d.line([px(-half_w, k), px(half_w, k)], fill=(214, 214, 206))
        k += 1
    for s in shapes:
        if s["kind"] == "box":
            hx, hy = s["size"]
            pts = [px(*p) for p in _poly(s["x"], s["y"], hx, hy, s["yaw"])]
            d.polygon(pts, fill=s["colour"], outline=(30, 30, 30))
            if s["role"] == "object":
                cx, cy = px(s["x"], s["y"])
                d.text((cx, cy - 7), s["label"], fill=(0, 0, 0), anchor="mm")
                d.text((cx, cy + 7), f'({s["x"]:.2f}, {s["y"]:.2f})', fill=(0, 0, 0), anchor="mm")
        else:
            r = s["size"][0]
            cx, cy = px(s["x"], s["y"])
            d.ellipse([cx - r * PX_PER_M, cy - r * PX_PER_M, cx + r * PX_PER_M, cy + r * PX_PER_M],
                      fill=s["colour"], outline=(30, 30, 30))
            if s["role"] == "robot":           # heading line
                d.line([(cx, cy), px(s["x"] + r * math.cos(s["yaw"]), s["y"] + r * math.sin(s["yaw"]))],
                       fill=(255, 255, 255), width=3)
            d.text((cx, cy), s["label"], fill=(0, 0, 0), anchor="mm")
    d.text((6, 4), f"plan {2 * half_w:g} x {2 * half_l:g} m, grid 1 m, x right, y up", fill=(0, 0, 0))
    img.save(path)
    return str(path)


def write_plan(model, data, xml_path):
    import mujoco
    shapes = []
    floor = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
    half_w, half_l = (float(v) for v in model.geom_size[floor][:2])
    for g in range(model.ngeom):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, g) or ""
        if name in ("floor", "robot_front"):
            continue
        R = data.geom_xmat[g].reshape(3, 3)
        base = {"x": float(data.geom_xpos[g][0]), "y": float(data.geom_xpos[g][1]),
                "yaw": math.atan2(R[1, 0], R[0, 0]),
                "size": (float(model.geom_size[g][0]), float(model.geom_size[g][1]))}
        rgb = tuple(int(255 * float(c)) for c in model.geom_rgba[g][:3])
        if name.startswith("station_"):
            shapes.append({**base, "kind": "circle", "colour": (90, 200, 120), "label": name,
                           "role": "station"})
        elif name == "robot_marker":
            shapes.append({**base, "kind": "circle", "colour": (90, 120, 230), "label": "robot",
                           "role": "robot"})
        elif model.geom_type[g] == mujoco.mjtGeom.mjGEOM_BOX:
            body = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, int(model.geom_bodyid[g]))
            wall = name.startswith("wall_")
            shapes.append({**base, "kind": "box", "colour": (70, 70, 70) if wall else rgb,
                           "label": body or name, "role": "wall" if wall else "object"})
    xml = pathlib.Path(xml_path)
    return draw_plan(shapes, half_w, half_l, xml.with_name(f"{xml.stem}_plan.png"))
