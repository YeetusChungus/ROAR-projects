import argparse
import csv
import glob
import os
import numpy as np
import mujoco
from scipy.spatial.transform import Rotation as R


def load_csv(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = [h.strip() for h in next(reader)]
        rows = np.array([[float(x) for x in r] for r in reader if r], dtype=np.float64)
    return header, rows


def build_joint_map(model, header):
    mapping = []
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
            low, high = model.jnt_range[jnt_id]
            limited = bool(model.jnt_limited[jnt_id])
            mapping.append((col_idx, name, qpos_idx, limited, float(low), float(high)))
    return mapping


def get_foot_geoms(model, body_name):
    body_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, body_name)
    geoms = []
    for g in range(model.ngeom):
        if model.geom_bodyid[g] == body_id and model.geom_type[g] == mujoco.mjtGeom.mjGEOM_SPHERE:
            geoms.append(g)
    return geoms


def row_to_qpos(model, row, header_idx, joint_map):
    qpos = model.qpos0.copy()
    qpos[0] = row[header_idx["root_translateX"]] / 100.0
    qpos[1] = row[header_idx["root_translateY"]] / 100.0
    qpos[2] = row[header_idx["root_translateZ"]] / 100.0

    euler_deg = [
        row[header_idx["root_rotateX"]],
        row[header_idx["root_rotateY"]],
        row[header_idx["root_rotateZ"]],
    ]
    q_xyzw = R.from_euler("xyz", euler_deg, degrees=True).as_quat()
    qpos[3:7] = [q_xyzw[3], q_xyzw[0], q_xyzw[1], q_xyzw[2]]

    for col_idx, _name, qpos_idx, _lim, _lo, _hi in joint_map:
        qpos[qpos_idx] = np.deg2rad(row[col_idx])
    return qpos


def evaluate_clip(model, data, csv_path, fps, floor_id, l_geoms, r_geoms):
    header, rows = load_csv(csv_path)
    header_idx = {name: i for i, name in enumerate(header)}
    joint_map = build_joint_map(model, header)
    dt = 1.0 / fps
    tol = 1e-4  # radians tolerance for boundary rounding

    n_frames = len(rows)
    limit_viol_frames = 0
    penetration_frames = 0
    self_col_frames = 0
    col_pairs = {}

    q_joints = np.zeros((n_frames, len(joint_map)), dtype=np.float64)
    l_xy = np.zeros((n_frames, 2), dtype=np.float64)
    r_xy = np.zeros((n_frames, 2), dtype=np.float64)
    l_z = np.zeros(n_frames, dtype=np.float64)
    r_z = np.zeros(n_frames, dtype=np.float64)

    for t, r in enumerate(rows):
        qpos = row_to_qpos(model, r, header_idx, joint_map)
        data.qpos[:] = qpos
        mujoco.mj_forward(model, data)

        # 1. Joint-limit violations
        violated = False
        for j_i, (_col, _name, qpos_idx, limited, lo, hi) in enumerate(joint_map):
            val = qpos[qpos_idx]
            q_joints[t, j_i] = val
            if limited and (val < lo - tol or val > hi + tol):
                violated = True
        if violated:
            limit_viol_frames += 1

        # 2 & 3. Foot sole heights (lowest sphere bottom) and XY centers
        l_z[t] = min(data.geom_xpos[g, 2] - model.geom_size[g, 0] for g in l_geoms)
        r_z[t] = min(data.geom_xpos[g, 2] - model.geom_size[g, 0] for g in r_geoms)
        l_xy[t] = np.mean([data.geom_xpos[g, :2] for g in l_geoms], axis=0)
        r_xy[t] = np.mean([data.geom_xpos[g, :2] for g in r_geoms], axis=0)

        if min(l_z[t], r_z[t]) < -0.01:  # more than 1 cm below floor
            penetration_frames += 1

        # 4. Self-collision (robot-to-robot contacts, excluding floor)
        has_self_col = False
        for k in range(data.ncon):
            c = data.contact[k]
            if c.geom1 != floor_id and c.geom2 != floor_id:
                has_self_col = True
                b1 = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, model.geom_bodyid[c.geom1])
                b2 = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, model.geom_bodyid[c.geom2])
                pair = tuple(sorted([str(b1), str(b2)]))
                col_pairs[pair] = col_pairs.get(pair, 0) + 1
        if has_self_col:
            self_col_frames += 1

    # Foot sliding: mean horizontal speed (cm/s) while in contact (height < 3 cm)
    slide_speeds = []
    for t in range(1, n_frames):
        if l_z[t] < 0.03 and l_z[t - 1] < 0.03:
            slide_speeds.append(np.linalg.norm(l_xy[t] - l_xy[t - 1]) / dt * 100.0)
        if r_z[t] < 0.03 and r_z[t - 1] < 0.03:
            slide_speeds.append(np.linalg.norm(r_xy[t] - r_xy[t - 1]) / dt * 100.0)
    foot_sliding_cms = float(np.mean(slide_speeds)) if slide_speeds else 0.0

    # 5. Smoothness: mean absolute jerk (3rd derivative of joint angles, rad/s^3)
    if n_frames >= 4:
        jerk = np.diff(q_joints, n=3, axis=0) / (dt ** 3)
        mean_abs_jerk = float(np.mean(np.abs(jerk)))
    else:
        mean_abs_jerk = 0.0

    return {
        "frames": n_frames,
        "joint_limit_pct": 100.0 * limit_viol_frames / max(1, n_frames),
        "foot_sliding_cms": foot_sliding_cms,
        "floor_penetration_frames": penetration_frames,
        "self_collision_frames": self_col_frames,
        "mean_abs_jerk": mean_abs_jerk,
        "top_col_pairs": sorted(col_pairs.items(), key=lambda x: -x[1])[:3],
    }


