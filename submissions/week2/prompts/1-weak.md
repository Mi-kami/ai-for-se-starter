This discount function is buggy, can you fix it?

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
