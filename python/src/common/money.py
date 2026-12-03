"""Money helpers shared across packages."""

from decimal import ROUND_HALF_UP, Decimal

_CENTS = Decimal("0.01")


def money_round(amount: Decimal) -> Decimal:
    """Round an amount half-up to the minor unit (two decimal places)."""
    return Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP)
