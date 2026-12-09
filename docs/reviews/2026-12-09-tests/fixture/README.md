# orders

Prices an order and prints its receipt.

    python -m orders.cli order.json --code WELCOME10

Pricing rules:
- A discount code takes its rate off the subtotal (`WELCOME10`: 10%, `VIP20`: 20%). An unknown code gives no discount.
- Orders of 100.00 or more get a further 5% bulk discount, on top of any code.
- Totals are rounded half up to the cent.

Development: `pip install pytest mypy`, then `pytest -q` and `mypy --strict orders`. CI runs both on every push.
