# Week 4: Agent mode with scope control

**Upload this file:** [`Week4-Checkpoint-Submission.pdf`](Week4-Checkpoint-Submission.pdf). It is the review memo and covers all 6 checkpoint items.

| Folder / file | What it holds |
|---|---|
| `prompts/agent-instruction.md` | The agent instruction, exactly as it was pasted into Claude Code. |
| `outputs/agent-plan.md` | The agent's plan before execution, written in Plan mode. |
| `outputs/agent-final-message.md` | The agent's report after execution, including its "Noticed, not changed" list. |
| `evidence/scope-review.md` | My review of the plan before approving: approved files, rejected files and the decision. |
| `evidence/agent-diff.diff` / `final-diff.diff` | The agent's diff, and the final diff after my one added test. |
| `evidence/mutation-checks.txt` | Four mutations of `gateway_refund`. Number 4 was not caught until I added a test by hand. |
| `evidence/pytest-*.txt` | My own test runs: 63 passed after the agent, 64 after my added test. |
| `screenshots/` | The agent panel showing the plan, the diff and the test output. |
| `submission.template.html`, `build.py` | Source for the PDF. |

**The change:** `gateway_refund` now rejects a non-positive amount and an unsupported currency. Six refund tests were added: five by the agent and one by hand.
