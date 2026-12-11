# Benchmark Results (RESULTS.md)

## pi05 LoRA Runs (lerobot/pi05_base on lerobot/libero)
- **100-Step Smoke (`pi05_lora_smoke`):** `3.73 step/s`, completed in `26s`, saved `checkpoints/000100` (`last`), `4,144,757,520` total params / `1,352,704` LoRA params, `bfloat16`, `gradient_checkpointing=true`, `batch_size=1`.
- **2,000-Step Run (`pi05_lora_2k`):** `3.80 step/s` (`0.263 s/step`), completed in `08:46`, `mem_gb: 9.16`, final step `2000` loss `0.373`, saved `checkpoints/001000` and `checkpoints/002000` (`last`), exported `exports/pi05_lora_2k_20261211_151910.tar.gz` (`20M`).

## Prior SmolVLA Reference & Videos
- **SmolVLA Step-1000 (`libero_object`):** `0.0%` observed success rate (`n_episodes=10`, `batch_size=1`) in `outputs/eval/2026-12-10/13-59-04_libero_smolvla`.
- **Rollout Videos & Eval Dir:** `lerobot-eval` on `pi05_lora_2k` (`outputs/eval/2026-12-11/15-30-54_libero_pi05`) stopped during `validate_checkpoint` prior to rollout video generation; check `outputs/` and `exports/` for any local media files on `/data`.
