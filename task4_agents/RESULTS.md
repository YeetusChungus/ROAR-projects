# Task 4 results

Built Fri 11 Dec 2026 12:55 from runs_20261211-1210.tsv.

| Run | Prompt | Outcome | Repairs | Calls | Turns | Time | Tokens in / out | Cost | Main failure reason | Trace |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | pass | 0 | 3 | 10 | 24.0 s | 167286 / 3351 | $0.0109 | - | 20261211-121049_1.jsonl |
| 2 | 2 | pass | 0 | 3 | 10 | 31.0 s | 168226 / 4994 | $0.0112 | - | 20261211-121113_2.jsonl |
| 3 | 3 | pass | 0 | 3 | 10 | 23.0 s | 167124 / 3323 | $0.0102 | - | 20261211-121144_3.jsonl |
| 4 | 4 | pass | 1 | 6 | 20 | 56.0 s | 333367 / 8503 | $0.0213 | - | 20261211-121207_4.jsonl |
| 5 | 5 | pass | 0 | 3 | 10 | 24.0 s | 166612 / 3725 | $0.0104 | - | 20261211-121303_5.jsonl |
| 6 | 6 | pass | 0 | 3 | 10 | 19.0 s | 166601 / 2211 | $0.0096 | - | 20261211-121327_6.jsonl |
| 7 | 7 | pass | 0 | 3 | 10 | 21.0 s | 167016 / 2752 | $0.0099 | - | 20261211-121346_7.jsonl |
| 8 | 8 | pass | 1 | 4 | 11 | 29.0 s | 191209 / 4040 | $0.0130 | - | 20261211-121407_8.jsonl |
| 9 | 9 | refused | - | 1 | 1 | 5.0 s | 23370 / 503 | $0.0025 | A king bed (2.03 x 1.93 m) cannot fit in a 2 x 2 m room. Its 2.03 m side exceeds the 1.96 m usable span (2 m minus the 0.02 m wall clearance on each side) in both orientations. | 20261211-121436_9.jsonl |
| 10 | 1 | pass | 0 | 3 | 10 | 25.0 s | 167748 / 3573 | $0.0104 | - | 20261211-121441_1.jsonl |
| 11 | 5 | pass | 0 | 3 | 10 | 21.0 s | 167180 / 2761 | $0.0079 | - | 20261211-121506_5.jsonl |
| 12 | 9 | refused | - | 1 | 1 | 5.0 s | 23370 / 459 | $0.0005 | A king bed (2.03 x 1.93 m) cannot fit in a 2 x 2 m room. Its 2.03 m side is longer than the 2 m room in either orientation, before the wall clearance is even counted. | 20261211-121527_9.jsonl |
| 13 | 1 | pass | 0 | 3 | 10 | 27.0 s | 167544 / 4304 | $0.0087 | - | 20261211-121532_1.jsonl |
| 14 | 5 | pass | 1 | 4 | 11 | 33.0 s | 190317 / 4647 | $0.0111 | - | 20261211-121559_5.jsonl |
| 15 | 9 | refused | - | 1 | 1 | 4.0 s | 23370 / 422 | $0.0004 | A bed_king (2.03 x 1.93 m) cannot fit in a 2 x 2 m room. Its 2.03 m side exceeds the 2 m width, and with the 0.02 m wall clearance it has no valid centre position. | 20261211-121632_9.jsonl |
| 16 | 10 | pass | 0 | 3 | 10 | 24.0 s | 167598 / 3825 | $0.0105 | - | 20261211-121637_10.jsonl |
| 17 | 10 | pass | 0 | 3 | 10 | 37.0 s | 167929 / 6103 | $0.0117 | - | 20261211-121701_10.jsonl |
| 18 | 10 | pass | 0 | 3 | 10 | 35.0 s | 167782 / 6132 | $0.0117 | - | 20261211-121738_10.jsonl |
| 19 | 10 | pass | 0 | 3 | 10 | 29.0 s | 167504 / 4824 | $0.0110 | - | 20261211-121813_10.jsonl |
| 20 | 10 | pass | 1 | 6 | 20 | 66.0 s | 335917 / 11059 | $0.0229 | - | 20261211-121843_10.jsonl |
| 21 | 10 | pass | 0 | 3 | 10 | 28.0 s | 168006 / 4557 | $0.0110 | - | 20261211-121949_10.jsonl |
| 22 | 10 | pass | 0 | 3 | 10 | 33.0 s | 167894 / 5617 | $0.0115 | - | 20261211-122017_10.jsonl |
| 23 | 10 | pass | 0 | 3 | 10 | 38.0 s | 167384 / 6842 | $0.0120 | - | 20261211-122050_10.jsonl |
| 24 | 10 | pass | 0 | 3 | 10 | 32.0 s | 167719 / 5303 | $0.0113 | - | 20261211-122128_10.jsonl |
| 25 | 10 | pass | 0 | 3 | 10 | 38.0 s | 167131 / 6762 | $0.0119 | - | 20261211-122200_10.jsonl |

