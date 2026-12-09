"""Plain-text receipt printed by the CLI."""
from decimal import Decimal

from orders.pricing import Line, subtotal, total


def format_receipt(lines: list[Line], code: str | None = None) -> str:
    rows = [f"{line.qty} x {line.sku} @ {line.unit_price}" for line in lines]
    rows.append(f"Subtotal: {subtotal(lines)}")
    if code:
        rows.append(f"Code: {code}")
    rows.append(f"Total: {total(lines, code)}")
    return "\n".join(rows)


def parse_lines(raw: list[dict[str, str]]) -> list[Line]:
    return [Line(sku=r["sku"], unit_price=Decimal(r["unit_price"]), qty=int(r["qty"])) for r in raw]
