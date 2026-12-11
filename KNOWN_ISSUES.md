# Known Issues & Constraints (KNOWN_ISSUES.md)

1. **Gated Tokenizer (`google/paligemma-3b-pt-224`):** Requires license acceptance and a valid `HF_TOKEN` exported in the shell and `tmux` subshell; missing token causes HTTP `401`.
2. **`lerobot-eval` 2-Camera LIBERO Validation (`lerobot/src/lerobot/envs/utils.py`):**
   - LIBERO emits two camera streams (`image` and `image2`, mapped to `base_0_rgb` and `left_wrist_0_rgb`), while `pi05` expects `observation.images.right_wrist_0_rgb` (`--policy.empty_cameras=1` only exempts `empty_camera_<i>` keys).
   - `pi05` expects `observation.state` shape `(32,)` while LIBERO provides `(8,)`.
   - Any temporary test patch to `lerobot/src/lerobot/envs/utils.py` was reverted (`git -C lerobot checkout -- src/lerobot/envs/utils.py`).
3. **Shared Host (`EPD-2100000736`):** Do not kill unrelated sessions such as `g1_lab_train` without verifying pane ownership first.
