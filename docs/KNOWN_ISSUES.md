# Known Issues & Fixes

1. **Video Decoding Crash (`torchcodec`):** Crashed at step `18,383 / 50,000` with `decode_av_frame` packet error. **Fix:** `--dataset.video_backend=pyav`.
2. **Invalid `--eval_freq=0` Flag:** `lerobot` `0.7.1` uses `env_eval_freq`. **Fix:** Removed `--eval_freq=0`.
3. **Missing `diffusers` Package:** Diffusion Policy failed on init after ACT finished. **Fix:** `pip install -e ".[diffusion]"`.
4. **Shared Workstation Disk & Git Isolation:** Routed `HF_HOME=~/sprint_dec26/hf_cache`, saved every `25,000` steps, and configured local Git identity as `Templav`.

### 5. Diffusion Policy Step-9,081 CUDA/CPU Stream Mismatch (`--num_workers=0`)
- **Symptom:** `RuntimeError: Event device type CUDA does not match blocking stream's device type CPU.` at step `9,081` (~18% of 50K Diffusion Policy run).
- **Root Cause:** Multi-worker DataLoader `pin_memory` async CUDA stream synchronization conflict on image+state batches.
- **Fix:** Relaunched with `--num_workers=0` so DataLoader collation runs on the main process.

## 2026-12-06 to 2026-12-07 — Video Codec, DataLoader & CLI Fixes

### 1. Broken / Unplayable H.264 Rollout Videos in Web Browsers & GitHub
* **Symptom:** Raw `.mp4` rollout videos from `lerobot-eval` failed to play inline on GitHub or showed corrupted frames/streams.
* **Root Cause:** Default video encoder output lacked web-compatible `yuv420p` pixel format and `faststart` moov atom placement.
* **Fix:** Re-encoded curated clips with `ffmpeg -y -err_detect ignore_err -i <in.mp4> -vf "scale=640:-2" -c:v libx264 -crf 28 -pix_fmt yuv420p -movflags +faststart <out.mp4>` and generated 2-pass palette GIF previews in `assets/gifs/`.

### 2. PyTorch DataLoader + FFmpeg / PyAV Multiprocessing Deadlock
* **Symptom:** `lerobot-train` hung indefinitely during dataset loading on `lerobot/libero` when using multiple DataLoader workers.
* **Root Cause:** Forked worker processes deadlocked against internal FFmpeg/PyAV threading and HuggingFace tokenizer parallelism.
* **Fix:** Enforced `--num_workers=0`, `--dataset.video_backend=pyav`, `TOKENIZERS_PARALLELISM=false`, and `OMP_NUM_THREADS=1` in `scripts/train_smolvla.sh`.

### 3. Headless MuJoCo Rendering Failure (`GLX` / Display Error)
* **Symptom:** Evaluation and simulation rollouts failed when run inside detached `tmux` or SSH sessions without an active X11 display.
* **Root Cause:** MuJoCo defaulted to GLX instead of headless EGL offscreen rendering.
* **Fix:** Exported `MUJOCO_GL=egl` across all training and evaluation scripts (`scripts/train_smolvla.sh`, `scripts/eval_policy.sh`).

### 4. `lerobot-train` / `lerobot-eval` CLI Validation & `repo_id` Errors
* **Symptom:** Training/evaluation commands exited immediately on invalid policy/dataset CLI flags or missing local/hub `repo_id` formatting.
* **Root Cause:** LeRobot draccus config parser requires exact dot-path flags (`--policy.type=smolvla`, `--policy.pretrained_path=lerobot/smolvla_base`, `--dataset.repo_id=lerobot/libero`, `--policy.push_to_hub=false`).
* **Fix:** Standardized all invocation flags inside `scripts/train_smolvla.sh` and `scripts/eval_policy.sh` to prevent manual CLI typos.

### 5. `AlohaInsertion-v0` Reward-3 Alignment Plateau (50-Demo Regime)
* **Symptom:** Both ACT and Diffusion Policy consistently grasped the peg and aligned it near the socket (`reward 3`) but struggled to consistently complete tight peg insertion (`reward 4`) across 50 evaluation episodes.
* **Root Cause:** High precision tolerance in bimanual peg insertion combined with compounding covariate shift on a small 50-demonstration dataset (`aloha_sim_insertion_human`).
* **Fix:** Documented as a baseline benchmark limitation in `docs/RESULTS.md` and `README.md`, with pass/fail progression clips preserved for comparison.

### 6. SmolVLA Backward Pass Crash (`CUBLAS_STATUS_NOT_SUPPORTED`)
* **Symptom:** Overnight SmolVLA fine-tuning (`lerobot/libero`) crashed at step ~1150 during `loss.backward()` with `RuntimeError: CUDA error: CUBLAS_STATUS_NOT_SUPPORTED when calling cublasGemmStridedBatchedEx(... CUDA_R_32F ... CUBLAS_GEMM_DEFAULT_TENSOR_OP)`.
* **Root Cause:** cuBLAS rejected a strided batched `fp32` tensor-op GEMM kernel path on RTX 4090 under default TF32 matmul settings.
* **Fix:** Set `NVIDIA_TF32_OVERRIDE=0` in the SmolVLA training environment and relaunched in `tmux` (`smolvla_r1`), verifying stable training past step 1150.

### 6. SmolVLA Backward Pass Crash (`CUBLAS_STATUS_NOT_SUPPORTED` -> `tensor does not have a device`)
* **Symptom 1 (Fixed):** Initial SmolVLA fine-tuning (`lerobot/libero`) crashed at step ~1150 during `loss.backward()` with `RuntimeError: CUDA error: CUBLAS_STATUS_NOT_SUPPORTED when calling cublasGemmStridedBatchedEx(... CUDA_R_32F ... CUBLAS_GEMM_DEFAULT_TENSOR_OP)`.
* **Fix 1:** Added `export NVIDIA_TF32_OVERRIDE=0` and lowered `--save_freq=1000` in `scripts/train_smolvla.sh`. Confirmed training cleared step 1150 cleanly.
* **Symptom 2 (Open / Investigating):** Relaunched run (`smolvla_libero_object_10k_r1.log`, started `2026-12-07 13:14:56`) reached step `1483/10000` (`loss: 0.537`, `7.93 GB` VRAM) before failing at `~13:32:23` inside `lerobot_train.py:279` (`accelerator.backward(loss)`) with `RuntimeError: tensor does not have a device`.
* **Next Step:** Inspect frozen-parameter / `accelerate` precision interaction (`freeze_vision_encoder=true`, `train_expert_only=true`) and re-test once the RTX 4090 slot clears.

### 7. SmolVLA Step ~1774 Backward Crash (`CUDAStream.h:67` Non-CUDA Stream)
* **Symptom:** `smolvla_libero_object_10k_r2.log` passed step `1483` and reached `~1774/10000` (`loss: 0.524` at step 1600, `7.93 GB` model VRAM) before aborting (`Aborted (core dumped)`) with:
  `Expected stream_.device_type() == DeviceType::CUDA to be true, but got false.` (`CUDAStream.h:67` inside `torch::autograd::InputBuffer::add`).
* **Status:** Checkpoint `001000` (`last -> 001000`) is saved and exported in `exports/smolvla_libero_object_20261210_135621.tar.gz` (`1.1 GB`). Resuming beyond step `1774` requires isolating which tensor/gradient path passes a non-CUDA `c10::Stream` into `InputBuffer::add`.
