# Robot Imitation Learning & VLA Policy Benchmark

![PyTorch](https://img.shields.io/badge/PyTorch-CUDA-EE4C2C?logo=pytorch&logoColor=white)
![LeRobot](https://img.shields.io/badge/HuggingFace-LeRobot-FFD21E?logo=huggingface&logoColor=black)
![MuJoCo](https://img.shields.io/badge/Simulator-MuJoCo%20%7C%20LIBERO-00599C)

Systematic benchmarking of visuo-motor imitation learning policies (**ACT**, **Diffusion Policy**) and Vision-Language-Action (**SmolVLA**) models across bimanual manipulation (`AlohaInsertion-v0`) and multi-task manipulation (`LIBERO`).

## Benchmark Matrix

| Policy | Paradigm | Environment / Dataset | Steps | Batch | Peak VRAM | Status / Results |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **ACT** | Action Chunking Transformer (scratch) | `AlohaInsertion-v0` (`aloha_sim_insertion_human`) | 50K | 8 | 2.09 GB | Evaluated (`reward 3` grasp/align bottleneck) |
| **Diffusion Policy** | Denoising Diffusion UNet (scratch) | `AlohaInsertion-v0` (`aloha_sim_insertion_human`) | 50K | 64 | 11.80 GB | Evaluated (`12–22%` full insertion) |
| **SmolVLA** | Pretrained VLM + Action Expert (`smolvla_base`) | `LIBERO` (`lerobot/libero`) | 10K | 32 | ~7.93 GB | Fine-tuning (`freeze_vision_encoder=true`) |

## Rollout Demos (`AlohaInsertion-v0`)

| ACT (40K Steps — Ep 0) | Diffusion Policy (50K Steps — Ep 0) | Diffusion Policy (50K Steps — Ep 3) |
| :---: | :---: | :---: |
| https://github.com/Templav/SUTD-ROAR-TASK5/raw/master/assets/videos/act_step40k_ep0_success.mp4 | https://github.com/Templav/SUTD-ROAR-TASK5/raw/master/assets/videos/diffusion_50k_eval_ep0.mp4 | https://github.com/Templav/SUTD-ROAR-TASK5/raw/master/assets/videos/diffusion_50k_eval_ep3.mp4 |

## Quickstart

```bash
# 1. Activate environment
conda activate lerobot

# 2. Fine-tune SmolVLA on LIBERO (single-process pyav decoding, EGL rendering)
./scripts/train_smolvla.sh 10000

# 3. Parse training logs or evaluation JSON metrics
python3 scripts/parse_metrics.py logs/smolvla_libero_object_10k.log
