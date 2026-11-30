The main bug in order_submit is `lines=[]`. The total is computed from the payload's lines, then those lines are dropped, so the Order carries a total with no lines behind it. Passing `lines=lines` fixes that:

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
        currency=payload.get("currency") or "GBP",
        status="pending",
        lines=lines,
        total=total,
        placed_at=datetime.now(timezone.utc),
    )
```

Other changes in this version:
- `currency` uses `or "GBP"` instead of `.get(..., "GBP")`, so an explicit `None` in the payload falls back to GBP.

Not verified, because I only had the snippet:
- **Line shape:** if `Order.lines` expects `OrderLine` objects rather than raw dicts, the lines need converting before they go in.
- **Replayed records:** `placed_at` is always set to now. For replayed exports or reconciliation rows, preserve the original timestamp (`payload.get("placed_at")`, parsed if it is a string) so the record keeps its real placement time.
- **Missing `customer_id`:** `payload["customer_id"]` raises a bare `KeyError`. If callers need a clearer error, validate it explicitly.

I have not run this or the tests, and I have not seen `Order`, `order_total`, or the callers.
