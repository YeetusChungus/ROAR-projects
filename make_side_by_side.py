import csv
import os
import numpy as np
import mujoco
import imageio
from scipy.spatial.transform import Rotation as R


CLIPS = [
    "walk_ff_start_180_R_002__A071",
    "turn_walk_360_003__A069",
    "body_stretch_1_005__A069",
    "reaching_far_R_002__A071",
    "jog_ff_start_180_R_003__A275",
]

FLOOR_XML = """
<mujoco model="human_bvh_scene">
  <visual>
    <headlight diffuse="0.6 0.6 0.6" ambient="0.1 0.1 0.1" specular="0.9 0.9 0.9"/>
    <rgba haze="0.15 0.25 0.35 1"/>
    <global azimuth="140" elevation="-20"/>
  </visual>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.3 0.5 0.7" rgb2="0 0 0" width="512" height="3072"/>
    <texture type="2d" name="groundplane" builtin="checker" mark="edge"
      rgb1="0.2 0.3 0.4" rgb2="0.1 0.2 0.3" markrgb="0.8 0.8 0.8" width="300" height="300"/>
    <material name="groundplane" texture="groundplane" texuniform="true" texrepeat="5 5" reflectance="0.2"/>
  </asset>
  <worldbody>
    <light pos="1 0 3.5" dir="0 0 -1" directional="true"/>
    <geom name="floor" size="0 0 0.05" type="plane" material="groundplane"/>
  </worldbody>
</mujoco>
"""


def parse_bvh(bvh_path):
    with open(bvh_path, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]

    nodes = []
    stack = []
    motion_idx = 0

    for i, line in enumerate(lines):
        if line == "MOTION":
            motion_idx = i
            break
        tokens = line.split()
        if tokens[0] in ("ROOT", "JOINT"):
            parent = stack[-1] if stack else -1
            node = {
                "name": tokens[1],
                "parent": parent,
                "offset": np.zeros(3),
                "channels": [],
                "is_end": False,
            }
            idx = len(nodes)
            nodes.append(node)
            stack.append(idx)
        elif line.startswith("End Site"):
            parent = stack[-1]
            node = {
                "name": nodes[parent]["name"] + "_End",
                "parent": parent,
                "offset": np.zeros(3),
                "channels": [],
                "is_end": True,
            }
            idx = len(nodes)
            nodes.append(node)
            stack.append(idx)
        elif tokens[0] == "OFFSET":
            nodes[stack[-1]]["offset"] = np.array([float(x) for x in tokens[1:4]])
        elif tokens[0] == "CHANNELS":
            n_ch = int(tokens[1])
            nodes[stack[-1]]["channels"] = tokens[2 : 2 + n_ch]
        elif tokens[0] == "}":
            stack.pop()

    frame_time = 1.0 / 120.0
    data_start = motion_idx + 1
    for i in range(motion_idx + 1, min(motion_idx + 6, len(lines))):
        if lines[i].startswith("Frame Time:"):
            frame_time = float(lines[i].split(":")[1].strip())
            data_start = i + 1
            break

    frames = np.array(
        [[float(x) for x in l.split()] for l in lines[data_start:]],
        dtype=np.float64,
    )
    return nodes, frames, frame_time


def bvh_frame_positions_mj(nodes, frame_vals):
    n = len(nodes)
    world_pos = np.zeros((n, 3), dtype=np.float64)
    world_rot = [np.eye(3) for _ in range(n)]

    ch_ptr = 0
    for i, node in enumerate(nodes):
        chs = node["channels"]
        vals = frame_vals[ch_ptr : ch_ptr + len(chs)]
        ch_ptr += len(chs)

        has_pos = any("position" in c.lower() for c in chs)
        local_pos = np.zeros(3) if has_pos else node["offset"].copy()
        rot_axes = []
        rot_vals = []

        for c, v in zip(chs, vals):
            cl = c.lower()
            if cl == "xposition":
                local_pos[0] = v
            elif cl == "yposition":
                local_pos[1] = v
            elif cl == "zposition":
                local_pos[2] = v
            elif cl == "xrotation":
                rot_axes.append("X")
                rot_vals.append(v)
            elif cl == "yrotation":
                rot_axes.append("Y")
                rot_vals.append(v)
            elif cl == "zrotation":
                rot_axes.append("Z")
                rot_vals.append(v)

        local_rot = (
            R.from_euler("".join(rot_axes), rot_vals, degrees=True).as_matrix()
            if rot_axes
            else np.eye(3)
        )

        p = node["parent"]
        if p == -1:
            world_pos[i] = local_pos
            world_rot[i] = local_rot
        else:
            world_pos[i] = world_pos[p] + world_rot[p] @ local_pos
            world_rot[i] = world_rot[p] @ local_rot

    # BVH (cm, Y-up) -> MuJoCo (m, Z-up)
    mj_pos = np.zeros_like(world_pos)
    mj_pos[:, 0] = world_pos[:, 0] / 100.0
    mj_pos[:, 1] = -world_pos[:, 2] / 100.0
    mj_pos[:, 2] = world_pos[:, 1] / 100.0
    return mj_pos


