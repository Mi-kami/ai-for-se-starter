**Intent:** `POST /orders` in our FastAPI "Colony Orders" service returns the new order with `"lines": []`, even though the request had lines. The `total` is correct. I want the returned `Order` to include the lines that were submitted, so API clients can see what they ordered.

**Context: the service function** (`python/src/orders/service.py`):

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

**Context: the models** (`python/src/orders/models.py`, pydantic v2):

```python
class OrderLine(BaseModel):
    sku: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(ge=0)


class Order(BaseModel):
    id: str
    customer_id: str
    currency: str
    status: str = "pending"
    lines: list[OrderLine] = []
    total: Decimal = Decimal("0")
    placed_at: datetime | None = None
```

**Context: the callers.** The router calls `order_submit(payload.model_dump(mode="json"))`, so `unit_price` arrives as a string such as `"7.50"`. The reconciliation replay also calls it, with a plain dict built from a database row.

**Example:**
- Request lines: `[{"sku": "a", "quantity": 2, "unit_price": "7.50"}]`
- Expected response: `"lines": [{"sku": "a", "quantity": 2, "unit_price": "7.50"}]` and `"total": "15.00"`

**Constraints:**
- Business logic stays in the service. Don't touch the router or `order_total`.
- The service returns a pydantic model, never a bare dict.
- Money is `Decimal`, never `float`.
- Make the smallest diff possible. Keep the function name and signature.
- Tests are pytest functions (no classes), one behaviour per test, with sentence-style names, and never touch a real database.

**Definition of done:**
1. The corrected function.
2. One new pytest test that would have caught this.
3. A list of any assumptions, including what happens if a line in the payload is invalid.