## Passes per prompt

| Prompt | Runs | Passed |
|---|---|---|
| 1 | 3 | 3 / 3 |
| 2 | 1 | 1 / 1 |
| 3 | 1 | 1 / 1 |
| 4 | 1 | 1 / 1 |
| 5 | 3 | 3 / 3 |
| 6 | 1 | 1 / 1 |
| 7 | 1 | 1 / 1 |
| 8 | 1 | 1 / 1 |
| 9 | 3 | 3 / 3 |
| 10 | 10 | 10 / 10 |

## Notes

- Official runs were done on Fri 11 Dec in the daytime, not Thu 10 Dec after 18:00.
- Prompt 2 was given the full room description plus the under-desk sentence (each run starts fresh).
- For prompt 9, a clear refusal counts as a pass.
- Cost is the figure Claude Code reports (an estimate on a Pro plan).


## What happened and what we changed

- **Round 1 (earlier on Fri 11 Dec):** prompts 1 to 9 behaved as expected. Prompt 10 scored 7 of 10: three variants ("against a wall") failed because the planner put the bed or wardrobe centre too close to the wall, so the layout was rejected three times. Saved in final/RESULTS_round1.md.
- **Fix 1 (planner prompt):** added the footprint and wall-clearance arithmetic with a worked example. Prompt 10 then passed 10 of 10 in this round.
- **Earlier fix (Thu):** prompt 4 failed because the planner invented robot "stations" the request never asked for. Stations are now allowed only when the request says "reach" or "path", and the code removes any others.
- **This round (25 runs):** prompt 8 failed after 3 repairs. The request says "from the door", so the gate requires the robot to start in the doorway. The planner broke the rule four times because the gate message gave no numbers.
- **Fix 2 (gate message):** the message now states the measured distances and the exact robot_start to use. Re-test, prompt 8 three times: 3 of 3 pass, 1 repair each (traces 20261211-114732_8, 20261211-114815_8, 20261211-114847_8; these re-tests are not rows in the table above).

- **Fix 4 (corridor check):** checking the round 3 scenes by hand showed that in prompt 6 the trolley sat in the middle of the 2 m corridor, leaving 75 cm on each side, less than the 80 cm the brief requires, although the run was marked pass. Added a code check for corridors (every object must leave at least 80 cm free on one side) and a planner rule. Re-test, prompt 6 three times: 3 of 3 pass with the trolley against a wall (x = 0.73 or -0.73, about 1.48 m free; traces 20261211-125126_6, 20261211-125150_6, 20261211-125215_6). The prompt 6 row in the table above is from before this fix.

## Known limits (details in KNOWN_ISSUES.md)

- Prompt 2: the table says "pass" because the code checks and the verifier accepted it, but the chair ends up beside the desk, not under it. Every asset is a solid box, so objects cannot overlap.
- Prompt 7: there is no window object, so "near the window" is not modelled.
- Scenes use generated test furniture (boxes), not the lab's real assets; the robot radius 0.35 m is a placeholder.
- All three roles run on the Haiku model. Most prompts have a single official run.
