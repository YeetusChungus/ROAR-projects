#!/usr/bin/env bash
set -euo pipefail

DATASET_ID="${1:-<REAL_DATASET_REPO_OR_PATH>}"
STEPS="${2:-2000}"
OUT_DIR="${3:-lerobot/outputs/smolvla_lab_dryrun_2k}"

export MUJOCO_GL=egl
export TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS=1
export NVIDIA_TF32_OVERRIDE=0

lerobot-train \
  --policy.type=smolvla \
  --policy.pretrained_path=lerobot/smolvla_base \
  --policy.push_to_hub=false \
  --policy.freeze_vision_encoder=true \
  --policy.train_expert_only=true \
  --dataset.repo_id="${DATASET_ID}" \
  --dataset.video_backend=pyav \
  --num_workers=0 \
  --batch_size=32 \
  --steps="${STEPS}" \
  --save_freq=1000 \
  --eval_freq=0 \
  --output_dir="${OUT_DIR}" \
  --job_name=smolvla_lab_dryrun_2k \
  --policy.device=cuda
