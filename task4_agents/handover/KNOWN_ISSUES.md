# Known issues

## Errors we hit, with exact text and fix
| # | Error text | Cause | Fix |
|---|---|---|---|
| 1 | `E: Invalid operation intstall` | typo in the apt command | `sudo apt install -y git libosmesa6` |
| 2 | `curl: (22) The requested URL returned error: 404` | installer URL for uv or Claude Code not reachable | installed uv with `pipx install uv`, Claude Code with `npm install -g @anthropic-ai/claude-code` |
| 3 | pytest: `test_writes_two_pngs_that_are_not_blank` failed, extra key `plan` | render_preview now also writes a plan picture | updated tests/test_render.py to expect `{"top","angled","plan"}` |
| 4 | `ERROR: file or directory not found: tests/test_spec_checks.py` | file was never created (paste cut off) | created the file again; check with `ls tests` |
| 5 | verifier failed good scenes ("chair overlaps desk") | a model cannot measure from a picture | all measurements moved into code (simtools/gate.py); the verifier gets an exact-scale plan picture |
| 6 | `station laundry_basket is within 27 cm of bed_queen_0` (prompt 4) | the planner invented robot stations the request never asked for | stations only if the request says "reach" or "path"; `gate.normalize` removes the rest |
| 7 | `bed_queen #0: outside the 5 x 4 m room` (prompt 10 variants) | planner put the centre of an object "against a wall" at or past the wall | planner prompt now has the footprint and wall-clearance arithmetic with an example |
| 8 | `robot start is not inside the doorway` (prompt 8, four times) | the message gave no numbers, so the planner could not fix it | the message now states the measured distances and the exact robot_start to use |
| 9 | `AttributeError: 'str' object has no attribute 'get'` in report.py | one raw trace line had a plain-text `message` | report.py checks the type before reading it |
| 10 | pictures in a report show as broken icons in VS Code | a single file was opened without its folder (and Restricted Mode) | open the folder with `code .`, click Trust |
| 11 | `explorer.exe reports` opened Documents, not the folder | explorer was started in a different place | use `code .` or `explorer.exe "$(wslpath -w reports)"` |
| 12 | `requirements.txt` pinned mcp 2.3.0 but the working environment had mcp 1.30.0 | file was not exported from the working environment | re-exported with `uv pip freeze > handover/requirements.txt` |

## Limits (not errors)
1. **Prompt 2 (chair under the desk)** passes the checks but the chair ends up beside the desk. Every asset is a solid box, so objects cannot overlap.
2. **Prompt 7:** there is no window object; "near the window" is not modelled.
3. **Test furniture, not real assets.** Scenes use boxes from scripts/make_fixture_assets.py, not the assets in ~/sim_pipeline.
4. **Robot size is a placeholder** (0.35 m radius); the real W2 footprint is not known.
5. **Relations are mostly not checked by code** (touching a wall, near, between, path width). They were checked by hand for the final runs; the verifier model can still pass a scene that breaks one.
6. **Variation between runs.** Prompt 8 passed in round 1 and failed in round 2 before fix 8; prompts 2 and 7 needed 2 repairs. Most prompts have one official run.
7. **Keyword rules are crude.** The door rule applies when the request contains "door"; stations only when it contains "reach" or "path".
8. **All roles run on Haiku** to save credits; a stronger planner may need fewer repairs.
9. **Cost figures** are Claude Code's own usage estimate on a Pro plan, not an invoice.
10. **Official runs were done in the daytime on Fri 11 Dec**, not Thu after 18:00.
11. **Housekeeping:** the repo has .bak files and one-off patch scripts (apply_wiring.py, patch_stations.py); safe to delete.

## Found by the reproducibility check (Fri 11 Dec)
- `.mcp.json` pointed at the author's own folder (`/home/vib/sprint_dec26/task4_agents/.venv/bin/python`), so a fresh copy silently used the original environment. Fixed: the command is now the relative path `.venv/bin/python`.
- The planner sometimes adds an object the request did not name (a bedside table in one prompt 1 run). The checks still pass, so it is not caught. Fixed in round 3 with the planner rule "use only the objects the request names": prompt 1 then had exactly four objects in 3 of 3 runs.

## Found by checking round 3 scenes by hand
- Prompt 6 was marked pass although the trolley sat in the middle of the 2 m corridor (75 cm free each side, brief needs 80 cm). No check covered it. Fixed with a corridor check in simtools/gate.py (`_corridor_problems`) and a planner rule; re-test 3 of 3 pass. The same hand check is still needed for the other relations (see NEXT_STEPS.md, step 3).

## explainer.pdf not in the pack
The explainer deck was shown live at Review 3 (Fri 11 Dec). The PDF export was not completed because the browser download did not reach the lab computer. To fix: open the deck, print it to PDF (landscape, background graphics on), and save it as handover/explainer.pdf.
