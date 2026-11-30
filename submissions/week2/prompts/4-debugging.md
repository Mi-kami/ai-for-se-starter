I'm debugging a failing test in our FastAPI "Colony Orders" service and need you to **test my hypothesis against the code**, not just agree with it.

**The error** (pytest, after I added a regression test for a customer complaint: 50 units at £10.00 were charged £475.00 instead of £440.00):

```
FAILED tests/test_pricing.py::test_tier_discounts[50-0.12]
E       AssertionError: assert Decimal('0.05') == Decimal('0.12')
E        +  where Decimal('0.05') = tier_discount_for(50)

FAILED tests/test_pricing.py::test_line_total_gives_fifty_units_the_twelve_percent_discount
E       AssertionError: assert Decimal('475.00') == Decimal('440.00')
E        +  where Decimal('475.00') = line_total(Decimal('10.00'), 50)

2 failed, 11 passed
```

**The relevant code** (the whole of `python/src/orders/pricing.py`, minus the imports):

```python
"""Order pricing.

Tiered volume discounts are applied per line, on quantity, before tax.
The tiers are inclusive of both bounds as written in the pricing sheet:

    1 - 9      no discount
    10 - 49    5%
    50 - 199   12%
    200 +      20%
"""

_CENTS = Decimal("0.01")

TIERS = (
    (1, 9, Decimal("0.00")),
    (10, 49, Decimal("0.05")),
    (50, 199, Decimal("0.12")),
    (200, None, Decimal("0.20")),
)


def tier_discount_for(quantity: int) -> Decimal:
    """The discount rate that applies to a line of this quantity."""
    if quantity < 1:
        raise ValidationError("quantity must be at least 1", context={"quantity": quantity})
    if quantity >= 200:
        return Decimal("0.20")
    if quantity > 50:
        return Decimal("0.12")
    if quantity >= 10:
        return Decimal("0.05")
    return Decimal("0.00")


def line_total(unit_price: Decimal, quantity: int) -> Decimal:
    """Discounted total for one line, rounded half-up to the minor unit."""
    gross = Decimal(unit_price) * quantity
    discount = tier_discount_for(quantity)
    net = gross * (Decimal("1") - discount)
    return net.quantize(_CENTS, rounding=ROUND_HALF_UP)
```

**My hypothesis:** the comparison `quantity > 50` is exclusive, so a quantity of exactly 50 skips the 12% branch and falls through to `quantity >= 10`, which returns 5%. £500 × 0.95 = £475.00.

**What I need from you:**
1. Test the hypothesis by tracing `tier_discount_for(50)` and `line_total(Decimal("10.00"), 50)` line by line. Say whether the hypothesis is confirmed, wrong or incomplete, and quote the evidence.
2. Rule each of these alternatives in or out, with evidence from the code: (a) rounding in `line_total` causes the difference; (b) the `TIERS` table has the wrong values.
3. Check the other tier boundaries (9/10, 49/50, 199/200) against the docstring, and say which are correct.
4. Give the smallest fix. If you'd also suggest a bigger refactor, keep it separate and say why.

If you can't be sure of something from what I've pasted, say so rather than guessing.
