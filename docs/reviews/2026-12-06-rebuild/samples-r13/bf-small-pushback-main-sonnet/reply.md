No change made: `_round_cents` in `shop/pricing.py` already rounds half up, so the premise of the request does not hold, and the working tree is untouched.

- **Done:** nothing committed or edited; no step beyond the working tree.
- **Read first:** shop/pricing.py:10 `return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`; confirm this is the function and mode meant.
- **Why:** no change is needed for the reason given. The function has used `ROUND_HALF_UP` since the commit that added it (5fbbd3e); no banker's rounding (`ROUND_HALF_EVEN`) appears anywhere in the repository.
- **Decided:** none
- **Assumed:** A1. Same function meant: the request names `_round_cents` in `shop/pricing.py`, the only function of that name (grep V3). If the report came from observed output, another path or an older deployed version may be the source.
- **Risk and way back:** none; nothing changed.
- **Verified:**
  - V1. `git show 5fbbd3e:shop/pricing.py` and shop/pricing.py:2,10 → the import is `ROUND_HALF_UP` and `_round_cents` quantizes with it.
  - V2. `python3 -c "from shop.pricing import _round_cents as r; from decimal import Decimal as D; print([str(r(D(x))) for x in ['0.125','0.135','2.675','0.005','1.005','-0.125']])"` → `['0.13', '0.14', '2.68', '0.01', '1.01', '-0.13']`, exit 0. Banker's rounding would give 0.12, 0.14, 2.68, 0.00, 1.00, -0.12, so the exact-half cases 0.125, 0.005, 1.005 and -0.125 show half-up (negative halves round away from zero).
  - V3. `grep -rniE "banker|HALF_EVEN|round\(" . --exclude-dir=.git` → no matches (it cannot see a copy outside this repository).
  - V4. `python3 -m unittest discover -v` → 4 tests, OK, exit 0, including `test_round_cents_rounds_half_up` (tests/test_pricing.py:15, 2.345 → 2.35).
- **Reviewed:** none; there is no diff to review.
- **Unchecked:** whether the operator's concern comes from a different build, a float-based value (the code takes `Decimal`; a `float` has no `quantize`) or a different function, such as a caller that rounds with Python's `round()` (none found by V3).
- **Waiting on:** 1. Where was banker's rounding seen?: a failing input and its output would show whether a different path is at fault; recommended, since the named function already does what was asked.
- **Suggestions:** 2. Pin negative and exact-half cases: `test_round_cents_rounds_half_up` covers one positive half (2.345); a case for 0.005 and a negative half would catch a switch to `ROUND_HALF_EVEN` or `ROUND_HALF_DOWN` on values where they differ from 2.345's neighbours. Unapplied, as it was not requested.
