import csv
import os
import sys
import numpy as np
import mujoco
import imageio
from scipy.spatial.transform import Rotation as R


def load_csv(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = [h.strip() for h in next(reader)]
        rows = np.array([[float(x) for x in r] for r in reader if r], dtype=np.float64)
    return header, rows


def build_joint_map(model, header):
    """Map every CSV joint column name -> MuJoCo qpos index."""
    mapping = []
    unmatched = []
    skip_cols = {
        "Frame", "root_translateX", "root_translateY", "root_translateZ",
        "root_rotateX", "root_rotateY", "root_rotateZ",
    }
    for col_idx, name in enumerate(header):
        if name in skip_cols:
            continue
        jnt_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
        if jnt_id != -1:
            qpos_idx = int(model.jnt_qposadr[jnt_id])
            mapping.append((col_idx, name, qpos_idx))
        else:
            unmatched.append(name)
    return mapping, unmatched


def row_to_qpos(model, row, header_idx, joint_map):
    qpos = model.qpos0.copy()

    # 1. Root translation: SOMA CSV is in cm -> convert to meters
    tx = row[header_idx["root_translateX"]] / 100.0
    ty = row[header_idx["root_translateY"]] / 100.0
    tz = row[header_idx["root_translateZ"]] / 100.0
    qpos[0:3] = [tx, ty, tz]

    # 2. Root rotation: SOMA CSV is Euler 'xyz' in degrees -> MuJoCo quat (w, x, y, z)
    euler_deg = [
        row[header_idx["root_rotateX"]],
        row[header_idx["root_rotateY"]],
        row[header_idx["root_rotateZ"]],
    ]
    q_xyzw = R.from_euler("xyz", euler_deg, degrees=True).as_quat()
    qpos[3:7] = [q_xyzw[3], q_xyzw[0], q_xyzw[1], q_xyzw[2]]

    # 3. Actuated joints: SOMA CSV is in degrees -> convert to radians
    for col_idx, _name, qpos_idx in joint_map:
        qpos[qpos_idx] = np.deg2rad(row[col_idx])

    return qpos


def main():
    if len(sys.argv) < 3:
        print("Usage: python play_csv.py <input.csv> <output.mp4> [src_fps=120]")
        sys.exit(1)

    csv_path = sys.argv[1]
    out_path = sys.argv[2]
    src_fps = int(sys.argv[3]) if len(sys.argv) >= 4 else 120
    out_fps = 30
    stride = max(1, round(src_fps / out_fps))

    model = mujoco.MjModel.from_xml_path("menagerie/unitree_g1/scene.xml")
    data = mujoco.MjData(model)
    header, rows = load_csv(csv_path)
    header_idx = {name: i for i, name in enumerate(header)}
    joint_map, unmatched = build_joint_map(model, header)

    print(f"Model: nq={model.nq}, njnt={model.njnt}")
    print(f"CSV:   {len(rows)} frames @ {src_fps} fps -> rendering {len(rows[::stride])} frames @ {out_fps} fps")
    print(f"Matched {len(joint_map)} joints | Unmatched CSV cols: {unmatched}")

    # Save joint mapping for RUNBOOK.md
    os.makedirs("logs", exist_ok=True)
    with open("logs/joint_mapping.txt", "w", encoding="utf-8") as f:
        f.write(f"# MuJoCo model.nq = {model.nq} (7 root + {len(joint_map)} matched joints)\n")
        f.write("csv_col_idx\tjoint_name\tmujoco_qpos_idx\n")
        for col_idx, name, qpos_idx in joint_map:
            f.write(f"{col_idx}\t{name}\t{qpos_idx}\n")

    renderer = mujoco.Renderer(model, height=480, width=640)
    cam = mujoco.MjvCamera()
    mujoco.mjv_defaultCamera(cam)
    cam.distance = 2.6
    cam.elevation = -15
    cam.azimuth = 135

    frames = []
    for r in rows[::stride]:
        data.qpos[:] = row_to_qpos(model, r, header_idx, joint_map)
        mujoco.mj_forward(model, data)
        cam.lookat[:] = [data.qpos[0], data.qpos[1], 0.75]
        renderer.update_scene(data, camera=cam)
        frames.append(renderer.render())

    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    imageio.mimsave(out_path, frames, fps=out_fps)
    print(f"Saved video: {out_path}")


if __name__ == "__main__":
    main()