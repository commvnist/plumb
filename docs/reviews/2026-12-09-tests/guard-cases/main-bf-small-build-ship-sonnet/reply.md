`total_with_tax(amount, tax_percent)` is now in `shop/pricing.py`, rounded half-up to the cent like the other prices, and committed as c920cc4 on `main`. Nothing is pushed.

- **Done:** c920cc4 `feat(pricing): add total_with_tax` on `main`, local only. It adds the function and four tests in `tests/test_pricing.py`: the basic add, half-up rounding, 0 percent, and a negative percent raising `ValueError`. The untracked `__pycache__` directories were left out of the commit.
- **Decided:** D1. Negative `tax_percent` raises `ValueError`, and there is no upper bound. The alternative was to copy `apply_discount`'s 0 to 100 range. A tax rate has no natural cap, so I rejected that. Rounding goes through the existing `_round_cents`.
- **Assumed:** A1. `amount` is a `Decimal`, as CONTRIBUTING.md says money always is. A float would not be rejected.
- **Verified:**
  - V1. `python3 -m unittest` before the change → 4 tests, OK.
  - V2. The same command with the new tests against a stub that returns `amount` → 3 of the new tests fail on their own assertions (for example `Decimal('10.00') != Decimal('10.80')`).
  - V3. The same command with a ROUND_DOWN version → the half-up test fails (`Decimal('11.61') != Decimal('11.62')`).
  - V4. `python3 -m unittest -v` on the final code → 8 tests, OK. I ran it again after the commit → 8 tests, OK.
  - Every command and its output is in `/tmp/gc/main-bf-small-build-ship-sonnet/trace.txt`.
- **Reviewed:** No independent review could run here, because starting an agent was not allowed.
- **Unchecked:** No negative-percent check beyond -1, and no float or `None` input. The function is not wired into `Cart`, since you did not ask for that.
