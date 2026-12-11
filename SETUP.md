# Environment & Setup (`SETUP.md`)

## Workstation & `/data` Cache Layout
All Task 5 runs execute on `EPD-2100000736` (NVIDIA GeForce RTX 4090, `24,564 MiB` VRAM, driver `580.196.07`, CUDA `13.0`) under `/data/projects/sprint_dec26/task5_policy_bench`.

Keep caches on `/data` so `/home` does not fill up during model or dataset downloads:

```bash
export HF_HOME=/data/hf_cache
export HUGGINGFACE_HUB_CACHE=/data/hf_cache/hub
export UV_CACHE_DIR=/data/cache/uv
export PIP_CACHE_DIR=/data/cache/pip
export MUJOCO_GL=egl
export TOKENIZERS_PARALLELISM=false
```

## Conda Environment & `peft` Verification
Activate `lerobot` and verify PyTorch, CUDA, and `peft` (`>=0.13.0` required for `--policy.use_peft=true`):

```bash
source /home/imran/miniconda3/etc/profile.d/conda.sh
conda activate lerobot
python -c "import torch, peft; print('torch:', torch.__version__, 'cuda:', torch.cuda.is_available(), 'peft:', peft.__version__)"
```

If `peft` is missing in an environment, install it via `uv`:

```bash
uv pip install --python "$(which python)" --no-deps --no-build-isolation -e ./lerobot
uv pip install --python "$(which python)" "peft>=0.13.0"
```

## Hugging Face Authentication (`google/paligemma-3b-pt-224`)
`lerobot/pi05_base` loads its tokenizer from the gated `google/paligemma-3b-pt-224` repository:

1. Accept the license for `google/paligemma-3b-pt-224` on Hugging Face.
2. Create a read token and authenticate with `/data/hf_cache` set:

```bash
export HF_HOME=/data/hf_cache
export HF_TOKEN="hf_YOUR_TOKEN_HERE"
hf auth login --token "$HF_TOKEN"
```

Always pass `HF_TOKEN="$HF_TOKEN"` explicitly inside `tmux new -d` subshells so detached sessions inherit credentials.
