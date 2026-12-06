# Environment Setup

## Hardware & Storage
- **GPU:** NVIDIA RTX 4090 (headless rendering via `MUJOCO_GL=egl`)
- **Hugging Face Cache (`HF_HOME`):** `~/sprint_dec26/hf_cache`
- **Project Workspace:** `~/sprint_dec26/task5_policy_bench`

## Conda Environments
1. **`lerobot` (Python 3.12)** — Used for ACT, Diffusion Policy, and SmolVLA:
   - `lerobot`: `0.7.1`
   - `mujoco`: `3.8.1`
   - `torch`: CUDA-enabled
2. **`openpi`** — Isolated environment for $\pi_{0.5}$ LoRA fine-tuning (avoids dependency conflicts with `lerobot`).

## Cached Datasets
- `lerobot/aloha_sim_insertion_human` (50 episodes, 25,000 frames)
- `lerobot/libero`
