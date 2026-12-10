# Task 5: Robot Policy Fine-Tuning & Evaluation Bench

![PyTorch](https://img.shields.io/badge/PyTorch-CUDA-EE4C2C?logo=pytorch&logoColor=white)
![LeRobot](https://img.shields.io/badge/HuggingFace-LeRobot-FFD21E?logo=huggingface&logoColor=black)
![MuJoCo](https://img.shields.io/badge/Simulator-MuJoCo%20%7C%20LIBERO-00599C)
![Hardware](https://img.shields.io/badge/GPU-RTX%204090%2024GB-76B900?logo=nvidia&logoColor=white)

This repository contains the reproducible benchmarking pipeline, training configurations, evaluation scripts, and handover documentation for **Task 5 (Robot Policy Fine-Tuning and Evaluation Bench)** of the **SUTD-ROAR December Capability Sprint (Dec 3–11, 2026)**. Focused exclusively on Task 5, this bench evaluates both from-scratch visuo-motor imitation learning policies (**ACT**, **Diffusion Policy**) and pretrained Vision-Language-Action (**SmolVLA**, **pi0.5 LoRA**) models on a single NVIDIA RTX 4090 (24 GB) workstation across standardized simulation suites (`AlohaInsertion-v0` and `LIBERO`), establishing a reproducible fine-tuning and evaluation workflow ready for lab datasets from Task 6.

## Benchmark Matrix

| Policy | Paradigm | Environment / Dataset | Steps | Batch | Peak VRAM | Status / Results |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **ACT** | Action Chunking Transformer (scratch) | `AlohaInsertion-v0` (`aloha_sim_insertion_human`) | 50K | 8 | 2.09 GB | Evaluated (full insertion verified; grasp/align bottleneck) |
| **Diffusion Policy** | Denoising Diffusion UNet (scratch) | `AlohaInsertion-v0` (`aloha_sim_insertion_human`) | 50K | 64 | 11.80 GB | Evaluated (training progression logged; pass clip pending) |
| **SmolVLA** | Pretrained VLM + Action Expert (`smolvla_base`) | `LIBERO` (`lerobot/libero`) | 10K | 32 | ~7.93 GB | Fine-tuning (`freeze_vision_encoder=true`) |
| **pi0.5 (LoRA)** | LoRA VLA adaptation | `LIBERO` (`spatial`, `object`, `goal`) | — | — | 24 GB budget | Planned (VLA adaptation comparison) |

## Rollout Progression (Pass vs. Failure Modes)

### 1. Bimanual Peg Insertion (`AlohaInsertion-v0`)
Comparing policy behavior across training checkpoints and failure modes on `aloha_sim_insertion_human` (50 demos):

**ACT (40K Steps — Pass: Full Peg Insertion, `reward 4`)**

![act_step40k_ep0_success](assets/gifs/act_step40k_ep0_success.gif)

https://github.com/Templav/SUTD-ROAR-TASK5/raw/master/assets/videos/act_step40k_ep0_success.mp4

**Diffusion Policy (20K Steps — Fail: Early Grasp / Approach)**

![diffusion_step20k_fail](assets/gifs/diffusion_step20k_fail.gif)

https://github.com/Templav/SUTD-ROAR-TASK5/raw/master/assets/videos/diffusion_step20k_fail.mp4

**Diffusion Policy (40K Steps — Fail: Mid-Air Alignment Plateau, `reward 3`)**

![diffusion_step40k_fail_align](assets/gifs/diffusion_step40k_fail_align.gif)

https://github.com/Templav/SUTD-ROAR-TASK5/raw/master/assets/videos/diffusion_step40k_fail_align.mp4

**Diffusion Policy (50K Steps — Pass: Full Peg Insertion)**

> *Placeholder: `diffusion_step50k_pass.mp4` — to be added once a `success: true` rollout is captured from the 50K checkpoint.*

### 2. Multi-Task Manipulation (`LIBERO`)
**SmolVLA (10K Fine-Tune) & pi0.5 (LoRA) — Evaluation Pending**

> *Placeholder: `smolvla_step10k_libero_pass.mp4` — to be added after the overnight 10K SmolVLA run, LIBERO evaluation, and `pi0.5 (LoRA)` comparison complete.*

## Quickstart

```bash
conda activate lerobot
./scripts/train_smolvla.sh 10000
./scripts/eval_policy.sh lerobot/outputs/smolvla_libero_object/checkpoints/010000/pretrained_model libero libero_object lerobot/outputs/smolvla_eval_10k
python3 scripts/parse_metrics.py logs/smolvla_libero_object_10k.log

### Diffusion Policy (50K Steps — Pass: Full Peg Insertion)
Placeholder: `diffusion_step50k_pass.mp4` — to be added once a `success: true` rollout is captured from the 50K checkpoint.
