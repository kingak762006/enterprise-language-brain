import json


def load_json(value, default=None):
    """Safely parse JSON stored as text in SQLite."""
    if default is None:
        default = {}
    if value is None:
        return default
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except Exception:
        return default


def dump_json(value):
    """Serialize to JSON string for SQLite storage."""
    if value is None:
        return "{}"
    if isinstance(value, str):
        return value
    return json.dumps(value)
