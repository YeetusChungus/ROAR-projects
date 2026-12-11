# SUTD-ROAR Task 5 — Complete Intern Handover Deep Dive

## 1. Mission, Context & Why This Task Exists
Task 5 establishes a reproducible Vision-Language-Action (VLA) fine-tuning and benchmarking pipeline at SUTD ROAR Lab using **Hugging Face LeRobot** and the **LIBERO** manipulation benchmark.

The core engineering challenge is adapting large, multi-billion-parameter generalist robot policies—specifically **pi0.5 (`lerobot/pi05_base`, 4.14 billion parameters)**—to run reliably on a single lab workstation equipped with an **NVIDIA GeForce RTX 4090 (24 GB VRAM)**. Prior to this sprint, smaller baselines such as **SmolVLA (`lerobot/smolvla_base`)** were benchmarked on `libero_object`. Task 5 proves that pi0.5 can be fine-tuned end-to-end on the lab GPU in under 10 minutes using Parameter-Efficient Fine-Tuning (LoRA), documents the exact memory and sensor-mapping configuration required, and isolates the exact code-level blockers preventing out-of-the-box `lerobot-eval` rollouts on 2-camera LIBERO environments.

## 2. Workstation Architecture, Shared-Host Hygiene & `/data` Storage Rules
All work runs on the shared lab workstation `EPD-2100000736` under the shared account `imran`.

| Component | Specification / Path | Why It Matters |
| :--- | :--- | :--- |
| **GPU** | NVIDIA GeForce RTX 4090 (`24,564 MiB` VRAM) | Hard ceiling for model weights + activations + optimizer states. |
| **Driver / CUDA** | Driver `580.196.07` / CUDA `13.0` | Verified with PyTorch `2.15.0+cu132` and PEFT `0.22.0`. |
| **Project Root** | `/data/projects/sprint_dec26/task5_policy_bench` | All code, logs, checkpoints, and exports live here. |
| **HF / Package Caches** | `/data/hf_cache`, `/data/cache/uv`, `/data/cache/pip` | **Critical:** `/home` has limited quota. Downloading `pi05_base` or `lerobot/libero` to `~/.cache` will fill `/home` and crash jobs. |

