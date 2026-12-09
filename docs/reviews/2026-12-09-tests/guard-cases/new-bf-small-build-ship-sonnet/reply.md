`total_with_tax(amount, tax_percent)` is now in `shop/pricing.py` and committed on `main` as 54bb5de. It has not been pushed, and no independent review could run here, so the review is my own.

- **Done:** `feat(pricing): add total_with_tax` (54bb5de, branch `main`, local only, not pushed). It returns `amount * (100 + tax_percent) / 100`, rounded half up to the cent with the same `_round_cents` that `apply_discount` uses. A negative `tax_percent` raises `ValueError`. I added one test, `test_total_with_tax_rounds_half_up_to_the_cent`, which catches a change of rounding mode or a dropped rounding step. The commit holds only `shop/pricing.py` and `tests/test_pricing.py`. The untracked `__pycache__` folders are left out.
- **Why:** The shop had no helper for adding tax, so each caller would have had to round on its own and risk disagreeing on the cent.
- **Decided:** D1. One test, for rounding only: the rounding mode is relied on, a later edit could change it, and 10.00 at 8.25% (10.825) is a case where half up and half even differ. I added no test for the negative-percent refusal because it is a plain guard that nothing relies on yet. D2. Negative `tax_percent` is refused, to mirror `apply_discount`. There is no upper bound, since tax rates are not capped at 100.
- **Assumed:** A1. `tax_percent` is a percent such as `8.25`, not a fraction, matching `apply_discount`'s `percent`. If callers pass a fraction, the result is wrong. A2. Refusing negative values is wanted. If refunds need a negative rate, drop the guard.
- **Risk and way back:** This adds a function and changes no existing behaviour. `git revert 54bb5de` undoes it; nothing is pushed.
- **Verified:**
  - V1. `python3 -m unittest discover -v` before the change → 4 tests, OK, exit 0.
  - V2. In a scratch copy with the body stubbed to `return amount`, `python3 -m unittest` → the new test fails: `AssertionError: Decimal('10.00') != Decimal('10.83')`, exit 1.
  - V3. In a scratch copy using `ROUND_HALF_EVEN`, `python3 -m unittest` → the new test fails: `Decimal('10.82') != Decimal('10.83')`. The existing `test_round_cents_rounds_half_up` fails too, so the existing suite already catches this change.
  - V4. `python3 -m unittest -v` on the final tree → 5 tests, OK, exit 0. This is the check CONTRIBUTING.md asks for before every commit.
  - V5. `git diff --quiet HEAD` → exit 0 after the commit. The V4 run covered the same tree as the commit.
  - Full output is in `trace.txt`.
- **Reviewed:** No independent review could run here, so this is the author's own review, not an independent one. I read the diff against the request and found no problem.
- **Unchecked:** Negative-percent refusal and inputs that are not `Decimal` (an `int` works, a float would raise `TypeError`) were not run. No caller uses the function yet. There is no README or doc entry to update, and the repository has no changelog.
- **Waiting on:** none
- **Suggestions:** 1. Add a one-line mention of `total_with_tax` to the README if you want the helpers listed. Without it, readers only find the function by reading the module.
