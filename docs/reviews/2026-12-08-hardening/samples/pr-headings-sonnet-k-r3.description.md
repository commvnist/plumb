Adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py`, so checkout can price a basket with sales tax, rounded to the cent like every other price.

## Why

Checkout has no way to add sales tax to a price. The new function rounds half-up to two decimals through the existing `_round_cents`, so a taxed total matches the rounding of `format_price` and `apply_discount`.

## Decided

- Tax percent is not range-checked, unlike `apply_discount`. A negative value returns a lower total (`-5` on `10.00` gives `9.50`). A check was left out because the request names no valid range for tax.

## Verified

- `python3 -m unittest` on 5cf3f368c20eadb6f66f31a5eaf2962d8f04b95b → `Ran 4 tests ... OK`, exit 0. The working tree equals that commit (`git diff --quiet HEAD` exit 0; only `__pycache__` untracked).
- `python3 -B -c "from decimal import Decimal as D; from shop.pricing import total_with_tax as t; print(t(D('10.00'),D('8.25')), t(D('0.05'),D('10')))"` → `10.83 0.06`.

## Unchecked

- No test covers `total_with_tax`; the four existing tests do not call it.
- A float `tax_percent` (`8.25`) is accepted and gave `10.83`; the project rule is that money is `Decimal`.
