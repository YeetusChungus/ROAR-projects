#!/usr/bin/env bash
cd "$(dirname "$0")" && source .venv/bin/activate
mkdir -p final
LOG=final/runs_$(date +%Y%m%d-%H%M).tsv
n=0
run() {
  id="$1"; shift
  n=$((n+1))
  echo "[$n/25] prompt $id  $(date +%H:%M:%S)"
  python orchestrator.py "$*" "$id" > /tmp/final_run.json 2> /tmp/final_err.txt
  t=$(ls -t traces/*.jsonl | head -1)
  printf '%s\t%s\t%s\n' "$n" "$id" "$t" >> "$LOG"
  python scripts/last_run.py "$t" | sed -n 2p
}
P1="Standard hotel room, 5 x 4 m: queen bed, desk, chair, wardrobe; the W2 starts at the door"
P2="Standard hotel room, 5 x 4 m: queen bed, desk, chair, wardrobe; the W2 starts at the door. The chair is pushed in under the desk"
P3="Twin room with two single beds and a bedside table between them"
P4="Small room, 3 x 3 m, bed against the left wall, laundry basket at the foot of the bed"
P5="A room where a robot 0.7 m wide can reach both sides of the bed"
P6="Hotel corridor, 2 m wide and 10 m long, with a housekeeping trolley"
P7="Messy room: two chairs out of place and a basket on the floor near the window"
P8="A room with a clear path from the door to the desk and to the basket"
P9="A king bed in a 2 x 2 m room"
run 1 "$P1"; run 2 "$P2"; run 3 "$P3"; run 4 "$P4"; run 5 "$P5"
run 6 "$P6"; run 7 "$P7"; run 8 "$P8"; run 9 "$P9"
run 1 "$P1"; run 5 "$P5"; run 9 "$P9"
run 1 "$P1"; run 5 "$P5"; run 9 "$P9"
B="Standard hotel room, 5 x 4 m: queen bed, desk, chair, wardrobe; the W2 starts at the door."
for v in "Bed against the left wall." "Bed against the right wall." "Bed against the far wall, centred." \
         "Desk and chair in the far left corner." "Desk and chair in the far right corner." \
         "Wardrobe next to the door." "Wardrobe in the far right corner." \
         "Bed in the middle of the room, head to the far wall." "Desk against the right wall, chair at the desk." \
         "Wardrobe against the left wall, bed against the right wall."; do
  run 10 "$B $v"
done
echo "DONE. Log: $LOG"
