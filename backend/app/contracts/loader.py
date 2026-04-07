import json
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator

_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SCHEMA_DIR = _ROOT / "contracts" / "exercises"


@lru_cache
def _validator(name: str) -> Draft202012Validator:
    path = _SCHEMA_DIR / f"{name}.schema.json"
    with open(path, encoding="utf-8") as f:
        schema = json.load(f)
    return Draft202012Validator(schema)


def validate_exercise_payload(exercise_type: str, payload: dict) -> None:
    """Raises jsonschema.ValidationError if invalid."""
    mapping = {"mcq": "mcq", "python_code": "python_code"}
    key = mapping.get(exercise_type)
    if not key:
        raise ValueError(f"Unknown exercise type: {exercise_type}")
    validator = _validator(key)
    validator.validate(payload)
