#!/usr/bin/env bash
set -euo pipefail

LOG_FILE="${1:-logs/smolvla_libero_object_10k_r2.log}"
OUT_DIR="${2:-lerobot/outputs/smolvla_libero_object}"
STATUS_LOG="logs/smolvla_r2_watchdog.log"
PROGRESS_DOC="docs/PROGRESS_LOG.md"
POLL_SEC="${3:-60}"

mkdir -p logs docs

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Watchdog started for ${LOG_FILE}" | tee -a "${STATUS_LOG}"

last_ckpt=""
logged_1000=0
logged_1500=0

while true; do
  ts="$(date '+%Y-%m-%d %H:%M:%S')"
  pid="$(pgrep -f "lerobot-train.*smolvla" | head -n 1 || true)"
  vram="$(nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits | head -n 1 || echo "N/A, N/A")"
  last_metric="$(grep -E "step:[0-9K]+" "${LOG_FILE}" 2>/dev/null | tail -n 1 || true)"
  last_tqdm="$(tr '\r' '\n' < "${LOG_FILE}" 2>/dev/null | grep -E "Training:.*10000" | tail -n 1 || true)"

  echo "[${ts}] pid=${pid:-none} vram_util=${vram} | ${last_tqdm:-no_tqdm}" >> "${STATUS_LOG}"

  # Detect newly saved checkpoint
  latest_ckpt="$(find "${OUT_DIR}/checkpoints" -maxdepth 1 -mindepth 1 -type d 2>/dev/null | sort | tail -n 1 || true)"
  if [[ -n "${latest_ckpt}" && "${latest_ckpt}" != "${last_ckpt}" ]]; then
    last_ckpt="${latest_ckpt}"
    echo "[${ts}] Checkpoint detected: ${last_ckpt}" | tee -a "${STATUS_LOG}"
    cat << EOM >> "${PROGRESS_DOC}"

### ${ts} — SmolVLA Checkpoint Saved (\`$(basename "${last_ckpt}")\`)
* Saved checkpoint at \`${last_ckpt}\`.
* Latest metric: \`${last_metric:-N/A}\`
* GPU usage (MiB, %): \`${vram}\`
EOM
  fi

  # Detect clearing step 1000 and step 1500 (past prior step-1483 crash)
  step_num="$(echo "${last_tqdm}" | sed -n 's/.*|[[:space:]]*\([0-9]\+\)\/10000.*/\1/p' | tail -n 1 || true)"
  if [[ -n "${step_num}" ]]; then
    if (( step_num >= 1000 && logged_1000 == 0 )); then
      logged_1000=1
      cat << EOM >> "${PROGRESS_DOC}"

### ${ts} — SmolVLA Milestone: Step ${step_num}/10000
* Cleared step 1000 (\`${last_tqdm}\`).
* Latest metric: \`${last_metric:-N/A}\`
EOM
    fi
    if (( step_num >= 1500 && logged_1500 == 0 )); then
      logged_1500=1
      cat << EOM >> "${PROGRESS_DOC}"

### ${ts} — SmolVLA Milestone: Cleared Previous Crash Point (Step ${step_num}/10000)
* Training progressed past step 1483 without hitting \`RuntimeError: tensor does not have a device\`.
* Latest metric: \`${last_metric:-N/A}\`
EOM
    fi
  fi

  # Exit when training process stops and summarize final state
  if [[ -z "${pid}" ]]; then
    summary="$(python3 scripts/parse_metrics.py "${LOG_FILE}" 2>/dev/null || echo "Parser unavailable")"
    if grep -qE "Traceback|RuntimeError|Error:" "${LOG_FILE}" 2>/dev/null; then
      err_tail="$(tail -n 15 "${LOG_FILE}")"
      echo "[${ts}] Training exited with ERROR." | tee -a "${STATUS_LOG}"
      cat << EOM >> "${PROGRESS_DOC}"

### ${ts} — SmolVLA Run Stopped with Error
* Last progress: \`${last_tqdm:-N/A}\`
* Summary:
${summary}
\`\`\`text
${err_tail}
\`\`\`
EOM
    else
      echo "[${ts}] Training finished cleanly." | tee -a "${STATUS_LOG}"
      cat << EOM >> "${PROGRESS_DOC}"

### ${ts} — SmolVLA 10k Training Completed
* Final progress: \`${last_tqdm:-N/A}\`
* Summary:
${summary}
EOM
    fi
    break
  fi

  sleep "${POLL_SEC}"
done
