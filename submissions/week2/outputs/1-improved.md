1. Corrected function (one-line change: `quantity > 50` becomes `quantity >= 50` on the 12% tier):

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

2. Test change: add the missing boundary to the parametrize list, between `(49, "0.05")` and `(199, "0.12")`:

```python
        (49, "0.05"),
        (50, "0.12"),
        (199, "0.12"),
```

The other boundaries (1, 9, 10, 49, 199, 200) are already covered. The optional `line_total(Decimal("10.00"), 50) == Decimal("440.00")` check would be a separate test function, since the brief asks for one behaviour per test.

3. Root cause: the 12% branch was written as `quantity > 50` instead of `quantity >= 50`, so a quantity of exactly 50 fell through to the 5% tier, giving 500 × 0.95 = £475.00. The existing tests missed it because they only test 49 (correctly 5%) and 199 (12% either way), and never test the lower bound of the 50–199 tier.

4. Assumptions and discrepancies:
- Nothing was run or read in this session, so the fix is verified only by reasoning. `pytest python/tests/test_pricing.py` still needs to be run after the change.
- The £475 charge matches the diagnosis: it is exactly the 5% rate applied to 50 units.
- `line_total` was not visible. I assume it computes unit_price × quantity × (1 − rate) and rounds to 2 decimal places, so the expected £440.00 follows from the corrected rate.
- I assume `ValidationError` is already imported in `pricing.py`, since the existing code uses it.
- `python/tests/test_pricing.py` already has uncommitted changes in the working tree (per the git status at session start). I have not seen that diff, so the test edit should be applied on top of it.
- No contradictions between the description and the code. The docstring's inclusive bounds match the intended `>=` comparisons, and `>` at 50 is the only place the code disagrees with the pricing sheet.
