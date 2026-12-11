# RUNBOOK (draft, 2026-12-04)

## Source
Lab pipeline: workstation ~/sim_pipeline (Fei's sim_pipeline). Copy goes to pipeline_src/ (not committed).
No README or handover notes in the folder. Script docstrings are the only documentation.

## Conventions (build_scene.py docstring)
Metres, Z up, room centred on the origin, furniture pos = footprint centre on the floor,
yaw about +Z, furniture front = local +x.

## Folder layout
- assets/hotel_5x4m/objects: bed, table, chair_1, chair_2, sofa as .glb + .png
- assets/hotel_5x4m/world: room_collider.glb (1.8 MB); room.ply and room_splat.usdz (342 MB, visuals only, not needed)
- assets/hotel_5x4m/physics.json: one file per pack. Keys: units, up_axis (Y), world, objects[]
  object keys: name, mesh, type (static/dynamic), collider, mass_kg, friction, measurements{size_x,size_y,size_z}
  size_y is height in the file frame; read_physics converts to size_m = [x, depth, height] (Z up)
  values_from is "claude": mass and friction are estimates, not measured
- isaac/: build_scene.py, physics_checks.py, record_video.py, splat_check.py, layout_map.json, test_layout_5x4.json, out/, cache/
- tools/glb_webp_to_png.py

## Functions
| Function | File | Needs Isaac | Our use |
|---|---|---|---|
| read_physics, glb_extents | build_scene | no | get_asset_info, list_assets |
| footprint_corners, half_extent | build_scene, physics_checks | no | overlap checks (own version in simtools/layout.py) |
| make_plan, print_plan | build_scene | no | placement plan shape for compose_scene |
| build_stage, build | build_scene | yes (USD) | replace with MuJoCo XML builder |
| run_one, run_all (drop, block, push) | physics_checks | yes | re-implement in MuJoCo validate_scene |
| approach | physics_checks | not read | robot approach points, candidate stations |
| floor_map, erode, plan_route, clearance_at, draw_route | record_video | no (numpy) | run_robot_check, render_preview |
| record | record_video | yes | not used |
| splat_check, glb_webp_to_png | splat_check, tools | no | not used |
Bodies of approach, half_extent and plan_route not yet read.

## Physics checks (physics_checks.py docstring)
- drop: from 0.5 m, must land and rest
- block: robot cylinder r 0.25 m, 1.0 m tall, 0.5 m/s, 200 N limit, must stop at the object edge
- push: dynamic objects pushed along the longest side, must move >= 10 cm and stay upright
Reference results: isaac/out/checks/physics_checks.json

## Our stand-in assets (fixtures/assets, made by scripts/make_fixture_assets.py)
Nine box assets: bed_single, bed_queen, bed_king, desk, chair, wardrobe, bedside_table, laundry_basket, trolley.
Format: category, size_m [x, y, z], mass_kg, friction, static. bed_king is 2.03 x 1.93 m so it cannot fit a 2 x 2 m room.

## Gaps
No wardrobe, bedside table, laundry basket, trolley, single or king bed, W2 robot model in the lab pack.
Room is one fixed 5 x 4 m mesh; other sizes need walls built from boxes.
