# SUTD-ROAR Task 5 — VLA Policy Fine-Tuning & Benchmarking (lerobot/libero)

Sprint handover repository for benchmarking Vision-Language-Action (VLA) policies on `lerobot/libero` using an NVIDIA GeForce RTX 4090 (24,564 MiB VRAM, CUDA 13.0) with caches on `/data`.

## Handover Files
- [SETUP.md](SETUP.md) — Environment, `/data` cache layout, `HF_TOKEN` / gated `google/paligemma-3b-pt-224`, and `peft`.
- [RUNBOOK.md](RUNBOOK.md) — Smoke test, 2,000-step `pi05` LoRA run, bundle export, and evaluation commands.
- [RESULTS.md](RESULTS.md) — Confirmed `pi05` LoRA (100-step smoke and 2,000-step run), `SmolVLA` reference, and videos.
- [KNOWN_ISSUES.md](KNOWN_ISSUES.md) — Gated tokenizer auth, `lerobot-eval` 2-camera vs. 3-camera / state-dim checks, and shared host hygiene.
- [NEXT_STEPS.md](NEXT_STEPS.md) — Follow-up evaluation, training scale-up, and PDF deck / video attachment.
- [environment.yml](environment.yml) — Exported `lerobot` Conda environment.

## Headline Run Summary (pi05 LoRA 2k)
- **Model:** `lerobot/pi05_base` (4,144,757,520 total params, 1,352,704 LoRA learnable params, `bfloat16`, `gradient_checkpointing=true`, `empty_cameras=1`).
- **Dataset & Mapping:** `lerobot/libero` (273,465 frames, 1,693 episodes), `observation.images.image` -> `observation.images.base_0_rgb`, `observation.images.image2` -> `observation.images.left_wrist_0_rgb`.
- **Training Metrics:** 2,000 steps in `08:46` at `3.80 step/s` (`0.263 s/step`), `mem_gb: 9.16`, final step `2000` loss `0.373`.
- **Export Bundle:** `exports/pi05_lora_2k_20261211_151910.tar.gz` (20M, local under `exports/`).
