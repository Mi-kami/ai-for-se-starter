# Week 3: In-editor AI assistance

**Upload this file:** [`Week3-Checkpoint-Submission.pdf`](Week3-Checkpoint-Submission.pdf).

**AI tool used:** Claude Code, the VS Code extension. It works through a chat panel and does not show inline suggestions.

| Folder / file | What it holds |
|---|---|
| `prompts/` | The exact prompts: `round1-vague.md` and `round2-precise.md` for `settings_load`, and `refactor-prompt.md` for the money rounding refactor. |
| `outputs/` | The AI's output for each prompt, plus `vague-vs-precise.md`, which compares the two rounds. |
| `evidence/` | The refactor diff as applied, the line-by-line review written before tests ran, two mutation checks, and pytest logs. |
| `submission.template.html`, `build.py` | Source for the PDF. `python build.py` builds `submission.html` with the files above inlined. Print that page to PDF from a browser, or run headless Edge with `--print-to-pdf`. |

**Code changes made this week (branch `week3-refactor`):**
- `money_round` in `python/src/common/money.py` replaces six copies of the rounding code in `orders/pricing.py` and `payments/gateway.py`.
- `settings_load(path)` in `python/src/common/config.py` is built from the precise prompt, with tests in `tests/test_config.py`.
- pytest: 58 passed.
