# Robot Joint & Mass Audit (Galaxea R1 Pro vs. FiveAges W2)

## 1. Actuated / Movable Joints

| Joint | Type | Lower (rad) | Upper (rad) | Span (deg) | Effort (Nm) | Vel (rad/s) | W2 Vendor Limit (rad) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `steer_motor_joint1` | revolute | -3.1416 | 3.1416 | 360.0° | 50.0 | 20.00 | — |
| `wheel_motor_joint1` | continuous | none | none | ∞ | none | none | — |
| `steer_motor_joint2` | revolute | -3.1416 | 3.1416 | 360.0° | 50.0 | 20.00 | — |
| `wheel_motor_joint2` | continuous | none | none | ∞ | none | none | — |
| `steer_motor_joint3` | revolute | -3.1416 | 3.1416 | 360.0° | 50.0 | 20.00 | — |
| `wheel_motor_joint3` | continuous | none | none | ∞ | none | none | — |
| `torso_joint1` | revolute | -1.2735 | 1.8125 | 176.8° | 100.0 | 2.50 | [-1.3526, 0.5627] |
| `torso_joint2` | revolute | -2.6703 | 2.6825 | 306.7° | 100.0 | 2.50 | [-2.6601, 1.6050] |
| `torso_joint3` | revolute | -1.7095 | 1.5358 | 185.9° | 100.0 | 2.50 | [-1.7453, 1.7453] |
| `torso_joint4` | revolute | -3.0194 | 3.0194 | 346.0° | 100.0 | 2.50 | [-3.1416, 3.1416] |
| `left_arm_joint1` | revolute | -4.4157 | 1.2741 | 326.0° | 55.0 | 7.12 | [-3.1067, 3.1067] |
| `left_arm_joint2` | revolute | -0.1396 | 3.1067 | 186.0° | 55.0 | 7.12 | [-2.0595, 2.0595] |
| `left_arm_joint3` | revolute | -2.3213 | 2.3213 | 266.0° | 25.0 | 8.38 | [-2.9322, 2.9322] |
| `left_arm_joint4` | revolute | -2.0595 | 0.3142 | 136.0° | 25.0 | 8.38 | [-2.4958, 1.0123] |
| `left_arm_joint5` | revolute | -2.3213 | 2.3213 | 266.0° | 18.0 | 10.47 | [-2.9322, 2.9322] |
| `left_arm_joint6` | revolute | -1.0123 | 1.0123 | 116.0° | 18.0 | 10.47 | [-1.0123, 1.0123] |
| `left_arm_joint7` | revolute | -1.5359 | 1.5359 | 176.0° | 18.0 | 10.47 | [-1.3614, 1.3614] |
| `left_gripper_finger_joint1` | prismatic | 0.0000 | 0.0000 | 0.0° | 0.0 | 0.00 | — |
| `left_gripper_finger_joint2` | prismatic | 0.0000 | 0.0000 | 0.0° | 0.0 | 0.00 | — |
| `right_arm_joint1` | revolute | -4.4157 | 1.2741 | 326.0° | 55.0 | 7.12 | [-3.1067, 3.1067] |
| `right_arm_joint2` | revolute | -3.1067 | 0.1396 | 186.0° | 55.0 | 7.12 | [-2.0595, 2.0595] |
| `right_arm_joint3` | revolute | -2.3213 | 2.3213 | 266.0° | 25.0 | 8.38 | [-2.9322, 2.9322] |
| `right_arm_joint4` | revolute | -2.0595 | 0.3142 | 136.0° | 25.0 | 8.38 | [-2.4958, 1.0123] |
| `right_arm_joint5` | revolute | -2.3213 | 2.3213 | 266.0° | 18.0 | 10.47 | [-2.9322, 2.9322] |
| `right_arm_joint6` | revolute | -1.0123 | 1.0123 | 116.0° | 18.0 | 10.47 | [-1.0123, 1.0123] |
| `right_arm_joint7` | revolute | -1.5359 | 1.5359 | 176.0° | 18.0 | 10.47 | [-1.3614, 1.3614] |
| `right_gripper_finger_joint1` | prismatic | 0.0000 | 0.0000 | 0.0° | 0.0 | 0.00 | — |
| `right_gripper_finger_joint2` | prismatic | 0.0000 | 0.0000 | 0.0° | 0.0 | 0.00 | — |

## 2. Link Masses

| Link | Mass (kg) | Flag |
| :--- | :---: | :--- |
| `base_link` | 47.6300 |  |
| `steer_motor_link1` | 1.5000 |  |
| `wheel_motor_link1` | 1.5000 |  |
| `steer_motor_link2` | 1.5000 |  |
| `wheel_motor_link2` | 1.5000 |  |
| `steer_motor_link3` | 1.5000 |  |
| `wheel_motor_link3` | 1.5000 |  |
| `lidar_chassis_left_link` | 0.2650 |  |
| `imu_chassis_link` | 0.0007 | ⚠️ VERY TINY |
| `torso_link1` | 5.7200 |  |
| `torso_link2` | 3.5000 |  |
| `torso_link3` | 3.4000 |  |
| `torso_link4` | 5.0000 |  |
| `imu_torso_link` | 0.0007 | ⚠️ VERY TINY |
| `head_link` | 3.3054 |  |
| `camera_head_left_link` | 0.0500 |  |
| `camera_head_right_link` | 0.0500 |  |
| `left_arm_base_link` | 1.4800 |  |
| `left_arm_link1` | 1.1350 |  |
| `left_arm_link2` | 0.9200 |  |
| `left_arm_link3` | 1.2450 |  |
| `left_arm_link4` | 0.8270 |  |
| `left_arm_link5` | 0.9390 |  |
| `left_arm_link6` | 0.5270 |  |
| `left_arm_link7` | 0.1850 |  |
| `left_gripper_link` | 0.0935 |  |
| `left_gmsl_link` | 0.0231 |  |
| `left_gripper_finger_link1` | 0.0640 |  |
| `left_gripper_finger_link2` | 0.0636 |  |
| `left_d405_link` | 0.0674 |  |
| `right_arm_base_link` | 1.4800 |  |
| `right_arm_link1` | 1.1350 |  |
| `right_arm_link2` | 0.9200 |  |
| `right_arm_link3` | 1.2450 |  |
| `right_arm_link4` | 0.8270 |  |
| `right_arm_link5` | 0.6300 |  |
| `right_arm_link6` | 0.5270 |  |
| `right_arm_link7` | 0.1850 |  |
| `right_gripper_link` | 0.2462 |  |
| `right_gmsl_link` | 0.0231 |  |
| `right_gripper_finger_link1` | 0.0270 |  |
| `right_gripper_finger_link2` | 0.0270 |  |
| `right_d405_link` | 0.0674 |  |
