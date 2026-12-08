# Runbook — Task 1

All commands assume you start in `~/sprint_dec26/task1_retargeting`. Use `$CONDA_PREFIX/bin/python` inside repo folders so `pyenv` does not override the conda environment.

## 1. Download the 20 BONES-SEED clips

`soma_uniform.tar.gz` is 45.2 GB, so we only download the metadata CSV and stream-extract 20 neutral, non-mirrored clips (2-10 s @ 120 FPS) into `data/seed/bvh/`:

```bash
conda activate soma
cd ~/sprint_dec26/task1_retargeting
hf download bones-studio/seed --repo-type dataset --include "metadata/*.csv" --local-dir data/seed
$CONDA_PREFIX/bin/python -u fetch_20_clips.py | tee logs/fetch_20_clips.log
```

The 20 clip names are written to `data/clip_list.txt` and `logs/clip_list.txt`.

## 2. Retarget with SOMA Retargeter

Viewer mode (needs a booked AnyDesk slot):

```bash
conda activate soma
cd ~/sprint_dec26/task1_retargeting/soma-retargeter
$CONDA_PREFIX/bin/python ./app/bvh_to_csv_converter.py --config=../my_batch_config.json --viewer=gl
```

Batch mode (headless, all 20 clips in ~8 s / 0.42 s per clip):

```bash
conda activate soma
cd ~/sprint_dec26/task1_retargeting/soma-retargeter
time $CONDA_PREFIX/bin/python ./app/bvh_to_csv_converter.py --config=../my_batch_config.json --viewer=null 2>&1 | tee ../logs/soma_batch.log
```

`my_batch_config.json`:

```json
{
    "import_folder": "../data/seed/bvh",
    "export_folder": "../out/soma_g1",
    "batch_size": 100,
    "retargeter": "Newton",
    "retarget_source": "soma",
    "retarget_target": "unitree_g1",
    "retarget_source_facing_direction": "Mujoco",
    "extra_robot_paths": ["assets/robotics"]
}
```

## 3. Retarget with GMR (calibrated CPU baseline)

```bash
conda activate gmr
cd ~/sprint_dec26/task1_retargeting/GMR

# Single clip check
$CONDA_PREFIX/bin/python -u ../run_gmr_all20.py --one

# All 20 clips (~3.11 s/clip)
$CONDA_PREFIX/bin/python -u ../run_gmr_all20.py 2>&1 | tee ../logs/gmr_batch.log
```

## 4. Retarget with cuRobo

```bash
conda activate curobo
cd ~/sprint_dec26/task1_retargeting/curobo

# Single clip
PYTHONPATH=../soma-retargeter $CONDA_PREFIX/bin/python -m curobo.examples.getting_started.humanoid_retargeting \
  --input ../data/seed/bvh/walk_ff_start_180_R_002__A071.bvh \
  --output ../out/curobo_g1/walk_ff_start_180_R_002__A071.csv --mpc

# All 20 clips with per-clip timing
$CONDA_PREFIX/bin/python -u ../run_curobo_all20.py 2>&1 | tee ../logs/curobo_batch.log
```

## 5. MuJoCo playback and side-by-side videos

On headless Ubuntu, export `MUJOCO_GL=egl` first (not needed on Windows):

```bash
conda activate soma
cd ~/sprint_dec26/task1_retargeting
export MUJOCO_GL=egl

$CONDA_PREFIX/bin/python play_csv.py out/soma_g1/walk_ff_start_180_R_002__A071.csv videos/test_walk.mp4
$CONDA_PREFIX/bin/python make_side_by_side.py
```

## 6. Run quality metrics

```bash
conda activate soma
cd ~/sprint_dec26/task1_retargeting
$CONDA_PREFIX/bin/python metrics.py \
  --tool soma=out/soma_g1 \
  --tool gmr=out/gmr_g1 \
  --tool curobo=out/curobo_g1 \
  --time soma=0.42 --time gmr=3.11 --time curobo=28.29
```

## 7. CSV format and MuJoCo joint mapping

All exported CSVs (SOMA, GMR, cuRobo) use 36 columns at 120.0 FPS:

- Col 0: `Frame` (0..N-1)
- Cols 1-3: `root_translateX`, `root_translateY`, `root_translateZ` in cm (divide by 100 for meters)
- Cols 4-6: `root_rotateX`, `root_rotateY`, `root_rotateZ` as Euler `xyz` in degrees (`soma_retargeter/io/csv.py` line 73). Convert with `q = R.from_euler("xyz", vals, degrees=True).as_quat()`, then reorder `[q[3], q[0], q[1], q[2]]` for MuJoCo `[w, x, y, z]`.
- Cols 7-35: 29 actuated joint angles in degrees (`np.deg2rad` for MuJoCo radians).

`menagerie/unitree_g1/scene.xml` has `model.nq == 36` (7 root values + 29 hinge joints):

| CSV col | Joint name | MuJoCo `qpos` index |
| :---: | :--- | :---: |
| 7 | `left_hip_pitch_joint` | 7 |
| 8 | `left_hip_roll_joint` | 8 |
| 9 | `left_hip_yaw_joint` | 9 |
| 10 | `left_knee_joint` | 10 |
| 11 | `left_ankle_pitch_joint` | 11 |
| 12 | `left_ankle_roll_joint` | 12 |
| 13 | `right_hip_pitch_joint` | 13 |
| 14 | `right_hip_roll_joint` | 14 |
| 15 | `right_hip_yaw_joint` | 15 |
| 16 | `right_knee_joint` | 16 |
| 17 | `right_ankle_pitch_joint` | 17 |
| 18 | `right_ankle_roll_joint` | 18 |
| 19 | `waist_yaw_joint` | 19 |
| 20 | `waist_roll_joint` | 20 |
| 21 | `waist_pitch_joint` | 21 |
| 22 | `left_shoulder_pitch_joint` | 22 |
| 23 | `left_shoulder_roll_joint` | 23 |
| 24 | `left_shoulder_yaw_joint` | 24 |
| 25 | `left_elbow_joint` | 25 |
| 26 | `left_wrist_roll_joint` | 26 |
| 27 | `left_wrist_pitch_joint` | 27 |
| 28 | `left_wrist_yaw_joint` | 28 |
| 29 | `right_shoulder_pitch_joint` | 29 |
| 30 | `right_shoulder_roll_joint` | 30 |
| 31 | `right_shoulder_yaw_joint` | 31 |
| 32 | `right_elbow_joint` | 32 |
| 33 | `right_wrist_roll_joint` | 33 |
| 34 | `right_wrist_pitch_joint` | 34 |
| 35 | `right_wrist_yaw_joint` | 35 |
