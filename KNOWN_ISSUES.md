# Known Issues — Task 1

## 1. cuRobo compatibility patch for latest `soma-retargeter`
`curobo/examples/getting_started/humanoid_retargeting.py` expects an older `soma-retargeter` API. Running it against the current `NVIDIA/soma-retargeter` repo required patching five changes (saved in `curobo/patch_curobo_soma.py`):

1. Renamed modules:
   - `soma_retargeter.assets.bvh` -> `soma_retargeter.io.bvh`
   - `soma_retargeter.assets.csv` -> `soma_retargeter.io.csv`
   - `soma_retargeter.utils.io_utils` -> `soma_retargeter.io.utils`
2. `UnitreeG129DOF_CSVConfig` was removed from `soma_retargeter.io.csv`; replaced with an explicit 29-joint `G1_SOMA_JOINTS` list matching SOMA's CSV header order.
3. Config lookup moved to `robot_registry`:
   - `get_target_type_from_str("unitree_g1")` removed -> call `get_retargeter_config("soma", "unitree_g1")` directly.
   - `io_utils.get_config_file(...)` removed -> resolve via `robot_registry.get("unitree_g1").manifest_dir` and `io_utils.get_asset_file(...)`.
   - JSON key `"ik_map"` renamed to `"ik_match_table"`.
4. `HumanToRobotScaler.__init__` dropped its `model_height` argument -> call `HumanToRobotScaler(skeleton, config_file)`.
5. `csv_utils.save_csv` now takes the joint name list as its second argument -> `save_csv(out_file, G1_SOMA_JOINTS, buf)`.
6. Added `.[cu12]` (`cuda-core[cu12]`), `newton==1.3.0`, `usd-core`, and `defusedxml` to the `curobo` env.

## 2. cuRobo runtime issues (`--mpc` freeze, IK lockup, Warp segfaults)
- `--mpc` mode ran on all 20 clips (avg 28.29 s/clip), but visual inspection in MuJoCo showed the robot stayed stuck near the origin (`rootY` stayed between -3.2 and -2.8 cm on a 3.85 m walk, `knee` stayed at 18.4-18.6 deg) with small oscillations. That explains its low self-collision count (25.6 frames), high floor penetration (559.5 frames), and 3747 rad/s^3 jerk.
- Frame-by-frame IK (without `--mpc`) walked up to frame ~156 (`y = 63.1 cm`, `knee = 19.3-78.4 deg`), then printed `Retargeting IK update is infeasible; holding the previous feasible pose` for the rest of the clip.
- Rapid back-to-back subprocesses and `--no-self-collision` intermittently hit `Segmentation fault (core dumped)` under `warp-lang 1.20.0` / CUDA 12.8. Adding a 3-second pause between subprocesses avoided the crashes in the 20-clip loop.
- Per the fallback guide, we added **GMR** (`YanjieZe/GMR v0.2.0`) as a working second/third retargeter to compare properly against SOMA.

## 3. GMR bone-axis calibration and ground height
- GMR's `bvh_lafan1_to_g1.json` uses LAFAN1 bone-axis rotation offsets, which twisted the G1 torso and arms by 90 deg on SOMA BVH files.
- Fixed in `run_gmr_all20.py` by calibrating all 14 link rotation offsets directly from `soma_zero_frame0.bvh` against GMR's `g1_mocap_29dof.xml` (verified `0.00 deg` pelvis error).
- With `offset_to_ground=True` and `human_height_assumption=1.8`, GMR's pelvis sits slightly higher (82-90 cm vs SOMA's ~78 cm), so the feet sit slightly above 3 cm on several clips.

## 4. Workstation environment and disk notes
- `soma-retargeter/.python-version` (`3.12`) makes `pyenv` intercept `python`. Always call `$CONDA_PREFIX/bin/python` inside repo folders.
- Always run `export PYTHONNOUSERSITE=1 && unset PYTHONPATH && export PIP_CONFIG_FILE=/dev/null` before `pip install` on the shared account, and use `--no-cache-dir`.
- `bones-studio/seed` distributes motions as 45.2 GB `.tar.gz` files (`soma_uniform.tar.gz`), which exceeds the workstation disk budget. `fetch_20_clips.py` streams the tarball over HTTP and stops at 20 clips (< 100 MB written to disk).