def write_results_md(all_results, tools, clips, out_path="RESULTS.md"):
    metrics_spec = [
        ("joint_limit_pct", "Joint-Limit Violations (% of frames)", "{:.2f}%"),
        ("foot_sliding_cms", "Foot Sliding (mean cm/s while height < 3 cm)", "{:.2f}"),
        ("floor_penetration_frames", "Floor Penetration (frames with foot > 1 cm below floor)", "{:d}"),
        ("self_collision_frames", "Self-Collision (frames with robot-to-robot contact)", "{:d}"),
        ("mean_abs_jerk", "Smoothness — Mean Absolute Jerk (rad/s³)", "{:.1f}"),
        ("proc_time_s", "Processing Time (seconds per clip)", "{:.2f}"),
    ]

    lines = ["# Retargeting Quality Results\n"]
    lines.append("## Summary Table (Averages per Tool)\n")
    header = "| Metric | " + " | ".join(tools) + " |"
    sep = "| :--- | " + " | ".join([":---:" for _ in tools]) + " |"
    lines.extend([header, sep])

    for key, label, fmt in metrics_spec:
        row_vals = []
        for tool in tools:
            vals = [all_results[tool][c][key] for c in clips if c in all_results[tool]]
            avg = float(np.mean(vals)) if vals else 0.0
            row_vals.append("{:.2f}".format(avg))
        lines.append(f"| {label} | " + " | ".join(row_vals) + " |")

    for key, label, fmt in metrics_spec:
        lines.append(f"\n## {label}\n")
        lines.append("| Clip | " + " | ".join(tools) + " |")
        lines.append("| :--- | " + " | ".join([":---:" for _ in tools]) + " |")
        for clip in clips:
            row_vals = []
            for tool in tools:
                if clip in all_results[tool]:
                    row_vals.append(fmt.format(all_results[tool][clip][key]))
                else:
                    row_vals.append("N/A")
            lines.append(f"| `{clip}` | " + " | ".join(row_vals) + " |")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\nSaved full metrics tables to {out_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tool", action="append", required=True, help="name=folder (e.g. soma=soma_g1)")
    parser.add_argument("--time", action="append", default=[], help="name=sec_per_clip (e.g. soma=0.42)")
    parser.add_argument("--fps", type=float, default=120.0)
    parser.add_argument("--xml", default="menagerie/unitree_g1/scene.xml")
    args = parser.parse_args()

    tool_dirs = dict(item.split("=", 1) for item in args.tool)
    tool_times = {k: float(v) for k, v in (item.split("=", 1) for item in args.time)}

    model = mujoco.MjModel.from_xml_path(args.xml)
    data = mujoco.MjData(model)
    floor_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
    l_geoms = get_foot_geoms(model, "left_ankle_roll_link")
    r_geoms = get_foot_geoms(model, "right_ankle_roll_link")
    print(f"Loaded {args.xml} | foot geoms L={len(l_geoms)} R={len(r_geoms)} | floor_id={floor_id}")

    all_results = {}
    clip_set = set()
    for tool, folder in tool_dirs.items():
        all_results[tool] = {}
        csv_files = sorted(glob.glob(os.path.join(folder, "*.csv")))
        print(f"\nEvaluating tool '{tool}' ({len(csv_files)} clips in {folder})...")
        for idx, path in enumerate(csv_files, 1):
            clip = os.path.splitext(os.path.basename(path))[0]
            clip_set.add(clip)
            res = evaluate_clip(model, data, path, args.fps, floor_id, l_geoms, r_geoms)
            res["proc_time_s"] = tool_times.get(tool, 0.0)
            all_results[tool][clip] = res
            print(
                f"  [{idx:02d}/{len(csv_files)}] {clip[:35]:<35} | "
                f"lim={res['joint_limit_pct']:5.1f}% | slide={res['foot_sliding_cms']:5.1f}cm/s | "
                f"pen={res['floor_penetration_frames']:3d} | col={res['self_collision_frames']:3d} | "
                f"jerk={res['mean_abs_jerk']:7.1f}"
            )

    clips = sorted(clip_set)
    tools = list(tool_dirs.keys())
    write_results_md(all_results, tools, clips, out_path="RESULTS.md")

    print("\n--- SUMMARY AVERAGES ---")
    for tool in tools:
        vals = list(all_results[tool].values())
        print(
            f"{tool:<10} | "
            f"JointLimit={np.mean([v['joint_limit_pct'] for v in vals]):.2f}% | "
            f"FootSlide={np.mean([v['foot_sliding_cms'] for v in vals]):.2f} cm/s | "
            f"FloorPen={np.mean([v['floor_penetration_frames'] for v in vals]):.2f} fr | "
            f"SelfCol={np.mean([v['self_collision_frames'] for v in vals]):.2f} fr | "
            f"Jerk={np.mean([v['mean_abs_jerk'] for v in vals]):.1f} rad/s3 | "
            f"Time={tool_times.get(tool, 0.0):.2f}s"
        )


if __name__ == "__main__":
    main()