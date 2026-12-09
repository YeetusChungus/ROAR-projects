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

## 2026-12-06 to 2026-12-07 — Benchmark Execution, Video Audit & Repo Engineering

### 1. ALOHA Bimanual Insertion Baselines (`AlohaInsertion-v0`, 50K Steps)
* **ACT (50K steps, batch size 8):** Completed full training and evaluation at `2.09 GB` peak VRAM. Verified full peg insertion (`reward 4`) on `act_step40k_ep0_success.mp4`, while noting a multi-episode plateau at `reward 3` (grasp and mid-air alignment without clearing final peg insertion tolerances).
* **Diffusion Policy (50K steps, batch size 64):** Completed 50K training run (`11.80 GB` peak VRAM) and evaluation passes across checkpoints (`20K`, `40K`, `50K`). Captured progression clips showing early approach failure (`20K`) advancing to mid-air alignment (`40K`, `reward 3`), with `12–22%` full insertion reported in earlier summary runs and `0/50` in `diffusion_eval_50k` (additional success clip capture queued).

### 2. SmolVLA Fine-Tuning Launch (`LIBERO`, 10K Steps)
* **Configuration:** Launched `smolvla_base` fine-tuning on `lerobot/libero` (`batch_size=32`, `steps=10000`, `save_freq=2500`, `freeze_vision_encoder=true`, `train_expert_only=true`, `MUJOCO_GL=egl`, `--dataset.video_backend=pyav`, `--num_workers=0`) inside persistent `tmux` session `smolvla_l0`.
* **Live Telemetry (Step 1K checkpoint):** Verified steady convergence (`loss: 0.573`, `0.570 s/step`, `56 samples/s`, `7.93 GB` peak VRAM).

### 3. Reproducibility Tooling & Repository Restructure (`Templav/SUTD-ROAR-TASK5`)
* **Scripts & Environment:** Exported `environment.yml` (`conda env export --from-history`) and added reproducible CLI runners (`scripts/train_smolvla.sh`, `scripts/eval_policy.sh`) plus automated telemetry/eval parser (`scripts/parse_metrics.py`).
* **Documentation & Visuals:** Organized sprint logs into `docs/`, framed `README.md` around **Task 5 (SUTD-ROAR December Capability Sprint)** including **ACT**, **Diffusion Policy**, **SmolVLA**, and planned **pi0.5 (LoRA)** comparisons, and added compressed H.264 `yuv420p` MP4s (`assets/videos/`) alongside looping GIF previews (`assets/gifs/`).

### 2026-12-08 (15:30) — SmolVLA Triage & Code Inspection
* Confirmed `NVIDIA_TF32_OVERRIDE=0` resolved the step-1150 `CUBLAS_STATUS_NOT_SUPPORTED` failure; updated `scripts/train_smolvla.sh` with `NVIDIA_TF32_OVERRIDE=0` and `--save_freq=1000`.
* Traced second failure (`RuntimeError: tensor does not have a device` at step `1483/10000`, `2026-12-07 13:32:23`) to `accelerator.backward(loss)` in `lerobot_train.py:279` with `freeze_vision_encoder=true` and `train_expert_only=true`.
* Paused GPU re-test while RTX 4090 is occupied by Task 2 (`~10.4 GB` VRAM in use).

### 2026-12-09 (14:14) — SmolVLA `r2` Active Training & Watchdog Setup
* Verified GPU availability (`NVIDIA GeForce RTX 4090`, CUDA 13.0) and launched `smolvla_r2` in `tmux` (`logs/smolvla_libero_object_10k_r2.log`) with `NVIDIA_TF32_OVERRIDE=0` and `--save_freq=1000`.
* Dataset fetch (`457` files) completed at `14:09:41`; offline training (`10,000` steps, batch size `32`, `100M` learnable / `450M` total parameters) started at `14:10:04` and reached step `200` (`loss: 1.424`, `0.695 s/step`, `7.93 GB` model VRAM) at `14:12:24`.
* Added `scripts/autolog_smolvla.sh` and started `smolvla_autolog` in `tmux` to poll VRAM, checkpoints, and milestones (`step 1000`, `step 1500+`) into `docs/PROGRESS_LOG.md`.
