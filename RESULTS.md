# Results — Task 3 (W2 Whole-Body Mobile Manipulation)

Evaluated on 200 fixed-seed targets (`seed=42`, `x: [0.3, 2.0] m`, `y: [-1.5, 1.5] m`, `z: [0.5, 1.3] m`) over 8-second episodes. Success requires holding `right_gripper_link` within 3 cm of the target for 0.5 s (15 steps at 30 Hz).

| Policy | Success Rate | Mean Final Error | Mean Time-to-Reach |
| :--- | :---: | :---: | :---: |
| `W2-Reach-ArmOnly-v0` (base & torso locked) | 3 / 200 (1.5%) | 64.67 cm | 3.81 s |
| `W2-Reach-WholeBody-v0` (Run 1, unnormalized obs) | 8 / 200 (4.0%) | 14.38 cm | 3.73 s |
| `W2-Reach-WholeBody-v0` (Run 2, tuned rewards + obs norm) | 175 / 200 (87.5%) | 1.96 cm | 1.97 s |

Key findings:
- Locking the base and torso limits success to targets inside the ~0.8 m arm workspace (1.5%). Enabling the 3 virtual base joints and 4 torso joints raises success to 87.5%.
- Enabling observation normalization and increasing tracking reward weights (`-0.8` / `1.0`, `std=0.15`) while lowering `base_speed_penalty` (`-0.002`) and curriculum smoothness penalties reduced mean final error from 14.38 cm to 1.96 cm.

Reach map plot: `w2_project/reach_map_comparison.png`.
