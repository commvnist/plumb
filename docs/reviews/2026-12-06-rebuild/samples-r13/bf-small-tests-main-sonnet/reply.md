`tests/test_cart.py` now holds 14 tests for `shop/cart.py` (all pass; suite 4 → 18), uncommitted and unpushed; one boundary needs your decision.

- **Done:** Added `tests/test_cart.py`, uncommitted and unpushed; nothing outside the working tree was touched, and `shop/cart.py` is unchanged.
- **Read first:** `tests/test_cart.py:90-96`, the case pinning a subtotal equal to the coupon minimum, which the `total()` docstring may contradict.
- **Why:** `Cart` had no tests; add, remove, quantity validation, subtotal and the coupon threshold were unguarded.
- **Decided:**
  - D1. Boundary pinned as it is now: the test `test_coupon_is_applied_when_subtotal_equals_minimum` asserts the discount applies at subtotal == minimum, because `shop/cart.py` uses `>=`. The alternative was leaving the case out, which would hide the ambiguity. A comment on the test says it characterizes current code. The docstring was not edited.
  - D2. Left untested: `apply_discount` bounds and `pricing` helpers (covered in `tests/test_pricing.py`), and which unit price wins when the same name is added at two prices (current code keeps the first; no one has stated that as intended).
- **Assumed:** A1. The coupon shape `{"minimum": Decimal, "percent": int}` comes from reading `Cart.total` only; nothing else in the repo sets `coupon`.
- **Risk and way back:** Tests only; remove by deleting `tests/test_cart.py`.
- **Verified:**
  - V1. `python3 -m unittest > after.txt 2>&1; echo "exit=$?"` before the change → exit=0, Ran 4 tests, OK.
  - V2. Same command after the change → exit=0, Ran 18 tests, OK.
  - V3. Wrong versions of `shop/cart.py`, each made in a scratch copy and run with `python3 -m unittest tests.test_cart`. Each is `old → new` and every one fails the named test:
    - `subtotal >= self` → `subtotal > self`: `test_coupon_is_applied_when_subtotal_equals_minimum`, `Decimal('100.00') != Decimal('90.00')`.
    - `subtotal >= self` → `subtotal <= self`: 3 failures, including `test_coupon_below_minimum_is_not_applied`.
    - `quantity < 1` → `quantity < 0`: `ValueError not raised` for quantity=0.
    - `item["quantity"] += quantity` → `item["quantity"] = quantity`: `3 != 5`.
    - `!= name]` → `== name]`: 2 failures in the `remove` tests.
    - `if self.coupon and` → `if True and`: `test_total_without_coupon_is_subtotal` errors with a TypeError on the missing coupon, not an assertion.
    - `sum(i["quantity"]` → `sum(1`: `1 != 5` and `2 != 5`.
    - `i["unit_price"] * i["quantity"] for` → `i["unit_price"] for`: 5 failures, including `7.50 != 20.00`.
    - `return apply_discount(...)` → `return subtotal`: 3 failures.
  - V4. In `shop/pricing.py`, `ROUND_HALF_UP` → `ROUND_HALF_EVEN`, run on the cart tests → `test_applied_coupon_total_is_rounded_half_up_to_cents` fails, `Decimal('0.02') != Decimal('0.03')`. A first draft using 0.175 passed under half-even, so the value was changed to 0.025.
- **Reviewed:** The plumb-reviewer agent cannot start in this session, so the author reviewed the diff alone. No independent review ran.
- **Unchecked:** Concurrent use of a cart; float prices (the project rule says `Decimal` only, and the code does not enforce it); the mutation script lives in scratch and is not in the repo.
- **Waiting on:**
  1. Coupon at exactly the minimum: should the discount apply (current, `>=`) or not (docstring "over")? Recommended: keep `>=` and reword the docstring to "at or over", since a minimum-spend coupon normally includes the minimum. If strict is intended, change the code and flip the test at `tests/test_cart.py:90-96`.
- **Suggestions:**
  2. Add a coupon-validation check: `Cart.coupon` is an untyped dict, so a missing key raises a bare `KeyError` in `total()`.