def add_capsule(scene, p1, p2, radius, rgba):
    if scene.ngeom >= scene.maxgeom or np.linalg.norm(p2 - p1) < 1e-4:
        return
    g = scene.geoms[scene.ngeom]
    mujoco.mjv_initGeom(
        g, mujoco.mjtGeom.mjGEOM_CAPSULE, np.zeros(3), np.zeros(3), np.zeros(9), rgba
    )
    mujoco.mjv_connector(g, mujoco.mjtGeom.mjGEOM_CAPSULE, radius, p1, p2)
    scene.ngeom += 1


def add_sphere(scene, pos, radius, rgba):
    if scene.ngeom >= scene.maxgeom:
        return
    g = scene.geoms[scene.ngeom]
    mujoco.mjv_initGeom(
        g,
        mujoco.mjtGeom.mjGEOM_SPHERE,
        np.array([radius, 0.0, 0.0]),
        pos,
        np.eye(3).flatten(),
        rgba,
    )
    scene.ngeom += 1


def body_shell_radius(parent_name, child_name):
    """Return anatomical mannequin capsule radius (meters), or 0 for tiny parts."""
    pn, cn = parent_name.lower(), child_name.lower()
    both = f"{pn} {cn}"
    small_kw = ("thumb", "index", "middle", "ring", "pinky", "eye", "jaw", "finger")
    if any(k in both for k in small_kw):
        return 0.0
    if "head" in cn:
        return 0.095
    if any(k in both for k in ("chest", "spine", "torso")):
        return 0.115
    if "hip" in pn and any(k in cn for k in ("upleg", "thigh", "leg")):
        return 0.085
    if "neck" in both:
        return 0.052
    if any(k in pn for k in ("upleg", "thigh")) or "knee" in cn:
        return 0.072
    if any(k in pn for k in ("shin", "calf", "leg")) or "ankle" in cn or "foot" in cn:
        return 0.052
    if "toe" in cn or "foot" in pn:
        return 0.038
    if any(k in pn for k in ("shoulder", "clavicle")):
        return 0.065
    if any(k in pn for k in ("arm", "upperarm")) and "fore" not in pn:
        return 0.048
    if any(k in pn for k in ("forearm", "elbow")) or "hand" in cn or "wrist" in cn:
        return 0.036
    return 0.045


def draw_human_mannequin(scene, nodes, pos_mj):
    # Opaque inner skeleton colors
    bone_rgba = np.array([0.05, 0.85, 1.0, 1.0], dtype=np.float32)
    joint_rgba = np.array([1.0, 0.45, 0.1, 1.0], dtype=np.float32)
    # Translucent outer human body shell (alpha = 0.32 so inner skeleton stays visible!)
    shell_rgba = np.array([0.45, 0.72, 0.92, 0.32], dtype=np.float32)
    small_kw = ("thumb", "index", "middle", "ring", "pinky", "toe", "eye", "jaw", "finger")

    # Pass 1: Draw OPAQUE inner skeleton bones + joint keypoints first
    for i, node in enumerate(nodes):
        p = node["parent"]
        if p == -1 or nodes[p]["name"].lower() == "root":
            continue
        p1, p2 = pos_mj[p], pos_mj[i]
        is_small = any(k in node["name"].lower() for k in small_kw)
        add_capsule(scene, p1, p2, 0.006 if is_small else 0.014, bone_rgba)
        if not is_small and not node["is_end"]:
            add_sphere(scene, p2, 0.022, joint_rgba)

    # Pass 2: Draw TRANSLUCENT outer anatomical mannequin body shell
    for i, node in enumerate(nodes):
        p = node["parent"]
        if p == -1 or nodes[p]["name"].lower() == "root":
            continue
        p1, p2 = pos_mj[p], pos_mj[i]
        rad = body_shell_radius(nodes[p]["name"], node["name"])
        if rad <= 0.0:
            continue
        if "head" in node["name"].lower():
            mid = 0.5 * (p1 + p2) if node["is_end"] else p2 + np.array([0.0, 0.0, 0.07])
            add_sphere(scene, mid, 0.10, shell_rgba)
        else:
            add_capsule(scene, p1, p2, rad, shell_rgba)


