# Benchmark Results (`RESULTS.md`)

## `pi05` LoRA Fine-Tuning Runs (`lerobot/pi05_base` on `lerobot/libero`)

| Metric | 100-Step Smoke (`pi05_lora_smoke`) | 2,000-Step Fine-Tune (`pi05_lora_2k`) |
| :--- | :--- | :--- |
| **Base Model** | `lerobot/pi05_base` (`4,144,757,520` total params) | `lerobot/pi05_base` (`4,144,757,520` total params) |
| **Trainable LoRA Params** | `1,352,704` (`use_peft=true`) | `1,352,704` (`use_peft=true`) |
| **Precision & Batch** | `bfloat16`, `gradient_checkpointing=true`, `batch_size=1` | `bfloat16`, `gradient_checkpointing=true`, `batch_size=1` |
| **Dataset** | `lerobot/libero` (`273,465` frames, `1,693` episodes, `pyav`) | `lerobot/libero` (`273,465` frames, `1,693` episodes, `pyav`) |
| **Camera Mapping** | `image` -> `base_0_rgb`, `image2` -> `left_wrist_0_rgb`, `empty_cameras=1` | `image` -> `base_0_rgb`, `image2` -> `left_wrist_0_rgb`, `empty_cameras=1` |
| **Throughput & Duration** | `3.73 step/s` (`26s`) | `3.80 step/s` (`0.263 s/step`, `08:46`) |
| **Steady-State VRAM** | Smoke verified (`000100` saved) | `9.16 GB` (`mem_gb:9.16`) |
| **Final Logged Loss** | Smoke validation run | `0.373` at step `2000` (`lr: 2.7e-06`, `grdn: 0.232`) |
| **Checkpoints & Export** | `lerobot/outputs/pi05_lora_2k` excluded; `000100` (`last`) | `checkpoints/001000`, `checkpoints/002000` (`last`), `exports/pi05_lora_2k_20261211_151910.tar.gz` (`20M`) |

## Prior Baseline Reference (`SmolVLA` Step-1000 on `libero_object`)
- **Recorded Result:** `0.0%` observed success rate (`n_episodes=10`, `batch_size=1`) from checkpoint `lerobot/outputs/smolvla_libero_object/checkpoints/001000/pretrained_model` (`outputs/eval/2026-12-10/13-59-04_libero_smolvla`).

## Evaluation Rollouts & Videos
- `lerobot-eval` on `pi05_lora_2k` (`outputs/eval/2026-12-11/15-30-54_libero_pi05`) stopped in `validate_checkpoint()` before running rollouts; see [KNOWN_ISSUES.md](KNOWN_ISSUES.md).
- Any local rollout videos or GIFs remain on `/data` (`outputs/` and `exports/`) and are excluded from Git tracking.
