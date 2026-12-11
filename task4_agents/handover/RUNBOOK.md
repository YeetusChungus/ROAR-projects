# RUNBOOK

Run everything in the Ubuntu (WSL) terminal, from the project folder, with the environment active:

    cd ~/sprint_dec26/task4_agents
    source .venv/bin/activate
    export MUJOCO_GL=osmesa

## 1. Run one request
    python orchestrator.py "<request in plain English>" <label>
- `<request>`: the scene description, in quotes.
- `<label>`: any number or word. It only goes into the trace file name: `traces/<date>-<time>_<label>.jsonl`.
- The last line printed is the result (JSON): outcome, repairs, spec.
- Outcomes: `pass`; `fail` (3 repair rounds used up); `refused` (the request cannot be built, with a reason); `error` (the planner gave no valid spec after 3 tries).
- One run makes 1 to 10 model calls (Claude Code, headless) and takes 5 to 160 s (typically about 30 s). Keep to about 15 agent runs a day on the shared account.
- Output files: `scenes/scene_<id>.xml` plus `_top.png`, `_angled.png`, `_plan.png`; the trace in `traces/`.

## 2. Read a run
    python scripts/last_run.py [traces/<file>.jsonl]
Short summary (newest run if no file is given): outcome, repairs, gate results, objects, robot check.

    python report.py traces/<file>.jsonl
Writes `reports/<name>.md` (step by step, tool calls, pictures) and prints its path. To view it with pictures: `code .` in the project folder, click "Trust", open the file in `reports/`, press Ctrl+Shift+V.

## 3. Demo (prompt 1)
    bash demo_prompt1.sh
Runs prompt 1, prints the summary and writes the report. About 30 to 45 s.

## 4. Evaluation
    bash run_final.sh
25 runs: prompts 1 to 9 once, prompts 1, 5 and 9 two more times, prompt 10 as ten arrangements. About 25 minutes. Writes `final/runs_<time>.tsv`.

    python make_results.py
Builds `RESULTS.md` from the newest `final/runs_*.tsv`, plus `final/notes_extra.md`.

## 5. Tests (no model calls)
    python -m pytest -q
Expected: all pass (81 on 11 Dec), about 2 s.

## 6. Try one tool by hand
    mcp dev simtools/server.py
Opens the MCP Inspector in the browser (needs Node.js). The tools are compose_scene, validate_scene, render_preview and run_robot_check, plus list_assets and get_asset_info.

## 7. Settings
| What | Where | Default |
|---|---|---|
| Robot radius (stand-in for the W2) | `ROBOT_RADIUS_M` in simtools/compose.py | 0.35 m |
| Minimum gap between objects | `MIN_GAP_M` in simtools/gate.py | 0.02 m |
| Station distance from the robot start | `MIN_STATION_DIST_M` in simtools/gate.py | 0.5 m |
| Robot start depth from the door wall | `robot_door_check` in simtools/spec_checks.py | 0.35 to 0.8 m |
| Words that switch rules on | `DOOR_WORDS`, `STATION_WORDS` in simtools/gate.py | "door"; "reach", "path" |
| Repairs, spec retries, timeout, turns | top of orchestrator.py | 3, 2, 900 s, 15 |
| Model per role | orchestrator.py (search for "haiku") | haiku for all three |
| Role instructions | prompts/planner.md, builder.md, verifier.md | |
| Scene format | scene_spec.schema.json | |

## 8. Change the robot or the data
- **Robot:** today the robot is a circle of radius `ROBOT_RADIUS_M` used for the door, station and reach checks (simtools/robot.py, simtools/spec_checks.py). For the real W2, set the real footprint first; a full robot model needs changes in simtools/robot.py.
- **Furniture:** the nine box assets are in `fixtures/assets` (regenerate with `python scripts/make_fixture_assets.py`). Each asset has category, size_m [x, y, z], mass_kg, friction, static. To use real lab assets, provide them in the same format. The lab pack format is described in RUNBOOK_lab_pipeline_notes.md.

## 9. Where things are
README.md has the folder overview. KNOWN_ISSUES.md lists the errors we hit and the limits.
