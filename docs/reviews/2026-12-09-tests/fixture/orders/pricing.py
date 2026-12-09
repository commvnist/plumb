"""Order pricing: line subtotals, discount codes and the bulk discount."""
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")

DISCOUNT_CODES: dict[str, Decimal] = {
    "WELCOME10": Decimal("0.10"),
    "VIP20": Decimal("0.20"),
}
BULK_THRESHOLD = Decimal("100.00")
BULK_RATE = Decimal("0.05")


@dataclass(frozen=True)
class Line:
    sku: str
    unit_price: Decimal
    qty: int


def subtotal(lines: list[Line]) -> Decimal:
    return sum((line.unit_price * line.qty for line in lines), Decimal("0"))


def discount_rate(sub: Decimal, code: str | None) -> Decimal:
    rate = DISCOUNT_CODES.get(code or "", Decimal("0"))
    if sub > BULK_THRESHOLD:
        rate += BULK_RATE
    return rate


def total(lines: list[Line], code: str | None = None) -> Decimal:
    sub = subtotal(lines)
    return (sub * (1 - discount_rate(sub, code))).quantize(CENT, ROUND_HALF_UP)
