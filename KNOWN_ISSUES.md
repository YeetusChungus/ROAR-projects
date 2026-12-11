# Known Issues & Constraints (`KNOWN_ISSUES.md`)

## 1. Gated Tokenizer Repository (`google/paligemma-3b-pt-224`)
- `PI05Policy` preprocessor setup downloads tokenizer files from `google/paligemma-3b-pt-224`.
- Missing token acceptance or an unset `HF_TOKEN` inside a shell or `tmux` subshell causes HTTP `401` errors.

## 2. `lerobot-eval` Admission Checks on 2-Camera `libero_object` (`lerobot/src/lerobot/envs/utils.py`)
`validate_checkpoint()` checks checkpoint `input_features` against the simulator descriptor before policy rollouts start:
- **Missing `observation.images.right_wrist_0_rgb`:** LIBERO provides two camera streams (`image` and `image2`, mapped to `base_0_rgb` and `left_wrist_0_rgb`). `--policy.empty_cameras=1` only exempts keys named `observation.images.empty_camera_<i>`, raising `ValueError: Checkpoint feature missing from the simulator (check --rename_map): observation.images.right_wrist_0_rgb` even though `modeling_pi05.py:1432` handles missing camera keys during forward inference.
- **State dimension mismatch (`observation.state`):** `pi05` expects a 32-dim padded state vector `(32,)`, whereas LIBERO exposes an 8-DOF state vector `(8,)`, raising `ValueError: Checkpoint feature shape mismatch for observation.state: expected (32,), got (8,)`.
- **Clean upstream `lerobot`:** Temporary test edits to `lerobot/src/lerobot/envs/utils.py` were reverted (`git -C lerobot checkout -- src/lerobot/envs/utils.py`).

## 3. Shared Workstation Hygiene (`EPD-2100000736`)
- Multiple tasks and users share account `imran`. Inspect `tmux` sessions (`tmux list-panes`, `tmux capture-pane`) before terminating sessions such as `g1_lab_train`.
