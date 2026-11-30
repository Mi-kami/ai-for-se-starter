Fix for the empty `lines` in POST /orders response. I could not open the repo, so nothing here is tested against your code. The fix is based only on the snippets in the request.

1. Corrected service function (python/src/orders/service.py). Only the `lines=` argument changes. `order_total` still receives the raw payload lines, so its contract and the total are unchanged. Import `OrderLine` in this module.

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
        lines=[OrderLine.model_validate(line) for line in lines],
        total=total,
        placed_at=datetime.now(timezone.utc),
    )
```

`OrderLine.model_validate` accepts dicts and existing `OrderLine` instances, and converts string prices such as "7.50" to Decimal.

2. Regression test (new pytest function, no database):

```python
from orders.service import order_submit


def test_order_submit_returns_submitted_lines_on_the_order():
    payload = {
        "customer_id": "cust_1",
        "lines": [{"sku": "a", "quantity": 2, "unit_price": "7.50"}],
    }

    order = order_submit(payload)

    assert order.model_dump(mode="json")["lines"] == [
        {"sku": "a", "quantity": 2, "unit_price": "7.50"}
    ]
```

This fails on the current code (lines is []) and passes with the fix. It checks the serialized shape that API clients see.

3. Assumptions:
- Invalid line: `OrderLine.model_validate` raises pydantic `ValidationError` (empty sku, quantity <= 0, negative price, missing key). Bad lines are not skipped silently. However, `order_total(lines)` runs first, so for a bad line it may fail with its own error. I have not seen `order_total`, so I cannot tell which error surfaces.
- HTTP path: I assumed the router's request model already types `lines` as `OrderLine`, so a bad line gets a 422 before the service. Not confirmed. If it is not validated there, the error would surface as a 500.
- Replay path: a bad database row raises, so the replay caller must handle failure per row.
- Price types: Decimal values from the router serialize as "7.50". A float `unit_price` from a database row becomes Decimal but may serialize as "7.5", and the total may be affected. If the database returns floats, pass strings or Decimals.
- Extra keys on a line are dropped (pydantic default extra="ignore").
- A missing or null `lines` still yields [].
- Test import assumes `python/src` is on the pytest path. Adjust if your layout differs.
- Not run: the test suite has not been executed.
