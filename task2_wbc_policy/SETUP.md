# Task 2 — Workstation Setup

## Project

Humanoid Whole-Body Motion-Tracking Policy

Robot: Unitree G1
Training simulator: NVIDIA Isaac Lab 2.3
Sim-to-sim simulator: Newton / MuJoCo Warp
Training framework: NVIDIA ProtoMotions
GPU: NVIDIA GeForce RTX 4090 (24 GiB)

## Workstation

GPU driver: 580.196.07
Python: 3.11.14

Project root:
/data/projects/sprint_dec26/task2_wbc_policy

Available data partition:
/data

The Ubuntu root partition is nearly full. Store new
checkpoints, logs, downloads and temporary files on /data.

## Python Environments

### Training environment

/data/projects/sprint_dec26/envs/task2_train

Activate:

source /data/projects/sprint_dec26/envs/task2_train/bin/activate

Used for:
- ProtoMotions
- Isaac Lab training
- Isaac Lab evaluation
- Motion conversion
- TensorBoard analysis

### Shared Isaac Lab environment

/data/projects/sprint_dec26/envs/isaaclab23

Python version: 3.11.14

Shared with Task 3. Coordinate dependency changes
with the other task owner.

### Newton environment

/data/projects/sprint_dec26/envs/newton/.venv

Activate:

source /data/projects/sprint_dec26/envs/newton/.venv/bin/activate

Known dependency versions:

Newton: 0.2.0
Warp: 1.12.1
MuJoCo: 3.4.0
MuJoCo Warp: 0.0.2

Newton required compatibility modifications to run
the ProtoMotions G1 evaluation.

Refer to KNOWN_ISSUES.md.

## Source Repositories

ProtoMotions:

ProtoMotions_v3.1/

Newton:

/data/projects/sprint_dec26/envs/newton/

SONIC:

GR00T-WholeBodyControl/

SONIC repository commit inspected:

1e1ec4f

SONIC installation was not completed because the
required TensorRT 10.13 archive could not be obtained.

## Motion Datasets

First policy:

ProtoMotions_v3.1/examples/data/g1_random_subset_tiny.pt

Contains 56 reference motions.

Second policy:

ProtoMotions_v3.1/examples/data/g1_lab_motions.pt

Contains 20 Task 1 retargeted G1 motions.

The Task 1 motions were found to contain nearly
stationary joint trajectories. See KNOWN_ISSUES.md.

## Trained Policies

First trained policy:

ProtoMotions_v3.1/results/g1_tiny_v1/last.ckpt

Second trained policy:

ProtoMotions_v3.1/results/g1_lab_v1/last.ckpt

Each checkpoint is approximately 128 MB.

## Final Deliverables

final_results/metrics/
final_results/training_curves/
final_results/videos/

## Temporary Files and Caches

Recommended environment variables:

export TMPDIR=/data/projects/sprint_dec26/tmp
export XDG_CACHE_HOME=/data/projects/sprint_dec26/cache
export UV_CACHE_DIR=/data/projects/sprint_dec26/cache/uv
export OMNI_KIT_ACCEPT_EULA=YES

## Important Restrictions

Do not modify the shared Isaac Lab environment without
coordinating with Task 3.

Do not overwrite existing policy checkpoints.

Do not change NVIDIA drivers or CUDA installations
without workstation-owner approval.

Do not deploy SONIC using the real-robot option.
