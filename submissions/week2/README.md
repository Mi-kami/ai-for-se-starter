# Week 2: Prompt teardown

**Upload this file:** [`Week2-Checkpoint-Submission.pdf`](Week2-Checkpoint-Submission.pdf). It covers all 5 checkpoint items plus the three activities.

| Folder / file | What it holds |
|---|---|
| `prompts/` | The exact prompts. `1-*` is the checkpoint pair (pricing bug), `2-*` and `3-*` are the extra rewrites, `4-debugging.md` is the hypothesis-driven debugging prompt, and `5-explain-file.md` asks for an explanation of `reconcile.py`. |
| `outputs/` | Claude Haiku's reply to each prompt, copied word for word. Each ran in a new session with no tools and no access to the repo. |
| `evidence/` | pytest and vitest output before the fix (red) and after it (green), the API check after the fix, and `verify_claims.py` with its output. That script checks the AI's claims against the real code. |
| `submission.template.html`, `build.py` | Source for the PDF. `python build.py` inlines `prompts/` and `outputs/` into `submission.html`, which is then printed to PDF. |

**Code change made this week:**
- The fix: in `tier_discount_for`, `quantity > 50` becomes `>= 50`, in both `python/src/orders/pricing.py` and `js/src/orders/pricing.js`.
- Regression tests at quantity 50 were added in both test suites.
- Results: pytest 44 passed, vitest 43 passed.
