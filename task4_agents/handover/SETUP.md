# SETUP (from a fresh machine)

Tested on: ThinkPad (no GPU needed), Windows with WSL2, Ubuntu 24.04.5 LTS. Versions used: Python 3.12.3, uv 0.13.12, Node.js v22.23.5, Claude Code 2.1.339. Python packages are pinned in handover/requirements.txt (mujoco 4.1.0, pydantic 2.14.4, jsonschema 4.26.0, pytest 9.2.0, pillow 13.0.0, imageio 2.38.2 and the rest). Times below are measured unless marked.

## 1. System packages
    sudo apt update
    sudo apt install -y git libosmesa6
Expected: ends without errors. (Time not measured.)

## 2. Node.js 22
Install with nvm (https://github.com/nvm-sh/nvm), then:
    nvm install 22
    node -v
Expected: `v22.x.x`.

## 3. uv
    pipx install uv
    uv --version
Expected: `uv 0.13.12` (any recent version works).

## 4. Claude Code
    npm install -g @anthropic-ai/claude-code
    claude --version
Expected: `2.1.339 (Claude Code)`.
Then run `claude` once and log in with the lab account. The lab logins are in the sprint "Start Here" document and are deliberately not stored in this repo.

## 5. Project and Python environment
    git clone <path-or-url-of-the-repo> ~/sprint_dec26/task4_agents
    cd ~/sprint_dec26/task4_agents
    uv venv --python 3.12 .venv
    source .venv/bin/activate
    uv pip install -q -r handover/requirements.txt
    export MUJOCO_GL=osmesa
Expected: `uv venv` prints "Using CPython 3.12.3" and "Creating virtual environment at: .venv" (under 1 s). `uv pip install -q` prints nothing; it took 1 s with packages already cached (a first install downloads them and takes longer; not measured). The test furniture (fixtures/assets) is part of the repo; if it is missing, run `python scripts/make_fixture_assets.py`.

## 6. Check that it works
    python -m pytest -q
Expected: `82 passed in about 2 s`.

    python orchestrator.py "A king bed in a 2 x 2 m room" 9
Expected, in about 5 s: a JSON result with `"outcome": "refused"` and a reason that the bed does not fit.

    bash demo_prompt1.sh
Expected, in about 30 s: `outcome: pass | repairs: 0 | model calls: 3`, the gate and robot check passing, the objects listed, and the path of a report in reports/.

Last verified on a fresh clone (folder `task4_agents_check`) on Fri 11 Dec 2026, without the author's help.

## Log
- 2026-12-03 ThinkPad WSL Ubuntu 24.04, user vib: nvm Node 22, uv, Python 3.12 .venv, mujoco, mcp[cli], pydantic, jsonschema, pytest, pillow, imageio.
