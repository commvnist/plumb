Adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py`. Checkout needs prices with sales tax, rounded to the cent like every other price.

## Why
Checkout needs a price with sales tax added, and the shop has no helper for it. Commit 5af3229 adds the helper.

## Decided
The function rounds with the same `_round_cents` helper as the other prices, so a tax-inclusive price rounds the same way as the rest. Rounding each line separately was not chosen.

## Risk and way back
No existing behaviour changes. Undo by reverting the commit.

## Verified
```
python3 -m unittest
```
Result: `Ran 4 tests ... OK`. These are the existing tests; none covers `total_with_tax`.

```
python3 -c "from decimal import Decimal; from shop import pricing; print(pricing.total_with_tax(Decimal('10.00'), Decimal('8.25')))"
```
Result: `10.83`.

## Unchecked
No test covers `total_with_tax`. No caller in this repository uses it yet.
