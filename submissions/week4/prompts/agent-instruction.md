**Task:** add input validation to `gateway_refund` in the Python service, and add tests for it.

**Why:** `gateway_charge` rejects a non-positive amount and `gateway_fee` rejects unsupported currencies, but `gateway_refund` accepts anything. A refund of `Decimal("0")`, `Decimal("-5.00")` or currency `"JPY"` is acknowledged as `"status": "refunded"`.

**Target files (the ONLY files you may change):**
1. `python/src/payments/gateway.py`: only the body of `gateway_refund`.
2. `python/tests/test_payments.py`: add new test functions at the end of the refund tests.

You may READ `python/src/errors.py`, `docs/conventions.md` and `docs/adr/0003-typed-exceptions.md` for context. You don't need to read anything else.

**Expected behaviour, in this order inside `gateway_refund`:**
1. Keep the existing check unchanged: an empty `charge_id` raises `UpstreamError("refund needs a charge id")`.
2. `Decimal(amount) <= 0` raises `ValidationError("refund amount must be positive", context={"amount": str(amount)})`.
3. If `currency.upper()` is not in `SUPPORTED_CURRENCIES`, raise `ValidationError("unsupported currency", context={"currency": currency.upper()})`.
4. Otherwise, return exactly the same dict as today.

**Examples:**
- `gateway_refund("ch_1", Decimal("10.00"), "gbp")` returns `"currency": "GBP"` and `"status": "refunded"` (unchanged behaviour).
- `gateway_refund("ch_1", Decimal("0"), "GBP")` raises `ValidationError`.
- `gateway_refund("ch_1", Decimal("10.00"), "JPY")` raises `ValidationError`.
- `gateway_refund("", Decimal("-1"), "JPY")` raises `UpstreamError` (the charge id is checked first).

**Constraints:**
- Money stays `Decimal`. Never use `float`.
- Don't change the function signature, the return value, or any other function. Don't add helpers or move code.
- Raise the existing typed errors from `src/errors.py`. Don't add new exception classes.
- Tests: pytest functions, no classes, one behaviour per test, sentence-style names (e.g. `test_refund_rejects_a_zero_amount`). Match the style of the existing tests in the file.

**Tests to run** (from the `python/` folder; on Windows use `.venv\Scripts\python.exe`):
1. `.venv\Scripts\python.exe -m pytest tests/test_payments.py -v`
2. `.venv\Scripts\python.exe -m pytest` (the full suite must still pass)

**Non-goals (do NOT do these):**
- Don't touch the JavaScript port (`js/`), `payments_legacy/`, `reconcile.py`, routers, docs or any other file.
- Don't "fix" other things you notice. List them at the end instead.
- Don't commit, push or create branches.

**Process:** first reply with a **plan only**, before editing anything. The plan should list:
- every file you will read;
- every file you will change;
- each test you will add;
- the commands you will run.

Wait for my approval before making any change. When you're done, show the full diff and the test output.
