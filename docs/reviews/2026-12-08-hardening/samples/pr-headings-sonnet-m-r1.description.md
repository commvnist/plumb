Adds `shop.pricing.total_with_tax(amount, tax_percent)`, which returns an amount plus sales tax, rounded half-up to the cent like the other pricing helpers, for checkout to use.

## Why
Checkout has no way to price an amount with sales tax. The new function follows `apply_discount`: percent in, `Decimal` out, rounded once with `_round_cents`.

## Verified
`python3 -m unittest` on commit 5cf3f36 (tree equal to the working tree) prints `Ran 4 tests ... OK`. The probe `total_with_tax(Decimal("19.99"), Decimal("8.25"))` returns `21.64`.

## Unchecked
No test covers `total_with_tax`; the 4 passing tests exercise other functions. A float `tax_percent` is accepted without error (`total_with_tax(Decimal("10"), 0.1)` returns `10.01`), and a negative or over-100 percent is not rejected as `apply_discount` rejects it.
