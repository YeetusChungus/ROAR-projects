import json, pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "fixtures" / "assets"


def list_assets(category: str | None = None) -> list[dict]:
    if not ASSETS.is_dir():
        raise FileNotFoundError(f"asset folder not found: {ASSETS}")
    items = []
    for p in sorted(ASSETS.glob("*/physics.json")):
        info = json.loads(p.read_text())
        if not category or info.get("category") == category:
            items.append({"id": p.parent.name, **info})
    return items


def get_asset_info(asset_id: str) -> dict:
    for a in list_assets():
        if a["id"] == asset_id:
            return a
    valid = sorted(a["id"] for a in list_assets())
    raise ValueError(f"unknown asset id '{asset_id}'. Valid ids: {valid}")
