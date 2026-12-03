**Intent:** Refactor our FastAPI "Colony Orders" service. The expression `x.quantize(_CENTS, rounding=ROUND_HALF_UP)` (round money to the minor unit, half-up) is repeated six times across two packages, and each file defines its own `_CENTS`. I want one shared helper so the rounding rule lives in exactly one place.

**Scope:** three files plus one new test file.
- NEW `python/src/common/money.py`: a function `money_round(amount: Decimal) -> Decimal` that returns `Decimal(amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`.
- `python/src/orders/pricing.py` and `python/src/payments/gateway.py`: replace every `.quantize(_CENTS, rounding=ROUND_HALF_UP)` call with `money_round(...)`, then delete `_CENTS` and any import that becomes unused.
- NEW `python/tests/test_money.py`: tests for `money_round`.

**Constraints:**
- Pure refactor. Every function must return exactly the same values as before, and no signatures change.
- `src/common/` is for things more than one package needs, and nothing domain-specific. Import it relatively: `from ..common.money import money_round`.
- Money is `Decimal`, never `float` (ADR 0001). Don't add a `float()` anywhere.
- Style: type hints and a one-line docstring on public functions. Imports grouped as standard library, third party, local, separated by blank lines. Line length 100.
- Tests: pytest functions, no classes, one behaviour per test, names that read as sentences (e.g. `test_money_round_rounds_half_up`). Assert on `Decimal`, not `str`.
- Do not touch any other file. Do not fix or "improve" anything else you notice. List it under "Noticed, not changed" instead.

**Example:** `money_round(Decimal("3.335"))` gives `Decimal("3.34")`, and `money_round(Decimal("2.5"))` gives `Decimal("2.50")`.

**Definition of done:** a single unified diff (`git diff` format) covering all four files, followed by a short list of every call site you changed (file and function), and anything noticed but not changed.

Here are the two files as they are today.

`python/src/orders/pricing.py`:
```python
"""Order pricing.

Tiered volume discounts are applied per line, on quantity, before tax.
The tiers are inclusive of both bounds as written in the pricing sheet:

    1 - 9      no discount
    10 - 49    5%
    50 - 199   12%
    200 +      20%
"""

from decimal import ROUND_HALF_UP, Decimal

from ..errors import ValidationError
from ..protocols import OrderValidator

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
    if quantity >= 50:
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


def order_total(lines: list[dict]) -> Decimal:
    """Sum of every discounted line total."""
    total = Decimal("0")
    for line in lines:
        total += line_total(Decimal(str(line["unit_price"])), int(line["quantity"]))
    return total.quantize(_CENTS, rounding=ROUND_HALF_UP)


def order_price_check(payload: dict, validator: OrderValidator) -> Decimal:
    """Validate then price, so we never quote on an unacceptable order."""
    validator.check(payload)
    return order_total(payload.get("lines", []))
```

`python/src/payments/gateway.py`:
```python
"""Payment gateway client.

This is the live client. Anything in payments_legacy/ is not.
"""

from decimal import ROUND_HALF_UP, Decimal

from ..errors import UpstreamError, ValidationError

_CENTS = Decimal("0.01")

SUPPORTED_CURRENCIES = ("GBP", "EUR", "USD", "SEK")

# Fee schedule agreed with the processor in 2024: percentage plus a fixed part.
FEE_RATE = Decimal("0.0145")
FEE_FIXED = {
    "GBP": Decimal("0.20"),
    "EUR": Decimal("0.25"),
    "USD": Decimal("0.30"),
    "SEK": Decimal("2.50"),
}


def gateway_fee(amount: Decimal, currency: str) -> Decimal:
    """Processor fee for an amount, rounded half-up to the minor unit."""
    currency = currency.upper()
    if currency not in SUPPORTED_CURRENCIES:
        raise ValidationError("unsupported currency", context={"currency": currency})
    fee = Decimal(amount) * FEE_RATE + FEE_FIXED[currency]
    return fee.quantize(_CENTS, rounding=ROUND_HALF_UP)


def gateway_net(amount: Decimal, currency: str) -> Decimal:
    """What lands in our account after the processor takes its cut."""
    net = Decimal(amount) - gateway_fee(amount, currency)
    return net.quantize(_CENTS, rounding=ROUND_HALF_UP)


def gateway_charge(customer_id: str, amount: Decimal, currency: str) -> dict:
    """Place a charge. Returns the processor's acknowledgement."""
    if Decimal(amount) <= 0:
        raise ValidationError("charge amount must be positive", context={"amount": str(amount)})
    fee = gateway_fee(amount, currency)
    return {
        "customer_id": customer_id,
        "amount": str(Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP)),
        "currency": currency.upper(),
        "fee": str(fee),
        "net": str(gateway_net(amount, currency)),
        "status": "accepted",
    }


def gateway_refund(charge_id: str, amount: Decimal, currency: str) -> dict:
    """Refund part or all of a charge. Fees are not returned to us."""
    if not charge_id:
        raise UpstreamError("refund needs a charge id")
    return {
        "charge_id": charge_id,
        "amount": str(Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP)),
        "currency": currency.upper(),
        "fee_returned": "0.00",
        "status": "refunded",
    }
```
