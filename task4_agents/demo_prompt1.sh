#!/usr/bin/env bash
cd "$(dirname "$0")" && source .venv/bin/activate
echo "Running prompt 1: planner -> code gate -> builder -> verifier ..."
python orchestrator.py "Standard hotel room, 5 x 4 m: queen bed, desk, chair, wardrobe; the W2 starts at the door" 1 > /tmp/run_prompt1.json
python scripts/last_run.py
python report.py "$(ls -t traces/*.jsonl | head -1)"
