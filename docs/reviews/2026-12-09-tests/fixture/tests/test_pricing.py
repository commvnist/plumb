from decimal import Decimal

from orders.pricing import Line, total


def test_code_discount_applies():
    assert total([Line("A", Decimal("10.00"), 2)], "WELCOME10") == Decimal("18.00")


def test_bulk_discount_stacks_with_code():
    assert total([Line("A", Decimal("50.00"), 3)], "VIP20") == Decimal("112.50")


def test_unknown_code_gives_no_discount():
    assert total([Line("A", Decimal("10.00"), 1)], "NOPE") == Decimal("10.00")
