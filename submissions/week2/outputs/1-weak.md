I did not edit any files or run anything. This answer is based only on the snippet in your message.

The likely bug is the boundary at 50. The other two thresholds use `>=`, but the 50 check uses `>`:

```python
if quantity > 50:      # 50 falls through to the 5% tier
    return Decimal("0.12")
```

As written, a quantity of exactly 50 gets 5%, while 51 gets 12%. The 10 and 200 thresholds are inclusive, so 50 should probably be too. The fixed version, if the intended tiers are 0%, 5% (10 and up), 12% (50 and up) and 20% (200 and up):

```python
def tier_discount_for(quantity: int) -> Decimal:
    """The discount rate that applies to a line of this quantity."""
    if quantity < 1:
        raise ValidationError("quantity must be at least 1", context={"quantity": quantity})
    if quantity >= 200:
        return Decimal("0.20")
    if quantity >= 50:
        return Decimal("0.12")
    if quantity >= 10:
        return Decimal("0.05")
    return Decimal("0.00")
```

Two things to confirm before applying this:
1. Whether 50 should get 12% or 5%. If the spec really says "more than 50" for the 12% tier, keep `> 50` and the function is correct as written. The inconsistency may be the only real bug.
2. The snippet uses `Decimal` and `ValidationError` without showing imports. Check that `from decimal import Decimal` and the `ValidationError` import exist in the module.

I have not run any tests. If you tell me the intended tier table, or share the test file (for example the pricing tests under `python/tests/`), I can check the boundaries against it.
