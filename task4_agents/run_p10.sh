#!/usr/bin/env bash
cd "$(dirname "$0")" && source .venv/bin/activate
B="Standard hotel room, 5 x 4 m: queen bed, desk, chair, wardrobe; the W2 starts at the door."
i=0
for v in "Bed against the left wall." "Bed against the right wall." "Bed against the far wall, centred." \
         "Desk and chair in the far left corner." "Desk and chair in the far right corner." \
         "Wardrobe next to the door." "Wardrobe in the far right corner." \
         "Bed in the middle of the room, head to the far wall." "Desk against the right wall, chair at the desk." \
         "Wardrobe against the left wall, bed against the right wall."; do
  i=$((i+1)); echo "[v$i/10] $v"
  python orchestrator.py "$B $v" 10 > /tmp/p10_run.json 2> /tmp/p10_err.txt
  t=$(ls -t traces/*.jsonl | head -1)
  echo "$t"; python scripts/last_run.py "$t" | grep -E "^(outcome|objects):"
done
echo "P10 DONE"
