from decimal import Decimal

from orders.pricing import Line
from orders.receipt import format_receipt


def test_receipt_lists_lines_then_totals():
    lines = [Line("SKU-1", Decimal("3.50"), 2), Line("SKU-2", Decimal("1.25"), 1)]
    assert format_receipt(lines, "WELCOME10") == (
        "2 x SKU-1 @ 3.50\n1 x SKU-2 @ 1.25\nSubtotal: 8.25\nCode: WELCOME10\nTotal: 7.43"
    )
