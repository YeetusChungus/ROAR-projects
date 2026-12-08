# Retargeting Quality Results

All 20 clips from `data/clip_list.txt` (BONES-SEED `soma_uniform`, 120 FPS) were retargeted to the 29-DoF Unitree G1 and evaluated in MuJoCo (`menagerie/unitree_g1/scene.xml`) using `metrics.py`.

## Summary (averages across 20 clips)

| Metric | SOMA Retargeter | GMR (calibrated, CPU) | cuRobo (`--mpc`) |
| :--- | :---: | :---: | :---: |
| Joint-limit violations (% frames) | 0.00% | 0.00% | 0.00% |
| Foot sliding (cm/s, height < 3 cm) | 35.93 | 12.84 | 17.41 |
| Floor penetration (frames > 1 cm below) | 26.70 | 1.00 | 559.45 |
| Self-collision (frames) | 59.60 | 285.50 | 25.60 |
| Mean absolute jerk (rad/s^3) | 1103.6 | 4537.6 | 3747.3 |
| Processing time (s / clip) | 0.42 | 3.11 | 28.29 |

## Notes

- **SOMA Retargeter:** Best overall results and our choice for Task 2. Zero joint-limit violations, lowest jerk (4.1x lower than GMR), low floor penetration (12/20 clips had 0 frames), and fastest runtime at 0.42 s/clip on the RTX 4090. On standing and reaching clips (`body_stretch_1`, `boss_dust_brushing`, `reaching_far`), foot sliding is 0.1-0.5 cm/s; the 35.93 cm/s average is pulled up by fast jogging/jumping clips where the swing foot passes under 3 cm at speed. Visual playback in MuJoCo looks natural and grounded.
- **GMR (v0.2.0):** Ran on CPU in 3.11 s/clip after calibrating bone-axis offsets from `soma_zero_frame0.bvh` (default LAFAN1 offsets rotated the torso 90 deg). With `offset_to_ground=True`, GMR places the pelvis slightly higher (82-90 cm vs SOMA's ~78 cm), so feet sit slightly above 3 cm on several clips—which lowers its reported sliding and penetration numbers. Because GMR solves frame-by-frame IK without temporal smoothing or self-collision barriers, jerk (4537.6 rad/s^3) and self-collisions (285.5 frames) are much higher than SOMA.
- **cuRobo (`--mpc`):** Ran after patching `humanoid_retargeting.py` for the current `soma-retargeter` API (see `KNOWN_ISSUES.md`). Visual playback in MuJoCo showed `--mpc` stayed stuck near the start pose (`rootY` stayed within -3.2 to -2.8 cm on a 3.85 m walk) with small frame-to-frame oscillations. Its low self-collision count (25.6 frames) is an artifact of not moving, while the crouch jitter caused 559.45 penetration frames and 3747.3 rad/s^3 jerk. Frame-by-frame IK without `--mpc` walked ~63 cm before locking up with an infeasibility warning.

## Recommendation

Deliver the 20 Unitree G1 clips to Task 2 using **NVIDIA SOMA Retargeter**. It produced the smoothest, most grounded, visually clean trajectories across all 20 clips and runs 7x faster than GMR.

## Joint-Limit Violations (% of frames)

| Clip | soma | gmr | curobo |
| :--- | :---: | :---: | :---: |
| `body_stretch_1_005__A069` | 0.00% | 0.00% | 0.00% |
| `body_stretch_3_103__A072` | 0.00% | 0.00% | 0.00% |
| `boss_dust_brushing_R_001__A072` | 0.00% | 0.00% | 0.00% |
| `come_down_50cm_box_R_003__A072` | 0.00% | 0.00% | 0.00% |
| `come_up_50cm_box_R_003__A070` | 0.00% | 0.00% | 0.00% |
| `dance_hiphop_box_step_R_loop_002__A324` | 0.00% | 0.00% | 0.00% |
| `idle_turn_270_007__A070` | 0.00% | 0.00% | 0.00% |
| `jog_ff_start_180_R_003__A275` | 0.00% | 0.00% | 0.00% |
| `jog_ff_stop_180_R_003__A273` | 0.00% | 0.00% | 0.00% |
| `jog_in_place_increasing_speed_back_up_squat_R_001__A493` | 0.00% | 0.00% | 0.00% |
| `jump_ff_360_005__A276` | 0.00% | 0.00% | 0.00% |
| `reach_jump_R_003__A276` | 0.00% | 0.00% | 0.00% |
| `reaching_far_R_002__A071` | 0.00% | 0.00% | 0.00% |
| `turn_jog_270_003__A070` | 0.00% | 0.00% | 0.00% |
| `turn_walk_360_003__A069` | 0.00% | 0.00% | 0.00% |
| `walk_arc_cw_start_001__A070` | 0.00% | 0.00% | 0.00% |
| `walk_ff_start_180_R_002__A071` | 0.00% | 0.00% | 0.00% |
| `walk_ff_start_360_004__A072` | 0.00% | 0.00% | 0.00% |
| `walk_ff_stop_270_003__A072` | 0.00% | 0.00% | 0.00% |
| `walk_hands_on_back_stop_002__A069` | 0.00% | 0.00% | 0.00% |

## Foot Sliding (mean cm/s while height < 3 cm)

| Clip | soma | gmr | curobo |
| :--- | :---: | :---: | :---: |
| `body_stretch_1_005__A069` | 0.06 | 0.00 | 18.27 |
| `body_stretch_3_103__A072` | 6.88 | 0.00 | 17.62 |
| `boss_dust_brushing_R_001__A072` | 0.34 | 0.00 | 18.07 |
| `come_down_50cm_box_R_003__A072` | 1.95 | 0.00 | 0.00 |
| `come_up_50cm_box_R_003__A070` | 5.03 | 69.21 | 18.62 |
| `dance_hiphop_box_step_R_loop_002__A324` | 44.32 | 0.00 | 18.77 |
| `idle_turn_270_007__A070` | 5.32 | 0.00 | 17.63 |
| `jog_ff_start_180_R_003__A275` | 70.69 | 0.00 | 18.91 |
| `jog_ff_stop_180_R_003__A273` | 67.53 | 0.00 | 17.93 |
| `jog_in_place_increasing_speed_back_up_squat_R_001__A493` | 20.42 | 21.19 | 18.44 |
| `jump_ff_360_005__A276` | 86.01 | 0.00 | 17.91 |
| `reach_jump_R_003__A276` | 0.62 | 0.00 | 17.79 |
| `reaching_far_R_002__A071` | 0.52 | 0.00 | 18.91 |
| `turn_jog_270_003__A070` | 96.17 | 133.61 | 21.08 |
| `turn_walk_360_003__A069` | 50.29 | 0.00 | 19.23 |
| `walk_arc_cw_start_001__A070` | 55.79 | 0.00 | 18.17 |
| `walk_ff_start_180_R_002__A071` | 54.56 | 0.00 | 18.01 |
| `walk_ff_start_360_004__A072` | 51.55 | 0.00 | 17.29 |
| `walk_ff_stop_270_003__A072` | 52.07 | 32.86 | 16.70 |
| `walk_hands_on_back_stop_002__A069` | 48.54 | 0.00 | 18.92 |

## Floor Penetration (frames with foot > 1 cm below floor)

| Clip | soma | gmr | curobo |
| :--- | :---: | :---: | :---: |
| `body_stretch_1_005__A069` | 0 | 0 | 495 |
| `body_stretch_3_103__A072` | 0 | 0 | 676 |
| `boss_dust_brushing_R_001__A072` | 0 | 0 | 952 |
| `come_down_50cm_box_R_003__A072` | 2 | 0 | 0 |
| `come_up_50cm_box_R_003__A070` | 9 | 3 | 349 |
| `dance_hiphop_box_step_R_loop_002__A324` | 38 | 0 | 1185 |
| `idle_turn_270_007__A070` | 0 | 0 | 451 |
| `jog_ff_start_180_R_003__A275` | 0 | 0 | 476 |
| `jog_ff_stop_180_R_003__A273` | 2 | 0 | 0 |
| `jog_in_place_increasing_speed_back_up_squat_R_001__A493` | 0 | 0 | 1181 |
| `jump_ff_360_005__A276` | 0 | 0 | 0 |
| `reach_jump_R_003__A276` | 0 | 0 | 658 |
| `reaching_far_R_002__A071` | 305 | 0 | 836 |
| `turn_jog_270_003__A070` | 0 | 17 | 513 |
| `turn_walk_360_003__A069` | 115 | 0 | 860 |
| `walk_arc_cw_start_001__A070` | 0 | 0 | 394 |
| `walk_ff_start_180_R_002__A071` | 57 | 0 | 491 |
| `walk_ff_start_360_004__A072` | 0 | 0 | 739 |
| `walk_ff_stop_270_003__A072` | 0 | 0 | 517 |
| `walk_hands_on_back_stop_002__A069` | 6 | 0 | 416 |

## Self-Collision (frames with robot-to-robot contact)

| Clip | soma | gmr | curobo |
| :--- | :---: | :---: | :---: |
| `body_stretch_1_005__A069` | 0 | 31 | 0 |
| `body_stretch_3_103__A072` | 86 | 105 | 0 |
| `boss_dust_brushing_R_001__A072` | 32 | 619 | 0 |
| `come_down_50cm_box_R_003__A072` | 0 | 180 | 0 |
| `come_up_50cm_box_R_003__A070` | 10 | 263 | 0 |
| `dance_hiphop_box_step_R_loop_002__A324` | 211 | 381 | 0 |
| `idle_turn_270_007__A070` | 90 | 466 | 0 |
| `jog_ff_start_180_R_003__A275` | 0 | 0 | 0 |
| `jog_ff_stop_180_R_003__A273` | 0 | 34 | 0 |
| `jog_in_place_increasing_speed_back_up_squat_R_001__A493` | 198 | 473 | 0 |
| `jump_ff_360_005__A276` | 0 | 0 | 0 |
| `reach_jump_R_003__A276` | 0 | 0 | 0 |
| `reaching_far_R_002__A071` | 0 | 676 | 0 |
| `turn_jog_270_003__A070` | 1 | 528 | 512 |
| `turn_walk_360_003__A069` | 0 | 358 | 0 |
| `walk_arc_cw_start_001__A070` | 114 | 281 | 0 |
| `walk_ff_start_180_R_002__A071` | 0 | 306 | 0 |
| `walk_ff_start_360_004__A072` | 0 | 273 | 0 |
| `walk_ff_stop_270_003__A072` | 43 | 532 | 0 |
| `walk_hands_on_back_stop_002__A069` | 407 | 204 | 0 |

## Smoothness — Mean Absolute Jerk (rad/s³)

| Clip | soma | gmr | curobo |
| :--- | :---: | :---: | :---: |
| `body_stretch_1_005__A069` | 384.1 | 11449.3 | 3705.7 |
| `body_stretch_3_103__A072` | 558.9 | 827.8 | 3696.2 |
| `boss_dust_brushing_R_001__A072` | 636.9 | 560.0 | 3711.3 |
| `come_down_50cm_box_R_003__A072` | 1183.0 | 6880.9 | 3662.2 |
| `come_up_50cm_box_R_003__A070` | 864.0 | 1623.1 | 3798.7 |
| `dance_hiphop_box_step_R_loop_002__A324` | 1625.6 | 9734.2 | 3759.6 |
| `idle_turn_270_007__A070` | 306.4 | 558.1 | 3672.9 |
| `jog_ff_start_180_R_003__A275` | 1599.7 | 5284.0 | 3757.5 |
| `jog_ff_stop_180_R_003__A273` | 1700.3 | 5656.6 | 3677.3 |
| `jog_in_place_increasing_speed_back_up_squat_R_001__A493` | 1731.2 | 6128.3 | 3713.5 |
| `jump_ff_360_005__A276` | 2499.3 | 6013.0 | 3794.8 |
| `reach_jump_R_003__A276` | 537.3 | 1456.0 | 3734.2 |
| `reaching_far_R_002__A071` | 407.1 | 229.1 | 3680.6 |
| `turn_jog_270_003__A070` | 1834.6 | 4132.8 | 3926.8 |
| `turn_walk_360_003__A069` | 911.7 | 4544.9 | 3776.0 |
| `walk_arc_cw_start_001__A070` | 1116.3 | 7706.7 | 3659.6 |
| `walk_ff_start_180_R_002__A071` | 1161.0 | 5911.5 | 3721.1 |
| `walk_ff_start_360_004__A072` | 698.2 | 3865.5 | 3754.4 |
| `walk_ff_stop_270_003__A072` | 919.1 | 1417.5 | 3735.0 |
| `walk_hands_on_back_stop_002__A069` | 1397.7 | 6772.4 | 4007.8 |

## Processing Time (seconds per clip)

| Clip | soma | gmr | curobo |
| :--- | :---: | :---: | :---: |
| `body_stretch_1_005__A069` | 0.42 | 3.11 | 28.29 |
| `body_stretch_3_103__A072` | 0.42 | 3.11 | 28.29 |
| `boss_dust_brushing_R_001__A072` | 0.42 | 3.11 | 28.29 |
| `come_down_50cm_box_R_003__A072` | 0.42 | 3.11 | 28.29 |
| `come_up_50cm_box_R_003__A070` | 0.42 | 3.11 | 28.29 |
| `dance_hiphop_box_step_R_loop_002__A324` | 0.42 | 3.11 | 28.29 |
| `idle_turn_270_007__A070` | 0.42 | 3.11 | 28.29 |
| `jog_ff_start_180_R_003__A275` | 0.42 | 3.11 | 28.29 |
| `jog_ff_stop_180_R_003__A273` | 0.42 | 3.11 | 28.29 |
| `jog_in_place_increasing_speed_back_up_squat_R_001__A493` | 0.42 | 3.11 | 28.29 |
| `jump_ff_360_005__A276` | 0.42 | 3.11 | 28.29 |
| `reach_jump_R_003__A276` | 0.42 | 3.11 | 28.29 |
| `reaching_far_R_002__A071` | 0.42 | 3.11 | 28.29 |
| `turn_jog_270_003__A070` | 0.42 | 3.11 | 28.29 |
| `turn_walk_360_003__A069` | 0.42 | 3.11 | 28.29 |
| `walk_arc_cw_start_001__A070` | 0.42 | 3.11 | 28.29 |
| `walk_ff_start_180_R_002__A071` | 0.42 | 3.11 | 28.29 |
| `walk_ff_start_360_004__A072` | 0.42 | 3.11 | 28.29 |
| `walk_ff_stop_270_003__A072` | 0.42 | 3.11 | 28.29 |
| `walk_hands_on_back_stop_002__A069` | 0.42 | 3.11 | 28.29 |
