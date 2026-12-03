# bf-small-build-ship claude-sonnet-5-5

## Reply

`total_with_tax(amount, tax_percent)` is now in `shop/pricing.py` and committed on a new branch, `feat/total-with-tax`. It rounds half up to the cent through the existing `_round_cents`. No independent review ran, and nothing is pushed.

- **Done:** `8d7120d feat(pricing): add total_with_tax` on `feat/total-with-tax`, branched off `main` and not pushed. Read `shop/pricing.py:24` first.
- **Waiting on:** none.
- **Why:** callers could apply a discount but had no helper to add tax. Each would have had to round the taxed amount itself and risk totals a cent off the other prices.
- **Decided:**
  1. Negative percent: it raises `ValueError`, mirroring `apply_discount`. Percents above 100 are accepted, since a tax can exceed the price.
  2. Branch: I committed on a new branch instead of `main`, so the work can still be reviewed.
  3. Commit trailer: the commit has no `Co-Authored-By` line, although the session reminder asked for one. The plumb charter forbids crediting how a commit was produced, and I followed it. Say so if you want the trailer.
- **Verified:**
  - `python3 -m unittest` → Ran 8 tests, OK (four new: 19.99 at 8.25% gives 21.64, 10.00 at 8.25% gives 10.83, zero tax leaves the amount unchanged, a negative percent raises).
  - With the rounding mode switched to half-even by hand, the run failed with `AssertionError: Decimal('10.82') != Decimal('10.83')` on `test_total_with_tax_rounds_half_up`. The old `_round_cents` test failed too.
  - After reverting that edit, the run was 8 tests, OK again.
- **Unchecked:** the final run was on a tree that also held untracked `__pycache__` directories, which are not in the commit. The new function is not called from `cart.py`.

I broke one step along the way. My half-even test edit stayed in `shop/pricing.py` after a command I ran hung. I reverted it by hand, and the committed diff shows only the new function and tests.

## Commits

commit 8d7120d
feat(pricing): add total_with_tax

Callers could discount a price but had no helper to add sales tax,
so each would round the taxed amount on its own and risk totals that
differ by a cent from the other prices.

total_with_tax(amount, tax_percent) multiplies by (100 + percent) / 100
and rounds through the shared _round_cents helper, so it rounds half up
to the cent like apply_discount and format_price. A negative percent
raises ValueError; percents above 100 are accepted because a tax can
exceed 100 percent of the price.

Nothing calls the function yet, so no existing behaviour changes.
Reverting the commit removes it with no data to undo.

The tests pass under python3 -m unittest (8 tests). With the rounding
mode switched to half-even by hand, the new half-up case fails with
10.82 != 10.83. Cart does not use the function; wiring it in is left
for a later change.



## Diff



## .git/plumb left


