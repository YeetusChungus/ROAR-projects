# Setup — Task 1

Tested on the shared Ubuntu workstation (RTX 4090 24 GB, CUDA 12.8, driver >= 545). MuJoCo playback and metrics also run on CPU on a Windows or Ubuntu laptop.

## Workstation prep

Check the GPU driver and free disk space (need at least 30 GB free):

```bash
nvidia-smi
df -h ~
```

Create folders and the shared install log:

```bash
mkdir -p ~/sprint_dec26/task1_retargeting/{data/seed/bvh,logs,out/soma_g1,out/gmr_g1,out/curobo_g1,videos/side_by_side}
mkdir -p ~/sprint_dec26/{hf_cache,shared}
touch ~/sprint_dec26/shared/INSTALL_LOG.md
```

Add the shared cache exports to `~/.bashrc` once:

```bash
export HF_HOME=~/sprint_dec26/hf_cache
export OMNI_KIT_ACCEPT_EULA=YES
```

Install the two approved apt packages if missing:

```bash
sudo apt install -y git-lfs python3.12-tk
git lfs install
```

Before any `pip install` on the shared account, run:

```bash
export PYTHONNOUSERSITE=1
unset PYTHONPATH
export PIP_CONFIG_FILE=/dev/null
```

Note: `soma-retargeter/` includes a `.python-version` file that triggers `pyenv`. Inside repo folders, call `$CONDA_PREFIX/bin/python` instead of bare `python`.

## 1. SOMA Retargeter (`soma` env, Python 3.12)

```bash
cd ~/sprint_dec26/task1_retargeting
git clone https://github.com/NVIDIA/soma-retargeter.git
cd soma-retargeter
git lfs pull

conda create -n soma python=3.12 -y
conda activate soma
export PYTHONNOUSERSITE=1 && unset PYTHONPATH && export PIP_CONFIG_FILE=/dev/null

$CONDA_PREFIX/bin/python -m pip install --no-cache-dir .
$CONDA_PREFIX/bin/python -m pip install --no-cache-dir huggingface_hub filelock requests mujoco "imageio[ffmpeg]" scipy
```

Clone the Unitree G1 MuJoCo model:

```bash
git clone --depth 1 https://github.com/google-deepmind/mujoco_menagerie.git ~/sprint_dec26/task1_retargeting/menagerie
```

Log in to Hugging Face (accept the `bones-studio/seed` dataset terms in a browser first):

```bash
hash -r
hf auth login
```

## 2. GMR (`gmr` env, Python 3.11, CPU)

```bash
cd ~/sprint_dec26/task1_retargeting
git clone https://github.com/YanjieZe/GMR.git
cd GMR

conda create -n gmr python=3.11 -y
conda activate gmr
export PYTHONNOUSERSITE=1 && unset PYTHONPATH && export PIP_CONFIG_FILE=/dev/null

$CONDA_PREFIX/bin/python -m pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
$CONDA_PREFIX/bin/python -m pip install --no-cache-dir -e .
```

## 3. cuRobo (`curobo` env, Python 3.11, CUDA 12.8)

```bash
cd ~/sprint_dec26/task1_retargeting
git clone https://github.com/NVlabs/curobo.git
cd curobo

conda create -n curobo python=3.11 -y
conda activate curobo
export PYTHONNOUSERSITE=1 && unset PYTHONPATH && export PIP_CONFIG_FILE=/dev/null

$CONDA_PREFIX/bin/python -m pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cu128
$CONDA_PREFIX/bin/python -m pip install --no-cache-dir ninja
$CONDA_PREFIX/bin/python -m pip install --no-cache-dir -e ".[cu12]" --no-build-isolation
$CONDA_PREFIX/bin/python -m pip install --no-cache-dir newton==1.3.0 usd-core defusedxml pycollada

# Patch cuRobo's SOMA adapter for the current soma-retargeter API (see KNOWN_ISSUES.md)
$CONDA_PREFIX/bin/python patch_curobo_soma.py
```
