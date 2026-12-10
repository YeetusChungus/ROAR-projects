# Next Steps — Swapping in FiveAges W2 & Stretch Notes

## 1. Swapping Galaxea R1 Pro -> FiveAges W2
When `w2.urdf` and meshes are copied from `~/fa_w2_ws` on the W2 PC:
1. Convert `.xacro` to `.urdf`, convert `.dae` meshes to `.obj`, and run `joint_table.py` against the W2 vendor limits.
2. Freeze all TX-S2 wheel and steering joints (`type="fixed"`), attach `world_anchor -> base_x -> base_y -> base_yaw -> <W2_BASE_LINK>`, and set `base_yaw` Z origin so wheels rest on `z = 0.0`.
3. Update `w2_project/w2_tasks/w2_robot_cfg.py` (`W2_USD_PATH`, joint regexes, and `init_state` inside W2 limits) and `w2_reach_env_cfg.py` (change `"right_gripper_link"` to the W2 right end-effector link).

## 2. Real W2 Deployment Interface
- `policy.onnx` outputs 14 values: 3 base velocities `(vx, vy, yaw_dot)` and 11 upper-body position offsets.
- Route base velocity commands over ROS 2 Jazzy (`/cmd_vel`) to the Linkhou TX-S2 controller (clamped to <= 1.5 m/s).
- Stream torso and right-arm joint targets to the vendor OCS2 controller within joint and velocity limits.

## 3. Stretch Design: Two-Handed Basket Lift
- Add a rigid dynamic basket with two handle frames (`RigidObjectCfg`).
- Expand `arm_action` to 18 DoFs (4 torso + 7 left arm + 7 right arm).
- Use a staged reward: dual-hand approach to left/right handles, grasp/contact check, and +15 cm vertical lift reward with level-orientation penalty.
