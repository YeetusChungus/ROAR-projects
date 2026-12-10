# Runbook - Task 3 (W2 Whole-Body Mobile Manipulation)

Run all commands from ~/sprint_dec26/task3_w2_wholebody/w2_project.

## 1. Train Whole-Body and Arm-Only policies (3,000 iterations)

    /home/imran/isaac-sim/IsaacLab/env_isaaclab/bin/python scripts/train.py --task W2-Reach-WholeBody-v0 --num_envs 2048 --headless --max_iterations 3000 2>&1 | tee logs/w2_reach_v2.log
    /home/imran/isaac-sim/IsaacLab/env_isaaclab/bin/python scripts/train.py --task W2-Reach-ArmOnly-v0 --num_envs 2048 --headless --max_iterations 3000 2>&1 | tee logs/w2_arm_only.log

## 2. Record videos and export policies (policy.pt and policy.onnx)

    /home/imran/isaac-sim/IsaacLab/env_isaaclab/bin/python scripts/play.py --task W2-Reach-WholeBody-v0 --num_envs 16 --headless --enable_cameras --video --video_length 400
    /home/imran/isaac-sim/IsaacLab/env_isaaclab/bin/python scripts/play.py --task W2-Reach-ArmOnly-v0 --num_envs 16 --headless --enable_cameras --video --video_length 400

## 3. Evaluate 200 fixed-seed targets and plot Reach Map

    /home/imran/isaac-sim/IsaacLab/env_isaaclab/bin/python scripts/eval.py --task W2-Reach-WholeBody-v0 --num_envs 200 --headless
    /home/imran/isaac-sim/IsaacLab/env_isaaclab/bin/python scripts/eval.py --task W2-Reach-ArmOnly-v0 --num_envs 200 --headless
    /home/imran/isaac-sim/IsaacLab/env_isaaclab/bin/python plot_reach_map.py
