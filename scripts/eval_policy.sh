#!/usr/bin/env bash
set -euo pipefail

POLICY_PATH="${1:?Usage: ./scripts/eval_policy.sh <checkpoint_pretrained_model_dir> <env_type> <env_task> <out_dir>}"
ENV_TYPE="${2:-libero}"
ENV_TASK="${3:-libero_object}"
OUT_DIR="${4:-lerobot/outputs/eval_run}"

export MUJOCO_GL=egl
export TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS=1

lerobot-eval \
  --policy.path="${POLICY_PATH}" \
  --env.type="${ENV_TYPE}" \
  --env.task="${ENV_TASK}" \
  --eval.n_episodes=50 \
  --eval.batch_size=10 \
  --output_dir="${OUT_DIR}"
