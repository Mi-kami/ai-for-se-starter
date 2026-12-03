# Round 2: precise prompt

Tool: Claude Code (VS Code extension, chat panel).

Prompt: the stub's comment was replaced with this docstring, and the AI was asked to implement it:

```python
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
```
