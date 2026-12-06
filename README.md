# Robot Imitation Learning & VLA Policy Benchmark

![PyTorch](https://img.shields.io/badge/PyTorch-CUDA-EE4C2C?logo=pytorch&logoColor=white)
![LeRobot](https://img.shields.io/badge/HuggingFace-LeRobot-FFD21E?logo=huggingface&logoColor=black)
![MuJoCo](https://img.shields.io/badge/Simulator-MuJoCo%20%7C%20LIBERO-00599C)

Systematic benchmarking of visuo-motor imitation learning policies (**ACT**, **Diffusion Policy**) and Vision-Language-Action (**SmolVLA**, **pi0.5**) models across bimanual manipulation (`AlohaInsertion-v0`) and multi-task manipulation (`LIBERO`).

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
python3 scripts/parse_metrics.py logs/smolvla_libero_object_10k.log
