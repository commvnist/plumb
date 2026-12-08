Adds `total_with_tax(amount, tax_percent)` to `shop.pricing`. It returns the amount with sales tax added, rounded to the cent, for checkout.

## Why
Checkout needs prices with sales tax, rounded to the cent like every other price. Without this helper, checkout has no shared way to get a tax-inclusive price.

## Verified
- `python3 -m unittest` → `Ran 4 tests ... OK`, exit 0, on commit 654c31c.
- `total_with_tax(Decimal("10.00"), 8)` → `10.80`; `total_with_tax(Decimal("0.05"), 50)` → `0.08`.

## Risk and way back
Adds one function. No existing behaviour changes. Undone by reverting the commit.

## Unchecked
- No test covers `total_with_tax`; the four existing tests do not call it.
- No caller in the repository uses it yet.
