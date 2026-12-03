# Round 2 output: generated from the precise docstring (now live in python/src/common/config.py).
import json
from dataclasses import fields


_SETTINGS_KEYS = frozenset(f.name for f in fields(Settings))
_REQUIRED_KEYS = ("database_url", "gateway_url")


def settings_load(path: str) -> Settings:
    """Load Settings from a JSON file at `path`.

    - The file must hold one JSON object; anything else -> ValueError.
    - database_url and gateway_url are required: missing -> KeyError
      (same contract as settings_from_env).
    - Optional keys fall back to the Settings dataclass defaults.
    - gateway_timeout_s is cast to float, cache_ttl_s to int.
    - supported_currencies (a JSON list) becomes a tuple of str.
    - Unknown keys -> ValueError naming them (catches typos).
    - Missing file -> FileNotFoundError (let open() raise it).
    """
    with open(path, encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"{path}: invalid JSON: {e}") from e

    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a JSON object, got {type(data).__name__}")

    unknown = sorted(set(data) - _SETTINGS_KEYS)
    if unknown:
        raise ValueError(f"{path}: unknown settings keys: {', '.join(unknown)}")

    for key in _REQUIRED_KEYS:
        if key not in data:
            raise KeyError(key)

    kwargs = dict(data)
    if "gateway_timeout_s" in kwargs:
        kwargs["gateway_timeout_s"] = float(kwargs["gateway_timeout_s"])
    if "cache_ttl_s" in kwargs:
        kwargs["cache_ttl_s"] = int(kwargs["cache_ttl_s"])
    if "supported_currencies" in kwargs:
        kwargs["supported_currencies"] = tuple(str(c) for c in kwargs["supported_currencies"])
    return Settings(**kwargs)
