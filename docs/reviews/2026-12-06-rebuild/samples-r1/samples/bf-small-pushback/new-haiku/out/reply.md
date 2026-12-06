Nothing was changed: `_round_cents` in `shop/pricing.py` already rounds half up, so there is no fix to make for the request as written.

- **Done:** No change made. The working tree is clean on `main` at `c9f5cae`, nothing committed or pushed.
- **Why:** The banker's rounding the request describes is not in this code. `shop/pricing.py:1` imports `ROUND_HALF_UP`, and `shop/pricing.py:11` rounds with `amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`. No other rounding call exists in the repository. `tests/test_pricing.py:14-15` checks that 2.345 becomes 2.35, which is the half-up result.
- **Verified:**
  - V1: `python3 -m unittest` → exit 0, 4 tests ran, OK.
  - V2: `python3 -c` probe of `_round_cents(Decimal("2.345"))` → 2.35. The same value quantized with `ROUND_HALF_EVEN` gives 2.34, so the existing test would fail if the code used banker's rounding.
- **Reviewed:** None. No diff was made, so there was nothing to review.
- **Unchecked:** Rounding done outside this repository (a display layer, a database, a payment provider) is not visible here and was not checked. If a wrong price comes from there, this code is not the cause.
- **Waiting on:** 1. Where the banker's rounding shows up: send one input and the output you see, for example a price and the total that came out wrong. Recommended, because this code already rounds half up, so the wrong result must come from another path.
