# Scope review of the agent's plan (done before approving any edit)

| Plan item | Decision | Why |
|---|---|---|
| Read `gateway.py`, `errors.py` | approved | Both were in the instruction. |
| Read `tests/test_payments.py` | approved | Not in the instruction's "may read" list, but it is a target file. It has to be read to match the test style, so this is not scope creep. |
| Read `docs/conventions.md` and ADR 0003 before editing | approved | Both were in the instruction. It also promises to stop if either conflicts with the plan. |
| Change `gateway.py`, `gateway_refund` body only | approved | The code shown matches the specified messages, context keys and check order exactly. No new imports, and `SUPPORTED_CURRENCIES` and `ValidationError` are already imported. |
| Change `tests/test_payments.py`: 5 new tests | approved | They cover every example in the instruction, including the order check (`""`, `-1`, `"JPY"` → `UpstreamError`). The names read as sentences. |
| Any other file | none proposed | `js/`, `payments_legacy/`, `reconcile.py`, routers and docs are explicitly excluded. |
| Verification | approved | It runs both the targeted and the full test suite, and shows the diff. |
| Claim "58 + 5 = 63 tests" | checked independently | `pytest` on `week4-agent` before any change: **58 passed**. |

**Rejected files:** none, because the agent proposed nothing outside the two target files.
**Revised instruction:** not needed. The plan was not too broad.

**Points to watch while it runs (reviewed again in the final diff):**
1. `test_refund_accepts_a_lower_case_currency_code` asserts both `currency` and `status`. That's acceptable as one behaviour ("a lower-case code is accepted and normalised"), but if it grows further it should be split.
2. Process note: the agent ran in an existing Claude Code conversation (the Week 3 one, titled "Shared money_round rounding refactor") rather than a fresh one. So its plan may have used earlier context. It did not widen scope because of it.
