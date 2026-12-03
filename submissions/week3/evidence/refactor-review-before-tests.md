# Line-by-line review of the AI refactor diff (done BEFORE running any tests)

Source: `outputs/refactor-ai-output.md`. It was applied as-is with `git apply --recount`, and the applied version is saved in `refactor-ai-diff-as-applied.diff`.

## python/src/common/money.py (new): ACCEPTED

| Line | Verdict | Reason |
|---|---|---|
| 1 docstring | accept | Module purpose stated. `common/` is for code that more than one package needs; orders and payments both use this. |
| 3 `from decimal import ROUND_HALF_UP, Decimal` | accept | Standard library only. |
| 5 `_CENTS = Decimal("0.01")` | accept | Built from a string, not a float (ADR 0001). Private name. |
| 8–10 `money_round` | accept | `Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP)` is the same expression as the six old call sites, so behaviour is unchanged. It has a type hint and a one-line docstring. |

## python/src/orders/pricing.py: ACCEPTED

| Hunk | Verdict | Reason |
|---|---|---|
| Imports: `ROUND_HALF_UP` dropped; `from ..common.money import money_round` added | accept | `ROUND_HALF_UP` has no other use in the file (checked with grep). The local imports stay alphabetical: common, errors, protocols. |
| `_CENTS` removed | accept | Nothing else in the file uses it. |
| `line_total`: `net.quantize(...)` becomes `money_round(net)` | accept | `net` is already a `Decimal`, so `Decimal(net)` inside the helper changes nothing. |
| `order_total`: `total.quantize(...)` becomes `money_round(total)` | accept | Same reasoning as `line_total`. |

## python/src/payments/gateway.py: ACCEPTED

| Hunk | Verdict | Reason |
|---|---|---|
| Imports and `_CENTS` removal | accept | Same check as `pricing.py`. `Decimal` is still used, for `FEE_RATE` and `FEE_FIXED`. |
| `gateway_fee` and `gateway_net` | accept | Direct one-for-one swap. |
| `gateway_charge` / `gateway_refund`: `str(Decimal(amount).quantize(...))` becomes `str(money_round(amount))` | accept | The helper does `Decimal(amount)` itself, so the result and its `str()` form are identical. |
| The fee is computed twice in `gateway_charge` | not changed | The AI noticed this and correctly left it alone. It's out of scope for a pure refactor. |

## python/tests/test_money.py (new): ACCEPTED WITH CHANGES

| Test | Verdict | Reason |
|---|---|---|
| `test_money_round_rounds_half_up` (3.335 → 3.34) | accept | It is the core rule. |
| `test_money_round_rounds_down_below_half` | accept | |
| `test_money_round_rounds_negative_half_away_from_zero` | accept | `ROUND_HALF_UP` rounds ties away from zero, so -3.335 → -3.34 is right. |
| `test_money_round_pads_to_two_decimal_places` | **changed by hand** | Its first assert, `result == Decimal("2.50")`, proves nothing, because `Decimal("2.5") == Decimal("2.50")` is already `True` (checked). Only the exponent assert actually tests padding. I kept that single assert, which also keeps one behaviour per test. |
| `test_money_round_leaves_exact_cents_unchanged` | accept | |
| `test_money_round_returns_zero_as_two_places` | **rejected (deleted)** | `Decimal("0") == Decimal("0.00")` is `True` even if `money_round` does nothing, so the test can never fail. Padding is already covered by the test above. |

## Checked and deliberately NOT changed

- **`payments_legacy/gateway.py`** has its own `_CENTS`, but it rounds with **`ROUND_DOWN`**. A blind "replace every quantize" would have silently changed legacy fee maths. The prompt's scope (two files) kept the AI away from it, and it stays untouched. The module is also marked "Do not import".
- **The JS port** is out of scope for this refactor. I chose a Python-only refactor.
- **AI assumption about `src/common/__init__.py`:** the file doesn't exist, but `src/common/` is already imported as a namespace package (`from ..common import db` in `orders/service.py`). No file is needed.
- **AI assumption about the test import `from src...`:** it matches the existing tests (e.g. `tests/test_pricing.py`).

---

## Added AFTER the first test run: the mutation check found a gap

- **What I ran:** the full suite with `money_round` temporarily switched to `ROUND_HALF_EVEN` (banker's rounding). Only an unrelated payments test failed (`test_charge_reports_the_net`). **None of the new `money_round` tests failed.**
- **Why:** `3.335` rounds to `3.34` under both half-up and half-even, because 4 is even. The "rounds half up" test used the example from **my own prompt**, so it couldn't tell the two rules apart.
- **Manual change:** I added `test_money_round_does_not_use_bankers_rounding`, which expects `2.345` to give `2.35` (half-even would give `2.34`). I re-ran the mutation and this test now fails as it should (`mutation-check.txt`). With the real code back in place, the suite is **50 passed**.
