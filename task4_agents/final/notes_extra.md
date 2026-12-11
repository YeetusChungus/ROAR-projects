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
