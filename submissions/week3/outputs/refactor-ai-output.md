## Unified diff

```diff
diff --git a/python/src/common/money.py b/python/src/common/money.py
new file mode 100644
--- /dev/null
+++ b/python/src/common/money.py
@@ -0,0 +1,10 @@
+"""Money helpers shared across packages."""
+
+from decimal import ROUND_HALF_UP, Decimal
+
+_CENTS = Decimal("0.01")
+
+
+def money_round(amount: Decimal) -> Decimal:
+    """Round an amount half-up to the minor unit (two decimal places)."""
+    return Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP)
diff --git a/python/src/orders/pricing.py b/python/src/orders/pricing.py
--- a/python/src/orders/pricing.py
+++ b/python/src/orders/pricing.py
@@ -9,13 +9,12 @@
     200 +      20%
 """
 
-from decimal import ROUND_HALF_UP, Decimal
+from decimal import Decimal
 
+from ..common.money import money_round
 from ..errors import ValidationError
 from ..protocols import OrderValidator
 
-_CENTS = Decimal("0.01")
-
 TIERS = (
     (1, 9, Decimal("0.00")),
     (10, 49, Decimal("0.05")),
@@ -42,15 +41,15 @@
     gross = Decimal(unit_price) * quantity
     discount = tier_discount_for(quantity)
     net = gross * (Decimal("1") - discount)
-    return net.quantize(_CENTS, rounding=ROUND_HALF_UP)
+    return money_round(net)
 
 
 def order_total(lines: list[dict]) -> Decimal:
     """Sum of every discounted line total."""
     total = Decimal("0")
     for line in lines:
         total += line_total(Decimal(str(line["unit_price"])), int(line["quantity"]))
-    return total.quantize(_CENTS, rounding=ROUND_HALF_UP)
+    return money_round(total)
 
 
 def order_price_check(payload: dict, validator: OrderValidator) -> Decimal:
diff --git a/python/src/payments/gateway.py b/python/src/payments/gateway.py
--- a/python/src/payments/gateway.py
+++ b/python/src/payments/gateway.py
@@ -3,12 +3,11 @@
 This is the live client. Anything in payments_legacy/ is not.
 """
 
-from decimal import ROUND_HALF_UP, Decimal
+from decimal import Decimal
 
+from ..common.money import money_round
 from ..errors import UpstreamError, ValidationError
 
-_CENTS = Decimal("0.01")
-
 SUPPORTED_CURRENCIES = ("GBP", "EUR", "USD", "SEK")
 
 # Fee schedule agreed with the processor in 2024: percentage plus a fixed part.
@@ -27,23 +26,23 @@
     if currency not in SUPPORTED_CURRENCIES:
         raise ValidationError("unsupported currency", context={"currency": currency})
     fee = Decimal(amount) * FEE_RATE + FEE_FIXED[currency]
-    return fee.quantize(_CENTS, rounding=ROUND_HALF_UP)
+    return money_round(fee)
 
 
 def gateway_net(amount: Decimal, currency: str) -> Decimal:
     """What lands in our account after the processor takes its cut."""
     net = Decimal(amount) - gateway_fee(amount, currency)
-    return net.quantize(_CENTS, rounding=ROUND_HALF_UP)
+    return money_round(net)
 
 
 def gateway_charge(customer_id: str, amount: Decimal, currency: str) -> dict:
     """Place a charge. Returns the processor's acknowledgement."""
     if Decimal(amount) <= 0:
         raise ValidationError("charge amount must be positive", context={"amount": str(amount)})
     fee = gateway_fee(amount, currency)
     return {
         "customer_id": customer_id,
-        "amount": str(Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP)),
+        "amount": str(money_round(amount)),
         "currency": currency.upper(),
         "fee": str(fee),
         "net": str(gateway_net(amount, currency)),
@@ -57,7 +56,7 @@
         raise UpstreamError("refund needs a charge id")
     return {
         "charge_id": charge_id,
-        "amount": str(Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP)),
+        "amount": str(money_round(amount)),
         "currency": currency.upper(),
         "fee_returned": "0.00",
         "status": "refunded",
diff --git a/python/tests/test_money.py b/python/tests/test_money.py
new file mode 100644
--- /dev/null
+++ b/python/tests/test_money.py
@@ -0,0 +1,29 @@
+from decimal import Decimal
+
+from src.common.money import money_round
+
+
+def test_money_round_rounds_half_up():
+    assert money_round(Decimal("3.335")) == Decimal("3.34")
+
+
+def test_money_round_rounds_down_below_half():
+    assert money_round(Decimal("3.334")) == Decimal("3.33")
+
+
+def test_money_round_rounds_negative_half_away_from_zero():
+    assert money_round(Decimal("-3.335")) == Decimal("-3.34")
+
+
+def test_money_round_pads_to_two_decimal_places():
+    result = money_round(Decimal("2.5"))
+    assert result == Decimal("2.50")
+    assert result.as_tuple().exponent == -2
+
+
+def test_money_round_leaves_exact_cents_unchanged():
+    assert money_round(Decimal("3.33")) == Decimal("3.33")
+
+
+def test_money_round_returns_zero_as_two_places():
+    assert money_round(Decimal("0")) == Decimal("0.00")
```

