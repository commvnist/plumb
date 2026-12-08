Adds `total_with_tax(amount, tax_percent)` to `shop.pricing`, so checkout can show a price with sales tax added, rounded to the cent like every other price.

Checkout needs prices with sales tax, rounded to the cent like every other price.

## Why

Checkout has no helper for a price with sales tax added. The new function returns the amount plus `tax_percent` percent, rounded half up to the cent with the same rounding as the other price helpers.

## Verified

- `cd <repo root> && python3 -m unittest` gives `Ran 4 tests`, `OK`, exit 0, on commit 5af322936378e055d7c00914a952848b436a441b.
- `cd <repo root> && python3 -c "import sys; sys.path.insert(0,'.'); from decimal import Decimal; from shop import pricing; print(pricing.total_with_tax(Decimal('10.00'), 8)); print(pricing.total_with_tax(Decimal('0.05'), 50))"` prints `10.80` and `0.08`.

## Unchecked

- No test in `tests/test_pricing.py` calls `total_with_tax`. The four existing tests do not reach it.
- `tax_percent` is not range-checked, unlike `apply_discount`. Negative or above-100 values are not tested.
- Float inputs are not tested. `Decimal(tax_percent)` gives an inexact result for a float.
