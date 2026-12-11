"""Write box-shaped stand-in assets to fixtures/assets/<id>/physics.json.

size_m is [x, y, z] in metres: x = length along the front, y = depth, z = height (Z up),
the same shape the lab pipeline's read_physics() produces. Replace with real assets later.
"""
import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "fixtures" / "assets"

# id: (category, [x, y, z], mass_kg, static)
ASSETS = {
    "bed_single":    ("bed",           [2.00, 0.90, 0.50], 30.0, True),
    "bed_queen":     ("bed",           [2.00, 1.60, 0.50], 60.0, True),
    "bed_king":      ("bed",           [2.03, 1.93, 0.50], 80.0, True),
    "desk":          ("desk",          [1.20, 0.60, 0.75], 25.0, True),
    "chair":         ("chair",         [0.50, 0.50, 0.90], 5.0, False),
    "wardrobe":      ("wardrobe",      [1.00, 0.60, 2.00], 50.0, True),
    "bedside_table": ("bedside_table", [0.45, 0.40, 0.55], 8.0, False),
    "laundry_basket": ("basket",       [0.40, 0.40, 0.60], 2.0, False),
    "trolley":       ("trolley",       [1.00, 0.50, 1.00], 25.0, False),
}

for asset_id, (category, size, mass, static) in ASSETS.items():
    folder = OUT / asset_id
    folder.mkdir(parents=True, exist_ok=True)
    info = {"category": category, "size_m": size, "mass_kg": mass,
            "friction": 0.5, "static": static}
    (folder / "physics.json").write_text(json.dumps(info, indent=2) + "\n")
print(f"wrote {len(ASSETS)} assets to {OUT}")