## Call sites changed (6)

1. `python/src/orders/pricing.py`, `line_total`
2. `python/src/orders/pricing.py`, `order_total`
3. `python/src/payments/gateway.py`, `gateway_fee`
4. `python/src/payments/gateway.py`, `gateway_net`
5. `python/src/payments/gateway.py`, `gateway_charge` (the `"amount"` field)
6. `python/src/payments/gateway.py`, `gateway_refund` (the `"amount"` field)

Both `_CENTS` constants are deleted. `ROUND_HALF_UP` is dropped from both import lines because it became unused. `Decimal` is still used in both files.

**Why behaviour is unchanged:** `money_round` runs the same `Decimal(amount).quantize(Decimal("0.01"), ROUND_HALF_UP)`. At the two sites that already wrapped `Decimal(amount)` (`gateway_charge`, `gateway_refund`), the wrapping now happens inside the helper. No signatures changed and no `float` was added.

I did not run this and I worked only from the text you pasted. The diff was written by hand, so the hunk line numbers are my own counts. If `git apply` complains, apply it with `--recount` or by hand.

## Assumptions to check

- **`src/common/__init__.py`:** I don't know if it exists. If `src/` uses regular packages rather than namespace packages, the relative import fails without it. I didn't add it because it is outside the four files you listed.
- **Test import path:** I used `from src.common.money import money_round`. That assumes `python/` is on `sys.path` (rootdir or conftest). Adjust it if your other tests import differently.
- **Grouping in `test_money.py`:** it has no third-party imports, so the stdlib and local groups are the only two.

## Noticed, not changed

- `TIERS` in `pricing.py` is never used. `tier_discount_for` hard-codes the same thresholds and rates, so the two can drift apart.
- `order_total` quantizes a sum of values that are already rounded to cents, so the final rounding is redundant.
- `gateway_charge` computes the fee twice, once directly and once inside `gateway_net`.
- `gateway_refund` doesn't check that `amount` is positive, unlike `gateway_charge`. It also doesn't validate the currency.
- `money_round` is typed `Decimal`, but `Decimal(amount)` would silently accept a `float` and carry its binary error. This matches the old behaviour. A guard would be a behaviour change, so I left it out.
- `gateway_charge` and `gateway_refund` return amounts as `str`, while other values are `Decimal`. This is the existing contract.
- `pricing.py` imports `ValidationError` from `..errors`, and `gateway.py` also imports `UpstreamError` from there. There is no problem, but `src/common/` could eventually hold more shared pieces.
- `payments_legacy/` may have its own `quantize(_CENTS, ...)` calls. I haven't seen it, and you said six sites across two packages.
