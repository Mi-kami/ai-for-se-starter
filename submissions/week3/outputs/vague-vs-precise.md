# settings_load: vague prompt vs. precise prompt

**How this was done:** I used Claude Code (the VS Code extension's chat panel), not Copilot inline ghost text. The AI got the stub in `python/src/common/config.py` with each prompt, I pasted its output into the editor, and I reviewed it there. The comparison measures the same thing as the Copilot exercise: how much the wording of the in-editor comment decides the code you get back. The difference is in how the suggestion appears, not in what is being compared.

## Round 1: `# Parse the config`

```python
with open(path) as f:
    data = json.load(f)
return Settings(**data)
```

It looks reasonable, but the comment left everything open, so the AI had to guess:

| Gap | What happens |
|---|---|
| File format guessed (JSON) | Nothing in the comment says JSON. YAML or TOML would have been an equally fair guess. |
| `supported_currencies` stays a `list` | The dataclass is frozen and expects a tuple, so a mutable list ends up inside an "immutable" object. |
| No type casting | `"cache_ttl_s": "60"` stays a string, and the error only shows up later, somewhere else. |
| Typo'd key such as `cache_ttl` | Fails with a `TypeError` about an unexpected keyword argument, which reads like a code bug rather than bad config. |
| Missing required key | Fails with a `TypeError` instead of the `KeyError` contract that `settings_from_env` uses. |
| Bad JSON / non-object JSON | Raw `JSONDecodeError`, or a confusing `TypeError` for a JSON list. |
| No encoding | Uses the platform default, which on Windows is not UTF-8. |

## Round 2: precise docstring

The comment became a contract: JSON only, required keys raise KeyError, optional keys use the dataclass defaults, explicit casts, currencies as a tuple, unknown keys raise ValueError, a missing file raises FileNotFoundError. The output (now in `config.py`) does each of these, and `python/tests/test_config.py` tests each one (8 tests).

## Result
- Full suite: **58 passed** (the 50 from the refactor plus 8 new tests).
- Mutation check: I disabled the unknown-key check and the suite caught it. See `evidence/config-mutation-check.txt`.

**Takeaway:** a vague comment gets you the happy path, and the AI quietly chooses the format, the error types and the edge cases. A precise comment turns those choices into requirements you can test.
