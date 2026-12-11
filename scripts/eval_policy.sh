#!/usr/bin/env bash
set -euo pipefail
POLICY_PATH="${1:?Usage: $0 <policy_path> <env_type> <task_name> <output_dir> [n_episodes]}"
ENV_TYPE="${2:-libero}"
TASK_NAME="${3:-libero_object}"
OUT_DIR="${4:-lerobot/outputs/eval_run}"
N_EPISODES="${5:-10}"
export MUJOCO_GL=egl TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=1
lerobot-eval --policy.path="$POLICY_PATH" --env.type="$ENV_TYPE" --env.task="$TASK_NAME" --eval.n_episodes="$N_EPISODES" --output_dir="$OUT_DIR"
