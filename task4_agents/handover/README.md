# Task 4 - Agentic Sim-World Builder (handover)

A plain-language request, such as "Standard hotel room, 5 x 4 m: queen bed, desk, chair, wardrobe; the W2 starts at the door", becomes a physics-checked MuJoCo scene. Three agents (planner, builder, verifier) make the decisions. Verified code does the work.

## Design rule
The model decides; verified code does the work. Every number that matters (overlaps, wall clearance, door position, robot reach) is computed by code and never taken on trust from a model.

## Flow
planner -> code gate -> builder -> verifier, with up to 3 repair rounds. The builder and verifier call tools from the `simtools` MCP server (compose_scene, validate_scene, render_preview, run_robot_check). Every run is traced to `traces/`.

## Run it (read SETUP.md first)

    cd ~/sprint_dec26/task4_agents
    source .venv/bin/activate
    python orchestrator.py "A king bed in a 2 x 2 m room" 9
    python scripts/last_run.py
    python report.py "$(ls -t traces/*.jsonl | head -1)"
    python -m pytest -q

The last argument of orchestrator.py is only a label that appears in the trace file name.

## Where things are
- `orchestrator.py` - the agent loop (planner, gate, builder, verifier, repairs, tracing)
- `prompts/` - the three role prompts
- `simtools/` - the tools and checks (gate.py = numeric checks before any model builds; spec_checks.py = the geometry)
- `scene_spec.schema.json` - the scene spec format
- `traces/` - one .jsonl per run; `reports/` - readable report per run
- `scripts/last_run.py` - short summary of a run; `report.py` - report builder; `make_results.py` - builds RESULTS.md
- `run_final.sh` - the 25-run evaluation (all 9 prompts, prompts 1, 5, 9 three times each, prompt 10 as ten variations)
- `RESULTS.md`, `final/` - results table and run logs; `RUNBOOK.md` - day-to-day commands

## Results (Fri 11 Dec)
See RESULTS.md (round 3, final code, 25 runs). Prompts 1, 5 and 9 passed 3 of 3 (prompt 9 refuses correctly), prompt 10 gave 10 of 10 different valid scenes, and prompts 2, 3, 4, 6, 7 and 8 passed. Prompt 2 passes the checks but cannot truly put the chair under the desk; the prompt 6 row predates the corridor check (re-test 3 of 3). See KNOWN_ISSUES.md.

## Logins
No passwords or keys are stored here. Lab logins are in the sprint "Start Here" document. Claude Code runs on the lab's shared Pro account, so keep to about 15 agent runs a day.
