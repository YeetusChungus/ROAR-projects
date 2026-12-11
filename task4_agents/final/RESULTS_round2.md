# Task 4 results

Built Fri 11 Dec 2026 11:50 from runs_20261211-1127.tsv.

| Run | Prompt | Outcome | Repairs | Calls | Turns | Time | Tokens in / out | Cost | Main failure reason | Trace |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | pass | 0 | 3 | 10 | 28.0 s | 169134 / 4178 | $0.0108 | - | 20261211-112718_1.jsonl |
| 2 | 2 | pass | 2 | 9 | 34 | 156.0 s | 632919 / 28155 | $0.0349 | - | 20261211-112746_2.jsonl |
| 3 | 3 | pass | 0 | 3 | 10 | 25.0 s | 168644 / 3755 | $0.0106 | - | 20261211-113023_3.jsonl |
| 4 | 4 | pass | 0 | 3 | 10 | 25.0 s | 168590 / 3777 | $0.0105 | - | 20261211-113049_4.jsonl |
| 5 | 5 | pass | 0 | 3 | 10 | 34.0 s | 167141 / 4579 | $0.0106 | - | 20261211-113115_5.jsonl |
| 6 | 6 | pass | 0 | 3 | 10 | 21.0 s | 168046 / 2381 | $0.0098 | - | 20261211-113149_6.jsonl |
| 7 | 7 | pass | 2 | 10 | 31 | 100.0 s | 536269 / 16693 | $0.0332 | - | 20261211-113210_7.jsonl |
| 8 | 8 | fail | 3 | 4 | 4 | 54.0 s | 95714 / 10946 | $0.0151 | 3 repair rounds used - robot start is not inside the doorway | 20261211-113350_8.jsonl |
| 9 | 9 | refused | - | 1 | 1 | 5.0 s | 23603 / 524 | $0.0026 | A king bed is 2.03 x 1.93 m, so it cannot fit in a 2 x 2 m room. At yaw 0 it is 2.03 m across x, and at yaw 1.5708 it is 2.03 m along y. Either way it exceeds the 2 m width, before the 0.02 m wall clearance. | 20261211-113444_9.jsonl |
| 10 | 1 | pass | 0 | 3 | 10 | 25.0 s | 169453 / 3941 | $0.0086 | - | 20261211-113450_1.jsonl |
| 11 | 5 | pass | 0 | 3 | 10 | 34.0 s | 168822 / 5551 | $0.0113 | - | 20261211-113515_5.jsonl |
| 12 | 9 | refused | - | 1 | 1 | 5.0 s | 23603 / 370 | $0.0004 | bed_king is 2.03 m x 1.93 m, and a 2 x 2 m room cannot hold it in either orientation. Along the 2.03 m side it is wider than the 2.0 m room, and it needs at least 2.07 m of clearance from the walls. | 20261211-113549_9.jsonl |
| 13 | 1 | pass | 0 | 3 | 10 | 25.0 s | 169279 / 3719 | $0.0085 | - | 20261211-113554_1.jsonl |
| 14 | 5 | pass | 0 | 3 | 10 | 25.0 s | 169045 / 3855 | $0.0086 | - | 20261211-113619_5.jsonl |
| 15 | 9 | refused | - | 1 | 1 | 4.0 s | 23603 / 308 | $0.0004 | A king bed is 2.03 x 1.93 m, which is wider than the 2 x 2 m room in either orientation, so it cannot fit with the required wall clearance. | 20261211-113644_9.jsonl |
| 16 | 10 | pass | 0 | 3 | 10 | 28.0 s | 169603 / 4418 | $0.0110 | - | 20261211-113649_10.jsonl |
| 17 | 10 | pass | 0 | 3 | 10 | 33.0 s | 169687 / 5613 | $0.0117 | - | 20261211-113717_10.jsonl |
| 18 | 10 | pass | 0 | 3 | 10 | 31.0 s | 170019 / 5358 | $0.0116 | - | 20261211-113750_10.jsonl |
| 19 | 10 | pass | 0 | 3 | 10 | 33.0 s | 169125 / 5386 | $0.0114 | - | 20261211-113821_10.jsonl |
| 20 | 10 | pass | 0 | 3 | 10 | 42.0 s | 169181 / 7634 | $0.0126 | - | 20261211-113854_10.jsonl |
| 21 | 10 | pass | 0 | 3 | 10 | 32.0 s | 169121 / 5359 | $0.0114 | - | 20261211-113936_10.jsonl |
| 22 | 10 | pass | 0 | 3 | 10 | 37.0 s | 169120 / 6354 | $0.0119 | - | 20261211-114008_10.jsonl |
| 23 | 10 | pass | 0 | 3 | 10 | 33.0 s | 169392 / 5506 | $0.0115 | - | 20261211-114045_10.jsonl |
| 24 | 10 | pass | 0 | 3 | 10 | 32.0 s | 169910 / 5585 | $0.0117 | - | 20261211-114119_10.jsonl |
| 25 | 10 | pass | 0 | 3 | 10 | 34.0 s | 169269 / 5744 | $0.0116 | - | 20261211-114151_10.jsonl |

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
| 8 | 1 | 0 / 1 |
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

## Known limits (details in KNOWN_ISSUES.md)

- Prompt 2: the table says "pass" because the code checks and the verifier accepted it, but the chair ends up beside the desk, not under it. Every asset is a solid box, so objects cannot overlap.
- Prompt 7: there is no window object, so "near the window" is not modelled.
- Scenes use generated test furniture (boxes), not the lab's real assets; the robot radius 0.35 m is a placeholder.
- All three roles run on the Haiku model. Most prompts have a single official run.
