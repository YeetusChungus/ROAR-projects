# Known Issues & Fixes

1. **Video Decoding Crash (`torchcodec`):** Crashed at step `18,383 / 50,000` with `decode_av_frame` packet error. **Fix:** `--dataset.video_backend=pyav`.
2. **Invalid `--eval_freq=0` Flag:** `lerobot` `0.7.1` uses `env_eval_freq`. **Fix:** Removed `--eval_freq=0`.
3. **Missing `diffusers` Package:** Diffusion Policy failed on init after ACT finished. **Fix:** `pip install -e ".[diffusion]"`.
4. **Shared Workstation Disk & Git Isolation:** Routed `HF_HOME=~/sprint_dec26/hf_cache`, saved every `25,000` steps, and configured local Git identity as `Templav`.

### 5. Diffusion Policy Step-9,081 CUDA/CPU Stream Mismatch (`--num_workers=0`)
- **Symptom:** `RuntimeError: Event device type CUDA does not match blocking stream's device type CPU.` at step `9,081` (~18% of 50K Diffusion Policy run).
- **Root Cause:** Multi-worker DataLoader `pin_memory` async CUDA stream synchronization conflict on image+state batches.
- **Fix:** Relaunched with `--num_workers=0` so DataLoader collation runs on the main process.
