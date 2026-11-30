order_submit isn't working right. Fix it.

```python
def order_submit(payload: dict) -> Order:
    """Accept an order payload and turn it into a pending Order.

    The payload is whatever the caller has: a request body, a reconciliation
    row, or a replayed export record.
    """
    lines = payload.get("lines") or []
    total = order_total(lines)
    return Order(
        id=payload.get("id") or f"ord_{uuid.uuid4().hex[:12]}",
        customer_id=payload["customer_id"],
        currency=payload.get("currency", "GBP"),
        status="pending",
        lines=[],
        total=total,
        placed_at=datetime.now(timezone.utc),
    )
```