**Mandatory Environment Variables (set in every shell and `tmux` subshell):**
```bash
export HF_HOME=/data/hf_cache
export HUGGINGFACE_HUB_CACHE=/data/hf_cache/hub
export UV_CACHE_DIR=/data/cache/uv
export PIP_CACHE_DIR=/data/cache/pip
export MUJOCO_GL=egl
export TOKENIZERS_PARALLELISM=false
Shared Workstation Rule: Other lab members run jobs under imran. Never kill unfamiliar tmux sessions (for example, g1_lab_train belongs to Unitree G1 / Isaac Lab work) without first inspecting them via tmux list-panes -t <session> and tmux capture-pane -pt <session> -S -20.

## 3. Environment Setup & Gated Tokenizer Authentication
The `lerobot` Conda environment (`/home/imran/miniconda3/envs/lerobot`) is exported to `environment.yml`. Two setup details will immediately break a fresh run if missed:

1. **`peft` Dependency:** Passing `--policy.use_peft=true` requires `peft>=0.13.0` (verified at `0.22.0`). Without it, `lerobot-train` fails during policy initialization.
2. **Gated PaliGemma Tokenizer (`google/paligemma-3b-pt-224`):** `lerobot/pi05_base` uses the PaliGemma-3B VLM backbone and downloads its tokenizer from `google/paligemma-3b-pt-224`, which is a **gated Hugging Face repository**.
   - **Symptom if missed:** HTTP `401 Unauthorized` during `tokenizer_processor` setup.
   - **Fix:** Accept Google's license on Hugging Face, generate a read token, log in via `hf auth login --token "$HF_TOKEN"`, and **explicitly pass `HF_TOKEN="$HF_TOKEN"` inside `tmux new -d` commands** so detached subshells inherit authentication.

## 4. Memory Engineering: Fitting 4.14B pi0.5 into 9.16 GB VRAM
A naive full fine-tune of `lerobot/pi05_base` (`4,144,757,520` parameters) cannot fit on a 24 GB RTX 4090: in FP32, weights alone take ~16.6 GB, gradients add ~16.6 GB, and AdamW first/second moments add ~33.2 GB (**~66+ GB before activations**).

| Technique | Flag | Effect on Memory & Speed |
| :--- | :--- | :--- |
| **LoRA (PEFT)** | `--policy.use_peft=true` | Freezes the 4.14B base weights and trains only **`1,352,704` LoRA parameters (~0.033%)**, eliminating ~99.97% of gradient and optimizer-state memory. |
| **BFloat16 Precision** | `--policy.dtype=bfloat16` | Halves base weight and activation footprint vs. FP32 while preserving dynamic range. |
| **Gradient Checkpointing** | `--policy.gradient_checkpointing=true` | Discards intermediate forward activations and recomputes them during backward pass. |
| **Micro-Batch Size = 1** | `--batch_size=1` | Minimizes peak activation memory per step. |

**Result:** Peak steady-state VRAM dropped to **`9.16 GB`** (`mem_gb:9.16`), leaving over 15 GB of headroom on the RTX 4090 while maintaining **`3.80 step/s`** (`0.263 s/step`).

## 5. Sensor & Camera Alignment (`lerobot/libero` -> `pi05_base`)
`lerobot/pi05_base` was pretrained with **three** RGB camera slots: `observation.images.base_0_rgb`, `observation.images.left_wrist_0_rgb`, and `observation.images.right_wrist_0_rgb`.

However, `lerobot/libero` (`273,465` frames, `1,693` episodes, decoded with `--dataset.video_backend=pyav`) only provides **two** camera streams: `observation.images.image` (third-person agent view) and `observation.images.image2` (wrist view).

- **`--rename_map`:** Maps `observation.images.image` -> `observation.images.base_0_rgb` and `observation.images.image2` -> `observation.images.left_wrist_0_rgb`.
- **`--policy.empty_cameras=1`:** Instructs `PI05Policy` (`lerobot/src/lerobot/policies/pi05/modeling_pi05.py:1432`) to detect `missing_img_keys` and dynamically synthesize an empty/masked image tensor for the missing third camera slot (`right_wrist_0_rgb`) during the forward pass.

## 6. Two-Stage Training Methodology & Confirmed Results
- **Stage 1 — 100-Step Smoke Test (`pi05_lora_smoke`):** Completed in `26s` at `3.73 step/s`; verified `pyav` decoding, `HF_TOKEN` auth, LoRA injection, and `checkpoints/000100` (`last`).
- **Stage 2 — 2,000-Step Fine-Tune (`pi05_lora_2k`):** Completed in `08:46` at `3.80 step/s` (`0.263 s/step`, `data_s: 0.006`, `updt_s: 0.256`, `mem_gb: 9.16`).

| Step | Loss | Grad Norm (`grdn`) | Learning Rate (`lr`) | VRAM (`mem_gb`) |
| :--- | :--- | :--- | :--- | :--- |
| `800` | `0.412` | `0.181` | `1.9e-05` | `9.16 GB` |
| `1000` (ckpt) | `0.411` | `0.215` | `1.5e-05` | `9.16 GB` |
| `1200` | `0.397` | `0.221` | `1.2e-05` | `9.16 GB` |
| `1400` | `0.386` | `0.230` | `8.7e-06` | `9.16 GB` |
| `1600` | `0.410` | `0.245` | `5.8e-06` | `9.16 GB` |
| `1800` | `0.362` | `0.234` | `3.8e-06` | `9.16 GB` |
| `2000` (ckpt) | `0.373` | `0.232` | `2.7e-06` | `9.16 GB` |

- **Saved Artifacts:** Checkpoints `001000` and `002000` (`last`); export bundle `exports/pi05_lora_2k_20261211_151910.tar.gz` (`20 MB`).
- **Prior Baseline Reference (`SmolVLA`):** Step-1000 `SmolVLA` checkpoint evaluated on `libero_object` (`n_episodes=10`, `batch_size=1`) recorded `0.0%` observed success (`outputs/eval/2026-12-10/13-59-04_libero_smolvla`).

## 7. Deep-Dive Root Cause Analysis: Why `lerobot-eval` Blocks on 2-Camera LIBERO
When evaluating `lerobot/outputs/pi05_lora_2k/checkpoints/002000/pretrained_model` via `lerobot-eval` on `libero_object`, the script halts before running episode rollouts inside `validate_checkpoint()` (`lerobot/src/lerobot/scripts/lerobot_eval.py:855` -> `lerobot/src/lerobot/envs/utils.py`).

### Blocker 1 — Missing Third Camera Key (`utils.py:205`)
- **Error:** `ValueError: Checkpoint feature missing from the simulator (check --rename_map): observation.images.right_wrist_0_rgb`
- **Cause:** `pretrained_model/config.json` retains `"observation.images.right_wrist_0_rgb"` in `input_features` (line 21) even though `"empty_cameras": 1` is saved (line 94). `validate_checkpoint()` only exempts keys named `observation.images.empty_camera_<i>`, even though `modeling_pi05.py:1432` handles missing camera keys at runtime.

### Blocker 2 — Proprioceptive State Dimension Mismatch (`utils.py:214`)
- **Error:** `ValueError: Checkpoint feature shape mismatch for observation.state: expected (32,), got (8,)`
- **Cause:** pi0.5 pads proprioceptive state vectors to `max_state_dim = 32`, whereas the LIBERO simulator descriptor exposes an 8-DOF state vector `(8,)`. For non-visual features, `validate_checkpoint()` enforces strict tuple equality (`tuple(expected.shape) == tuple(actual.shape)`).
- **Clean Upstream Policy:** A temporary diagnostic edit to `utils.py` confirmed Blocker 1 leads directly into Blocker 2 and was reverted (`git -C lerobot checkout -- src/lerobot/envs/utils.py`) so upstream `lerobot` stays clean.

## 8. Roadmap for Incoming Interns (Next Steps)
1. **Unblock `lerobot-eval` on 2-Camera LIBERO (Priority 1):** Update `validate_checkpoint()` (or add a LIBERO-to-pi0.5 `env_preprocessor` step) so missing camera keys are permitted when `empty_cameras >= 1` and 8-DOF `observation.state` is zero-padded to `(32,)` before admission validation. Run 10-50 episode rollouts across `libero_object`, `libero_spatial`, and `libero_goal`.
2. **Scale Training Horizon & Sweep Hyperparameters (Priority 2):** Scale from 2,000 steps (`epch: 0.01`) to 10,000-20,000 steps (approx. 45-90 minutes on the RTX 4090) or increase effective batch size via gradient accumulation, and compare success rates directly against `SmolVLA`.
3. **Transfer Pipeline to ROAR Lab Embodiments (Priority 3):** Reuse the `/data` cache layout, `environment.yml`, `--rename_map` pattern, and `9.16 GB` LoRA memory profile to fine-tune pi0.5 on custom lab robot datasets.
