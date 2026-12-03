# Round 1 output: generated from the comment "# Parse the config" alone.
import json


def settings_load(path: str) -> Settings:
    # Parse the config
    with open(path) as f:
        data = json.load(f)
    return Settings(**data)
