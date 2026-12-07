# Agent plan before execution
Agent: Claude Code VS Code extension, Plan mode (model shown in the panel: Opus 5.5, Medium).
Copied from the agent panel by the user. Screenshot: screenshots/01-plan.png

# Plan: add input validation to `gateway_refund`

## Context
`gateway_refund` ([gateway.py:54](python/src/payments/gateway.py#L54)) checks only that `charge_id` is non-empty. A zero or negative amount, or an unsupported currency, is still answered with `"status": "refunded"`. `gateway_charge` and `gateway_fee` already reject these inputs with `ValidationError`, so the refund will use the same checks and messages.

## Files I will read (already read for this plan)
- `python/src/payments/gateway.py`
- `python/src/errors.py`: `ValidationError` and `UpstreamError` already exist and both take `context=`.
- `python/tests/test_payments.py`: style is plain functions, `pytest.raises`, and `Decimal` literals.
- Before editing, I will also read `docs/conventions.md` and `docs/adr/0003-typed-exceptions.md`. If either conflicts with this plan, I'll stop and tell you.

## Files I will change (no others)
1. **`python/src/payments/gateway.py`**: only the body of `gateway_refund`. After the existing charge-id check, add:
   ```python
   if Decimal(amount) <= 0:
       raise ValidationError("refund amount must be positive", context={"amount": str(amount)})
   if currency.upper() not in SUPPORTED_CURRENCIES:
       raise ValidationError("unsupported currency", context={"currency": currency.upper()})
   ```
   The return dict, the function signature and the imports all stay the same, because `ValidationError` and `SUPPORTED_CURRENCIES` are already in scope.
2. **`python/tests/test_payments.py`**: add these tests directly after `test_refund_needs_a_charge_id` (line ~53):
   - `test_refund_rejects_a_zero_amount`: `Decimal("0")` raises `ValidationError`
   - `test_refund_rejects_a_negative_amount`: `Decimal("-5.00")` raises `ValidationError`
   - `test_refund_rejects_an_unsupported_currency`: `"JPY"` raises `ValidationError`
   - `test_refund_accepts_a_lower_case_currency_code`: `"gbp"` gives `currency == "GBP"` and `status == "refunded"`
   - `test_refund_checks_the_charge_id_before_the_amount`: `("", Decimal("-1"), "JPY")` raises `UpstreamError`, which proves the checks run in the right order

## Commands (run from `python/`)
1. `.venv\Scripts\python.exe -m pytest tests/test_payments.py -v`
2. `.venv\Scripts\python.exe -m pytest` (the full suite, expected 63 passed: 58 + 5)
3. `git diff -- src/payments/gateway.py tests/test_payments.py` to show you the full diff

## Not doing
No changes to `js/`, `payments_legacy/`, `reconcile.py`, routers or docs. No commit, push or branch. Anything else I notice goes in a list at the end.
