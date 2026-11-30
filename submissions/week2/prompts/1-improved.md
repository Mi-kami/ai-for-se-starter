**Intent:** Fix a pricing bug in `tier_discount_for` (Python, `python/src/orders/pricing.py`, in our FastAPI "Colony Orders" service). A customer who ordered exactly 50 units at £10.00 was charged £475.00. Our pricing sheet says they should have paid £440.00.

**Context: the pricing sheet** (the module docstring, which is the source of truth):

```
Tiered volume discounts are applied per line, on quantity, before tax.
The tiers are inclusive of both bounds as written in the pricing sheet:

    1 - 9      no discount
    10 - 49    5%
    50 - 199   12%
    200 +      20%
```

**Context: the current code:**

```python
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
```

**Context: the existing test** (`tests/test_pricing.py`, which passes today):

```python
@pytest.mark.parametrize(
    "quantity,expected",
    [
        (1, "0.00"),
        (9, "0.00"),
        (10, "0.05"),
        (49, "0.05"),
        (199, "0.12"),
        (200, "0.20"),
        (5000, "0.20"),
    ],
)
def test_tier_discounts(quantity, expected):
    assert tier_discount_for(quantity) == Decimal(expected)
```

**Example of expected behaviour:**
- `tier_discount_for(49)` returns `Decimal("0.05")`
- `tier_discount_for(50)` returns `Decimal("0.12")` (today it returns 0.05)
- `line_total(Decimal("10.00"), 50)` returns `Decimal("440.00")`, because 500 × 0.88 = 440

**Constraints:**
- Make the smallest change that fixes the bug. Don't rename the function, change its signature or refactor other code.
- Keep the `ValidationError` for quantity < 1.
- Rates stay `Decimal` built from strings. Never use `float`.
- Tests are pytest functions (no classes), one behaviour per test, with names that read as sentences.

**Definition of done:**
1. The corrected function.
2. The test change: add the missing boundary case(s) to the parametrize list.
3. One sentence on the root cause and why the existing tests didn't catch it.
4. A list of anything you assumed. If something in my description contradicts the code, say so instead of guessing.
