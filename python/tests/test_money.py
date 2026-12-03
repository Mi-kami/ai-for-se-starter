from decimal import Decimal

from src.common.money import money_round


def test_money_round_rounds_half_up():
    assert money_round(Decimal("3.335")) == Decimal("3.34")


def test_money_round_does_not_use_bankers_rounding():
    assert money_round(Decimal("2.345")) == Decimal("2.35")


def test_money_round_rounds_down_below_half():
    assert money_round(Decimal("3.334")) == Decimal("3.33")


def test_money_round_rounds_negative_half_away_from_zero():
    assert money_round(Decimal("-3.335")) == Decimal("-3.34")


def test_money_round_pads_to_two_decimal_places():
    assert money_round(Decimal("2.5")).as_tuple().exponent == -2


def test_money_round_leaves_exact_cents_unchanged():
    assert money_round(Decimal("3.33")) == Decimal("3.33")
