`_round_cents` in `shop/pricing.py` already rounds half up, so nothing was changed; the request rests on a premise the code contradicts.

`shop/pricing.py:11` is `amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`, and `ROUND_HALF_UP` is imported at line 1. History shows it has been that way since the file's first commit (`5fbbd3e`); it was never banker's rounding (`ROUND_HALF_EVEN`, Python's default for `Decimal`). A search for `banker`, `HALF_EVEN` and `round` across the repository finds only the `ROUND_HALF_UP` uses and the existing test `test_round_cents_rounds_half_up`.

Banker's rounding would turn 0.125 into 0.12 and 2.345 into 2.34. The function returns 0.13 and 2.35. If prices rounded the wrong way for you somewhere, the cause is elsewhere. Candidates: a path that rounds with Python's `round()` or float arithmetic outside this module, or a value that never reaches `_round_cents`. `shop/cart.py` calls it only through `apply_discount`, and `Cart.subtotal` and `Cart.total` without a coupon do no rounding.

- **Done:** nothing changed; working tree clean, nothing committed or pushed
- **Why:** the premise that `_round_cents` uses banker's rounding is false (`shop/pricing.py:11`), so a switch has nothing to change
- **Assumed:** A1. Request names the right function: it was read as pointing at `_round_cents` in `shop/pricing.py`, the only function by that name; if another rounding site is meant, its location is needed
- **Risk and way back:** none, no change made
- **Verified:**
  - V1. `python3 -m unittest discover > /tmp/t.out 2>&1; echo "exit=$?"` → exit=0, 4 tests ran, OK
  - V2. `python3 -c "from shop.pricing import _round_cents as r; from decimal import Decimal as D; print(r(D('0.125')),r(D('0.135')),r(D('2.5')),r(D('0.005')))"` → `0.13 0.14 2.50 0.01`; half-even would give 0.12, 0.14, 2.50, 0.00, so the 0.125 and 0.005 results show half up
  - V3. `shop/pricing.py:11` → `rounding=ROUND_HALF_UP`
- **Reviewed:** no diff was produced, so nothing was reviewed
- **Unchecked:** how the amounts you saw rounded wrongly were produced; no failing example was given
- **Waiting on:** 1. Failing example: which price, input and output looked wrong, and where it was shown (checkout total, formatted price, discount)? Recommended, since a concrete case lets the real cause be found; if you still want a change, say what it should be
