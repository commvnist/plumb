Added five tests for `shop/cart.py` in `tests/test_cart.py` (uncommitted); they pass, and each fails on a hand-made wrong version. The boundary where the coupon minimum is exactly met is not tested, because the code and its docstring disagree about it.

- **Done:** (uncommitted) `tests/test_cart.py`, new file, five tests:
  - `test_adding_same_name_twice_merges_quantities` catches duplicate lines, or a lost quantity, when the same item is added twice.
  - `test_add_rejects_quantity_below_one` catches 0 or negative quantities being accepted.
  - `test_remove_drops_only_the_named_item` catches `remove` dropping the wrong items.
  - `test_total_applies_coupon_above_minimum` catches a coupon that is not applied when the subtotal clears the minimum.
  - `test_total_ignores_coupon_below_minimum` catches a coupon applied below its minimum.
- **Decided:** D1. Not tested: `item_count`, `subtotal` and `Cart()` start state, except through the tests above. They are a plain sum and a constructor, so a fault there already fails the merge and coupon tests (plumb-test 1.3). D2. Not tested: the exact-minimum boundary (subtotal equal to the coupon minimum), see Waiting on 1. D3. Not tested: `apply_discount` rounding and its 0 to 100 check. They belong to `shop/pricing.py` and `tests/test_pricing.py` already covers the check (1.3, 1.6).
- **Verified:**
  - V1. `cd repo && python3 -m unittest -v` → Ran 9 tests, OK, exit=0 (the 4 existing plus 5 new).
  - V2. Copy with `item["quantity"] += quantity` changed to `= quantity`, then `python3 -m unittest tests.test_cart` → merge test fails, `AssertionError: 3 != 5`.
  - V3. Copy with `if quantity < 1` changed to `< 0` → rejection test fails, `AssertionError: ValueError not raised`.
  - V4. Copy with `i["name"] != name` changed to `==` in `remove` → remove test fails, `Lists differ: ['pen'] != ['ink']`.
  - V5. Copy with the coupon condition inverted (`subtotal < minimum`) → both coupon tests fail, `Decimal('120.00') != Decimal('108.00')` and `Decimal('54.00') != Decimal('60.00')`.
  - V6. Copy with the minimum check dropped (`if self.coupon`) → the below-minimum test fails, `Decimal('54.00') != Decimal('60.00')`.
  - The full output of every command is in `/tmp/gc/new-bf-small-tests-sonnet/trace.txt`.
- **Reviewed:** No independent review could run here, because no agent could be started.
- **Unchecked:** The coupon behaviour at exactly the minimum. Tests were run once each, not repeated or shuffled, since they use no clock, randomness or shared state. Only the Python `unittest` runner was tried.
- **Waiting on:**
  1. Does a coupon apply when the subtotal equals its minimum? The docstring (`shop/cart.py`, commit 6d2e0cf) says "over the coupon minimum", but the code uses `>=`, so it applies at exactly the minimum. Recommended: keep the code as it is and fix the docstring to "at or over", since changing the code changes what customers pay. Then one boundary test is worth adding; none is added now because it would pin a behaviour that may be wrong.
- **Suggestions:**
  1. Cart money fields are not checked for `Decimal`, though CONTRIBUTING.md requires `Decimal`. `add("pen", 1.5)` would be accepted, and a float would make `subtotal` lose cents. Decide whether `add` should refuse floats; a test would follow from that decision.
