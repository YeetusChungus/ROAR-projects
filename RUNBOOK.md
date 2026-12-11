# Execution Runbook (`RUNBOOK.md`)

Run all commands from `/data/projects/sprint_dec26/task5_policy_bench` with the `lerobot` Conda environment active and `/data` cache variables set.

## 1. 100-Step Smoke Test (`pi05_lora_smoke`)

```bash
cd /data/projects/sprint_dec26/task5_policy_bench
tmux kill-session -t pi05_lora_smoke 2>/dev/null || true
rm -rf lerobot/outputs/pi05_lora_smoke

tmux new -d -s pi05_lora_smoke "
  source /home/imran/miniconda3/etc/profile.d/conda.sh &&
  conda activate lerobot &&
  export HF_HOME=/data/hf_cache HUGGINGFACE_HUB_CACHE=/data/hf_cache/hub HF_TOKEN=\"\$HF_TOKEN\" MUJOCO_GL=egl TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=1 NVIDIA_TF32_OVERRIDE=0 &&
  lerobot-train \
    --policy.path=lerobot/pi05_base \
    --policy.use_peft=true \
    --policy.gradient_checkpointing=true \
    --policy.dtype=bfloat16 \
    --policy.empty_cameras=1 \
    --policy.push_to_hub=false \
    --dataset.repo_id=lerobot/libero \
    --dataset.video_backend=pyav \
    --rename_map='{\"observation.images.image\": \"observation.images.base_0_rgb\", \"observation.images.image2\": \"observation.images.left_wrist_0_rgb\"}' \
    --num_workers=0 \
    --batch_size=1 \
    --steps=100 \
    --save_freq=100 \
    --output_dir=lerobot/outputs/pi05_lora_smoke \
    --job_name=pi05_lora_smoke \
    --policy.device=cuda 2>&1 | tee logs/pi05_lora_smoke.log
"
```

## 2. 2,000-Step LoRA Fine-Tune (`pi05_lora_2k`)

```bash
cd /data/projects/sprint_dec26/task5_policy_bench
tmux kill-session -t pi05_lora_2k 2>/dev/null || true
rm -rf lerobot/outputs/pi05_lora_2k

tmux new -d -s pi05_lora_2k "
  source /home/imran/miniconda3/etc/profile.d/conda.sh &&
  conda activate lerobot &&
  export HF_HOME=/data/hf_cache HUGGINGFACE_HUB_CACHE=/data/hf_cache/hub HF_TOKEN=\"\$HF_TOKEN\" MUJOCO_GL=egl TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=1 NVIDIA_TF32_OVERRIDE=0 &&
  lerobot-train \
    --policy.path=lerobot/pi05_base \
    --policy.use_peft=true \
    --policy.gradient_checkpointing=true \
    --policy.dtype=bfloat16 \
    --policy.empty_cameras=1 \
    --policy.push_to_hub=false \
    --dataset.repo_id=lerobot/libero \
    --dataset.video_backend=pyav \
    --rename_map='{\"observation.images.image\": \"observation.images.base_0_rgb\", \"observation.images.image2\": \"observation.images.left_wrist_0_rgb\"}' \
    --num_workers=0 \
    --batch_size=1 \
    --steps=2000 \
    --save_freq=1000 \
    --output_dir=lerobot/outputs/pi05_lora_2k \
    --job_name=pi05_lora_2k \
    --policy.device=cuda 2>&1 | tee logs/pi05_lora_2k.log
"
```

## 3. Export Logs & Checkpoint Bundle

```bash
cd /data/projects/sprint_dec26/task5_policy_bench
PI05_EXPORT="exports/pi05_lora_2k_$(date +%Y%m%d_%H%M%S)"
mkdir -p "${PI05_EXPORT}"
cp -f logs/pi05_lora_2k.log logs/pi05_lora_smoke.log "${PI05_EXPORT}/"
python3 scripts/parse_metrics.py logs/pi05_lora_2k.log > "${PI05_EXPORT}/metrics_summary.txt" 2>/dev/null || true
if [ -d "lerobot/outputs/pi05_lora_2k/checkpoints/last" ]; then
  cp -rL lerobot/outputs/pi05_lora_2k/checkpoints/last "${PI05_EXPORT}/checkpoint_last"
fi
tar -czf "${PI05_EXPORT}.tar.gz" -C exports "$(basename "${PI05_EXPORT}")"
```

## 4. `libero_object` Evaluation Command (Blocked in `validate_checkpoint` — See `KNOWN_ISSUES.md`)

```bash
cd /data/projects/sprint_dec26/task5_policy_bench
export HF_HOME=/data/hf_cache HUGGINGFACE_HUB_CACHE=/data/hf_cache/hub MUJOCO_GL=egl TOKENIZERS_PARALLELISM=false
lerobot-eval \
  --policy.path=lerobot/outputs/pi05_lora_2k/checkpoints/002000/pretrained_model \
  --policy.empty_cameras=1 \
  --env.type=libero \
  --env.task=libero_object \
  --rename_map='{"observation.images.image": "observation.images.base_0_rgb", "observation.images.image2": "observation.images.left_wrist_0_rgb"}' \
  --eval.batch_size=1 \
  --eval.n_episodes=10 \
  --policy.device=cuda 2>&1 | tee logs/eval_pi05_lora_2k_libero_object.log
```
