# Setup — Task 3 (W2 Whole-Body Mobile Manipulation)

Tested on the shared Ubuntu workstation (RTX 4090 24 GB, Isaac Sim 5.1, Isaac Lab 0.48.5) and a Windows/WSL2 laptop for CPU MuJoCo inspection.

## 1. Workstation Isaac Lab environment
- Uses pre-installed `/home/imran/isaac-sim/IsaacLab/env_isaaclab` (`torch 2.7.0+cu128`).
- To avoid modifying the shared environment, extra packages (`rsl-rl-lib==3.0.1`, `tensordict==0.8.3`, `GitPython`, `hydra-core`, `omegaconf`, `antlr4-python3-runtime==4.9.3`, `moviepy`) are installed into `~/sprint_dec26/task3_w2_wholebody/rsl_rl_pkg` and prepended to `sys.path` in `scripts/{train,play,eval}.py`.

## 2. Public fallback robot (Galaxea R1 Pro) & USD conversion
1. `robot/make_mobile_urdf.py` downloads `r1pro_g1z_2026_description`, strips `package://`, freezes wheel/steering/gripper joints to `type="fixed"`, and adds the 3 virtual base joints (`world_anchor -> base_x -> base_y -> base_yaw -> base_link`).
2. Convert to USD:
```bash
source /home/imran/isaac-sim/IsaacLab/env_isaaclab/bin/activate
cd /home/imran/isaac-sim/IsaacLab
/home/imran/isaac-sim/IsaacLab/env_isaaclab/bin/python scripts/tools/convert_urdf.py \
  ~/sprint_dec26/task3_w2_wholebody/robot/r1pro_g1z_2026_description/r1pro_mobile.urdf \
  ~/sprint_dec26/task3_w2_wholebody/robot/w2_mobile.usd --fix-base --headless
