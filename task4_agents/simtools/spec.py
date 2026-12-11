import json, pathlib
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

SCHEMA_PATH = pathlib.Path(__file__).resolve().parent.parent / "scene_spec.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text())


def validate_spec(spec: dict) -> None:
    """Raise ValueError with a short, specific message if the spec breaks the schema."""
    branch = "refusal" if "refuse" in spec else "scene"
    schema = {"$schema": SCHEMA["$schema"], "$defs": SCHEMA["$defs"],
              "$ref": f"#/$defs/{branch}"}
    error = best_match(Draft202012Validator(schema).iter_errors(spec))
    if error is not None:
        where = "/".join(str(p) for p in error.absolute_path) or "top level"
        raise ValueError(f"scene spec invalid at {where}: {error.message}")
