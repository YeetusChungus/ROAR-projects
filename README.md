# SUTD-ROAR Task 5 — VLA Policy Fine-Tuning & Benchmarking (`lerobot/libero`)

Handover repository for benchmarking Vision-Language-Action (VLA) policies on `lerobot/libero` on workstation `EPD-2100000736` using an NVIDIA GeForce RTX 4090 (`24,564 MiB` VRAM, driver `580.196.07`, CUDA `13.0`) with caches redirected to `/data`.

## Handover Documents & Assets
- [SETUP.md](SETUP.md) — Conda environment (`lerobot`), `/data` cache paths, `peft` check, and gated `google/paligemma-3b-pt-224` authentication.
- [RUNBOOK.md](RUNBOOK.md) — Copy-paste commands for 100-step smoke test, 2,000-step `pi05` LoRA run, bundle export, and `libero_object` evaluation.
- [RESULTS.md](RESULTS.md) — Confirmed `pi05` LoRA metrics (`100`-step smoke and `2,000`-step run), `SmolVLA` reference, and evaluation/rollout status.
- [KNOWN_ISSUES.md](KNOWN_ISSUES.md) — Gated tokenizer auth, `lerobot-eval` 2-camera vs. 3-camera / state-dim checks, and shared host `tmux` hygiene.
- [NEXT_STEPS.md](NEXT_STEPS.md) — Follow-up work for incoming interns on `lerobot-eval` admission checks, longer training runs, and ROAR Lab embodiments.
- [docs/HANDOVER_DEEP_DIVE.md](docs/HANDOVER_DEEP_DIVE.md) — Detailed technical walkthrough of memory engineering, sensor alignment, evaluation blockers, and roadmap.
- [docs/PROGRESS_LOG.md](docs/PROGRESS_LOG.md) — Chronological sprint execution log.
- [SUTD-ROAR Task 5 Explainer Deck.pdf](SUTD-ROAR%20Task%205%20Explainer%20Deck.pdf) — Slide deck for sprint handover.
- [environment.yml](environment.yml) — Exported `lerobot` Conda environment specification.

## Headline `pi05` LoRA (`2,000`-Step) Summary
- **Policy:** `lerobot/pi05_base` (`4,144,757,520` total parameters, `1,352,704` LoRA learnable parameters, `bfloat16`, `gradient_checkpointing=true`, `empty_cameras=1`).
- **Dataset & Camera Mapping:** `lerobot/libero` (`273,465` frames, `1,693` episodes, `pyav` backend); `observation.images.image` -> `observation.images.base_0_rgb`, `observation.images.image2` -> `observation.images.left_wrist_0_rgb`.
- **Throughput & Memory:** `2,000` steps completed in `08:46` at `3.80 step/s` (`0.263 s/step`), `mem_gb: 9.16`, final step `2000` loss `0.373`.
- **Local Export Archive:** `exports/pi05_lora_2k_20261211_151910.tar.gz` (`20M`, ignored in Git; stored on `/data`).
