# Task 5 Progress Log

- **2026-12-05 17:04** — Completed 200-step ACT sanity test on ALOHA (mem_gb=2.09); verified lerobot 0.7.1
- **2026-12-05 17:22** — Configured HTTPS remotes and verified dual-repo logging
- **2026-12-05 17:22** — Configured HTTPS remotes (personal=Templav, group=YeetusChungus) and verified dual-repo logging
- **2026-12-05 17:26** — Started weekend_queue.sh (ACT + Diffusion 50k steps each) in tmux task5_weekend with VRAM logging
- **2026-12-06 06:32** — Verified 200-step ACT with --dataset.video_backend=pyav (mem_gb=2.09); launched weekend_queue.sh in tmux task5_weekend
- **2026-12-06 06:57** — ACT 50k run at ~70% (~35k steps), running faster than expected with pyav
- **2026-12-06 06:59** — ACT 50k training reached rollout evaluation (400-step episode cap); moving toward Diffusion Policy
- **2026-12-06 07:29** — Install diffusers, add run_aloha_queue.sh and task5_auto_logger.sh, update logs and README
- **2026-12-06 07:39** — Add ACT 50k configs, curated incident logs, and sample rollout video to portfolio
- [2026-12-06] Completed Diffusion Policy 50K training on AlohaInsertion-v0 (1:47:35, 7.75 step/s, final loss 0.112, 6.29 GB PyTorch VRAM / 11.80 GB sys peak) and 50-episode evaluation (12.0% success [6/50], avg_sum_reward 158.94, avg_max_reward 1.68).

## Session Log — ALOHA Rollout Audit & SmolVLA + LIBERO Launch

### 1. H.264 Stream Errors & Unplayable Rollout Videos
1. **Issue:** Rollout `.mp4` files failed to play in VLC over AnyDesk (`thread_get_buffer() failed`, `decode_slice_header error`, `no frame!`, and VA-API errors), while `AlohaInsertion-v0` rollouts mostly capped at reward `3` (grasping/alignment) instead of reward `4` (full insertion).
2. **How it was solved:** Audited streams with `ffprobe`, re-encoded readable videos using `ffmpeg -err_detect ignore_err -c:v libx264 -pix_fmt yuv420p -movflags +faststart`, played with `vlc --avcodec-hw=none`, saved sample clips to `assets/videos/`, and kept existing 50K ACT/Diffusion runs.
3. **Evaluation (Effort Level):** **Low–Medium** — Quick `ffprobe`/`ffmpeg` diagnosis, though auditing all rollout clips and episode indices took a few passes.

### 2. Missing `repo_id` Validation Error (`ValueError: 'repo_id' argument missing`)
1. **Issue:** Loading `--policy.pretrained_path=lerobot/smolvla_base` failed in `cfg.validate()` with `ValueError: 'repo_id' argument missing`.
2. **How it was solved:** Added `--policy.push_to_hub=false` and `--dataset.video_backend=pyav` to `lerobot-train`.
3. **Evaluation (Effort Level):** **Low** — Fixed immediately with one CLI flag.

### 3. Training Hang / Deadlock Around Step 1426 (`pt_data_pin`)
1. **Issue:** SmolVLA training stalled after step 1426 with `pt_data_pin` and DataLoader threads still alive and no checkpoints saved yet.
2. **How it was solved:** Killed the hung PID, removed the partial output directory, and relaunched with `--num_workers=0`, `OMP_NUM_THREADS=1`, and `--save_freq=2500`.
3. **Evaluation (Effort Level):** **Low–Medium** — Easy to diagnose via `ps` threads, but cost ~10–15 minutes of wall time and a full restart.

### 4. Unrecognized `--eval_freq=0` Flag Causing Immediate Exit
1. **Issue:** `lerobot-train` exited immediately with `unrecognized arguments: --eval_freq=0`.
2. **How it was solved:** Checked `lerobot-train --help`, removed `--eval_freq=0` and `--env.*` from the training command, and cleaned the partial output directory.
3. **Evaluation (Effort Level):** **Low** — Caught quickly from the log tail.

### 5. `lerobot-train: command not found` Inside `tmux` (`smolvla_l0`)
1. **Issue:** Running `lerobot-train` in the new `tmux` shell failed with `command not found` because the `lerobot` Conda environment was not activated.
2. **How it was solved:** Ran `source ~/miniconda3/etc/profile.d/conda.sh && conda activate lerobot` inside `tmux` before launching and detaching (`Ctrl+b`, then `d`).
3. **Evaluation (Effort Level):** **Low** — Trivial shell activation fix.
