# Unitree G1 Retargeted Motion Clips (Task 1 -> Task 2)

- Tool: NVIDIA SOMA Retargeter (Newton backend, `unitree_g1`, MuJoCo facing direction)
- Source dataset: BONES-SEED (`bones-studio/seed`, `soma_uniform.tar.gz`)
- Frame rate: 120.0 FPS
- Verified in MuJoCo: `mujoco_menagerie/unitree_g1/scene.xml` (`nq = 36`)

## CSV format

1 header row, 36 columns:

- Col 0: `Frame` (0, 1, 2, ...)
- Cols 1-3: `root_translateX`, `root_translateY`, `root_translateZ` in cm (divide by 100 for meters)
- Cols 4-6: `root_rotateX`, `root_rotateY`, `root_rotateZ` as Euler `xyz` in degrees (`scipy.spatial.transform.Rotation.from_euler("xyz", vals, degrees=True).as_quat()` gives `[x, y, z, w]`; reorder `[w, x, y, z]` for MuJoCo)
- Cols 7-35: 29 joint angles in degrees (`np.deg2rad` for radians), in this exact order:

```
left_hip_pitch_joint, left_hip_roll_joint, left_hip_yaw_joint,
left_knee_joint, left_ankle_pitch_joint, left_ankle_roll_joint,
right_hip_pitch_joint, right_hip_roll_joint, right_hip_yaw_joint,
right_knee_joint, right_ankle_pitch_joint, right_ankle_roll_joint,
waist_yaw_joint, waist_roll_joint, waist_pitch_joint,
left_shoulder_pitch_joint, left_shoulder_roll_joint, left_shoulder_yaw_joint,
left_elbow_joint, left_wrist_roll_joint, left_wrist_pitch_joint, left_wrist_yaw_joint,
right_shoulder_pitch_joint, right_shoulder_roll_joint, right_shoulder_yaw_joint,
right_elbow_joint, right_wrist_roll_joint, right_wrist_pitch_joint, right_wrist_yaw_joint
```

If ProtoMotions needs meters, quaternions, and radians with no header, let me know and I will convert all 20 CSVs into that layout.

## Files included

First 5 clips (delivered Tue 8 Dec):
- `walk_ff_start_180_R_002__A071.csv` (walking forward, 506 frames)
- `turn_walk_360_003__A069.csv` (turning walk, 875 frames)
- `body_stretch_1_005__A069.csv` (bending forward, 510 frames)
- `reaching_far_R_002__A071.csv` (reaching forward, 851 frames)
- `jog_ff_start_180_R_003__A275.csv` (forward jog, 491 frames)

Remaining 15 clips (delivered Thu 10 Dec):
- See `~/sprint_dec26/task1_retargeting/data/clip_list.txt`.
