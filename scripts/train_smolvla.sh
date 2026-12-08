#!/usr/bin/env bash
set -euo pipefail

STEPS="${1:-10000}"
OUT_DIR="${2:-lerobot/outputs/smolvla_libero_object}"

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
  --dataset.repo_id=lerobot/libero \
  --dataset.video_backend=pyav \
  --num_workers=0 \
  --batch_size=32 \
  --steps="${STEPS}" \
  --save_freq=1000 \
  --output_dir="${OUT_DIR}" \
  --job_name=smolvla_libero_object \
  --policy.device=cuda