def load_csv(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = [h.strip() for h in next(reader)]
        rows = np.array([[float(x) for x in r] for r in reader if r], dtype=np.float64)
    return header, rows


def build_joint_map(model, header):
    skip = {
        "Frame", "root_translateX", "root_translateY", "root_translateZ",
        "root_rotateX", "root_rotateY", "root_rotateZ",
    }
    mapping = []
    for idx, name in enumerate(header):
        if name in skip:
            continue
        jid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
        if jid != -1:
            mapping.append((idx, int(model.jnt_qposadr[jid])))
    return mapping


def row_to_qpos(model, row, h_idx, jmap):
    qpos = model.qpos0.copy()
    qpos[0] = row[h_idx["root_translateX"]] / 100.0
    qpos[1] = row[h_idx["root_translateY"]] / 100.0
    qpos[2] = row[h_idx["root_translateZ"]] / 100.0
    q_xyzw = R.from_euler(
        "xyz",
        [row[h_idx["root_rotateX"]], row[h_idx["root_rotateY"]], row[h_idx["root_rotateZ"]]],
        degrees=True,
    ).as_quat()
    qpos[3:7] = [q_xyzw[3], q_xyzw[0], q_xyzw[1], q_xyzw[2]]
    for c_idx, q_idx in jmap:
        qpos[q_idx] = np.deg2rad(row[c_idx])
    return qpos


def render_clip(clip_name, g1_model, g1_data, g1_renderer, human_model, human_data, human_renderer):
    bvh_path = os.path.join("bvh", f"{clip_name}.bvh")
    csv_path = os.path.join("soma_g1", f"{clip_name}.csv")
    out_path = os.path.join("videos", "side_by_side", f"{clip_name}_sbs.mp4")

    nodes, bvh_frames, frame_time = parse_bvh(bvh_path)
    header, csv_rows = load_csv(csv_path)
    h_idx = {name: i for i, name in enumerate(header)}
    jmap = build_joint_map(g1_model, header)

    hips_idx = next((i for i, n in enumerate(nodes) if n["name"].lower() == "hips"), 0)
    src_fps = round(1.0 / frame_time)
    out_fps = 30
    stride = max(1, round(src_fps / out_fps))
    n_frames = min(len(bvh_frames), len(csv_rows))

    cam_h = mujoco.MjvCamera()
    cam_g = mujoco.MjvCamera()
    for c in (cam_h, cam_g):
        mujoco.mjv_defaultCamera(c)
        c.distance = 2.8
        c.elevation = -15
        c.azimuth = 135

    divider = np.full((480, 4, 3), 240, dtype=np.uint8)
    video_frames = []

    for t in range(0, n_frames, stride):
        pos_mj = bvh_frame_positions_mj(nodes, bvh_frames[t])
        cam_h.lookat[:] = [pos_mj[hips_idx, 0], pos_mj[hips_idx, 1], 0.85]
        mujoco.mj_forward(human_model, human_data)
        human_renderer.update_scene(human_data, camera=cam_h)
        draw_human_mannequin(human_renderer.scene, nodes, pos_mj)
        left_img = human_renderer.render()

        g1_data.qpos[:] = row_to_qpos(g1_model, csv_rows[t], h_idx, jmap)
        mujoco.mj_forward(g1_model, g1_data)
        cam_g.lookat[:] = [g1_data.qpos[0], g1_data.qpos[1], 0.75]
        g1_renderer.update_scene(g1_data, camera=cam_g)
        right_img = g1_renderer.render()

        video_frames.append(np.hstack([left_img, divider, right_img]))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    imageio.mimsave(out_path, video_frames, fps=out_fps)
    print(f"Saved: {out_path} ({len(video_frames)} frames @ {out_fps} fps)")


def main():
    g1_model = mujoco.MjModel.from_xml_path("menagerie/unitree_g1/scene.xml")
    g1_data = mujoco.MjData(g1_model)
    g1_renderer = mujoco.Renderer(g1_model, height=480, width=640)

    human_model = mujoco.MjModel.from_xml_string(FLOOR_XML)
    human_data = mujoco.MjData(human_model)
    human_renderer = mujoco.Renderer(human_model, height=480, width=640)

    for idx, clip in enumerate(CLIPS, 1):
        print(f"[{idx}/{len(CLIPS)}] Rendering {clip}...")
        render_clip(clip, g1_model, g1_data, g1_renderer, human_model, human_data, human_renderer)

    print("\nALL 5 SIDE-BY-SIDE VIDEOS DONE! Folder: videos\\side_by_side\\")


if __name__ == "__main__":
    main()