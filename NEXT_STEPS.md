# Next Steps (`NEXT_STEPS.md`)

1. **Unblock `lerobot-eval` on 2-Camera LIBERO Suites:** Address `right_wrist_0_rgb` admission when `empty_cameras >= 1` and pad 8-DOF `observation.state` to `(32,)` before or during `validate_checkpoint()` / environment preprocessing, then evaluate `lerobot/outputs/pi05_lora_2k/checkpoints/002000/pretrained_model` across `libero_object`, `libero_spatial`, and `libero_goal`.
2. **Scale LoRA Training Steps & Compare Against `SmolVLA`:** Run longer training horizons beyond `2,000` steps (`epch: 0.01` at `batch_size=1` on `273,465` frames) and compare rollout success rates against `SmolVLA` under identical settings.
3. **Reuse Pipeline on ROAR Lab Embodiments:** Adapt the `/data` cache layout, `environment.yml`, `--rename_map` configuration, and `9.16 GB` LoRA memory profile to custom lab robot tasks.
