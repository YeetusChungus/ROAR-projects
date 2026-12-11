# Next steps: using this on a real lab robot or at larger scale
Time figures are rough estimates by the author, not measurements.

## What to do, in order
| Step | Why | Effort |
|---|---|---|
| 1. Use the real furniture assets from ~/sim_pipeline | tests currently use boxes; masses and friction in the lab pack are estimates, not measured | 1 to 2 days (convert .glb colliders to MuJoCo meshes, measure mass and friction) |
| 2. Get the real W2 footprint and model | the robot is a circle of 0.35 m | 0.5 day for the footprint; 2 to 3 days for a full robot model |
| 3. Check the relations in code (touching a wall, near, between, path width) | removes reliance on the verifier model for these | about 1 day |
| 4. Handle "under the desk" | solid boxes cannot overlap | 0.5 day (open desk model) or accept and document |
| 5. Run each prompt 3 or more times | one run per prompt is too few to trust | 30 runs take about 30 min of compute |
| 6. Try a stronger model for the planner only | fewer repairs | 1 hour to test |
| 7. Clean the repo and commit | .bak files, patch scripts | 30 min |

## Using it at larger scale
- A run takes about 30 s and costs about $0.01 to $0.03 by Claude Code's own estimate. 1000 scenes would take about 9 hours one after another.
- The real limit is the shared Pro account (about 15 agent runs a day). Large batches need an API account with a budget, and parallel runs.
- Rendering and checks are CPU only (no GPU needed).

## Risks
- Model variation: the same request can pass or need repairs; measure with many runs before trusting a result.
- Keyword rules can miss a request worded differently ("get to the desk").
- The robot check is a floor-grid reachability test with a circle: it says nothing about arm reach, turning or dynamics.
- Box colliders and estimated mass and friction mean a scene that passes here may behave differently in Isaac Sim or on the real robot.
- Claude Code behaviour and versions change; pin the version (SETUP.md lists the one used).
