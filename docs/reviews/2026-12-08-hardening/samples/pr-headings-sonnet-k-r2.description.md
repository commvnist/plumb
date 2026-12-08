Adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py`, so checkout can price a basket with sales tax, rounded to the cent like every other price.

## Why

Checkout needs prices with sales tax. Without this function there is no shared helper, so each caller would round on its own.

## Risk and way back

Additive: one new function, no existing caller changes. Reverting commit 5cf3f368c20e removes it.

## Verified

- `python3 -m unittest` on 5cf3f368c20e → `Ran 4 tests ... OK`.
- `total_with_tax(Decimal('10.00'), Decimal('8.25'))` → `10.83`; `total_with_tax(Decimal('0.05'), Decimal('10'))` → `0.06` (half-up).

## Unchecked

- No test covers `total_with_tax`; the 4 passing tests do not call it.
- Negative or over-100 tax percent is not rejected (`total_with_tax(Decimal('10.00'), -150)` → `-5.00`), unlike `apply_discount`.
- A float `tax_percent` is not rejected; the contributing notes require `Decimal` for money.
