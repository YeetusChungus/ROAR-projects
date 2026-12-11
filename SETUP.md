# Environment & Setup (SETUP.md)

## Workstation & Cache Paths
- **GPU:** NVIDIA GeForce RTX 4090 (24,564 MiB VRAM), Driver `580.196.07`, CUDA `13.0`.
- **Project Root:** `/data/projects/sprint_dec26/task5_policy_bench`
- **Cache Env Vars:**
  ```bash
  export HF_HOME=/data/hf_cache
  export HUGGINGFACE_HUB_CACHE=/data/hf_cache/hub
  export UV_CACHE_DIR=/data/cache/uv
  export PIP_CACHE_DIR=/data/cache/pip
Conda Environment & peft Check
Bash
source /home/imran/miniconda3/etc/profile.d/conda.sh
conda activate lerobot
python -c "import torch, peft; print('torch:', torch.__version__, 'cuda:', torch.cuda.is_available(), 'peft:', peft.__version__)"
Hugging Face Token for google/paligemma-3b-pt-224
lerobot/pi05_base requires accepting the license for gated google/paligemma-3b-pt-224 and setting HF_TOKEN in your shell and tmux subshells:

Bash
export HF_HOME=/data/hf_cache
export HF_TOKEN="hf_YOUR_TOKEN_HERE"
hf auth login --token "$HF_TOKEN"
