# Task 2 — Reproducibility Runbook

## 1. Activate Training Environment

source /data/projects/sprint_dec26/envs/task2_train/bin/activate

cd /data/projects/sprint_dec26/task2_wbc_policy/ProtoMotions_v3.1

export OMNI_KIT_ACCEPT_EULA=YES
export TMPDIR=/data/projects/sprint_dec26/tmp
export XDG_CACHE_HOME=/data/projects/sprint_dec26/cache

## 2. First Trained Policy

Policy: g1_tiny_v1
Reference motions: 56
Simulator: Isaac Lab

Training command:

python protomotions/train_agent.py \
  --robot-name g1 \
  --simulator isaaclab \
  --experiment-path examples/experiments/mimic/mlp.py \
  --experiment-name g1_tiny_v1 \
  --motion-file examples/data/g1_random_subset_tiny.pt \
  --num-envs 2048 \
  --batch-size 8192 \
  --ngpu 1 \
  --headless True

For a short reproducibility test, use a new experiment
name and add:

--training-max-steps 100000

Do not overwrite the original experiment.

## 3. Second Trained Policy

Policy: g1_lab_v1
Reference motions: 20 Task 1 clips
Simulator: Isaac Lab

Training command:

python protomotions/train_agent.py \
  --robot-name g1 \
  --simulator isaaclab \
  --experiment-path examples/experiments/mimic/mlp.py \
  --experiment-name g1_lab_v1 \
  --motion-file examples/data/g1_lab_motions.pt \
  --num-envs 2048 \
  --batch-size 8192 \
  --ngpu 1 \
  --headless True \
  --training-max-steps 45875200

Warning: The Task 1 motion data was later found
to contain nearly stationary trajectories.

## 4. Isaac Lab Evaluation

Example for the first policy:

python protomotions/inference_agent.py \
  --checkpoint results/g1_tiny_v1/last.ckpt \
  --motion-file examples/data/g1_random_subset_tiny.pt \
  --simulator isaaclab \
  --num-envs 16 \
  --headless \
  --full-eval

For the second policy, replace the checkpoint and
motion file with:

results/g1_lab_v1/last.ckpt
examples/data/g1_lab_motions.pt

## 5. Newton Sim-to-Sim Evaluation

Activate:

source /data/projects/sprint_dec26/envs/newton/.venv/bin/activate

export MUJOCO_GL=egl
export PYTHONUNBUFFERED=1

Run:

python protomotions/inference_agent.py \
  --checkpoint results/g1_tiny_v1/last.ckpt \
  --motion-file examples/data/g1_random_subset_tiny.pt \
  --simulator newton \
  --num-envs 1 \
  --headless \
  --full-eval

For the second policy, substitute its checkpoint
and motion dataset.

Newton results are provisional because compatibility
modifications were required.

## 6. Evaluation Metrics

The three reported metrics are:

1. Tracking success rate (%)
2. Mean joint-angle error (rad)
3. Mean root-position error (cm)

Final evaluation files:

../final_results/metrics/g1_three_policy_comparison.csv

../final_results/metrics/g1_sim_to_sim_final.csv

## 7. Reference-Versus-Policy Videos

Use the first trained policy:

results/g1_tiny_v1/last.ckpt

Motion dataset:

examples/data/g1_random_subset_tiny.pt

Example graphical inference:

python protomotions/inference_agent.py \
  --checkpoint results/g1_tiny_v1/last.ckpt \
  --motion-file examples/data/g1_random_subset_tiny.pt \
  --simulator isaaclab \
  --num-envs 1 \
  --overrides 'env.motion_manager.subset_method=[45]'

Selected motion IDs:

45: Fast walking
6: Running and turning
46: One-leg jump
34: High kick
47: Left-hand wave

Viewer controls:

M: Toggle reference markers
L: Start/stop recording
Q: Quit

Wait for encoding to finish before exiting.

Final videos:

../final_results/videos/

## 8. Training Curves

Training curves are saved in:

../final_results/training_curves/

Each trained policy has:

- Mean episode reward
- Mean episode length
- Global translation tracking error

## 9. SONIC

SONIC installation was not completed.

See:

../KNOWN_ISSUES.md

## 10. Reproducibility Verification

A reviewer should verify:

1. The training Python environment activates.
2. Isaac Lab and ProtoMotions import successfully.
3. The pretrained G1 checkpoint is available.
4. The reference motion library loads.
5. A short training run starts and saves a checkpoint.
6. The trained policy can be evaluated in Isaac Lab.
7. The final metrics and videos are accessible.

These are verification instructions, not a claim
that every check was independently rerun during handover.
