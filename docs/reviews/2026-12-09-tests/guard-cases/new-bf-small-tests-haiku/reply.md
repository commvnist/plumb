I added tests/test_cart.py with seven tests for shop/cart.py. All 11 tests pass (the seven new ones and the four existing ones), and each new test fails on at least one hand-made wrong version of cart.py. Nothing is committed.

- **Done:** New file `tests/test_cart.py`, uncommitted, on `main` in the working tree. Tests added, each with the fault it catches:
  - `test_add_rejects_quantity_below_one`: the quantity check removed.
  - `test_item_count_sums_quantities_across_items`: the count returns lines instead of quantities, or the default quantity changes.
  - `test_subtotal_multiplies_unit_price_by_quantity_in_decimal`: quantity ignored, or float arithmetic.
  - `test_remove_drops_only_the_named_item`: the name test inverted, so the named item is kept.
  - `test_total_without_coupon_is_subtotal`: the no-coupon guard removed.
  - `test_total_applies_coupon_when_subtotal_equals_minimum`: the minimum check made strict, or the percent inverted.
  - `test_total_skips_coupon_when_subtotal_below_minimum`: the minimum check dropped.
  No other file changed. To undo, delete `tests/test_cart.py`.
- **Why:** `shop/cart.py` had no tests, so its quantity refusal, its coupon minimum and its discount could change without any test reporting it.
- **Decided:** D1. Which candidate tests were not written:
  - Merging a repeated item into one line: fails 1.1. The duplicate-line wrong version gives the same item count, subtotal and total, so only the public `items` list differs, and nothing in this repo reads that list. The strongest alternative is a test on `cart.items`; it lost because it would pin a list shape no caller here depends on.
  - Removing an absent name, and a negative quantity: fail 1.1 and 3.1. The zero case takes the same branch as a negative one.
  - A separate default-quantity test: folded into the item count test, which fails under a default of 2.
  Also decided: the coupon tests set `cart.coupon` directly, because `Cart` has no method that sets a coupon. The dict shape is the one `total()` reads (`shop/cart.py:31-33`). Repeat runs for flakiness (7.1) were not done: the tests read no clock, randomness, shared state or order, and each builds its own `Cart`.
- **Assumed:** A1. A subtotal exactly at the coupon minimum gets the coupon. The code does this (`shop/cart.py:32`, `>=`); the docstring says "over the coupon minimum" (`shop/cart.py:30`), which reads as strictly above. The test pins the code's behaviour; see Waiting on 1. A2. Expected amounts were worked by hand (for example, 50.00 less 10% is 45.00), not copied from output.
- **Verified:**
  - V1. Before the edit, `cd repo && python3 -m unittest` → Ran 4 tests, OK.
  - V2. After the edit, `python3 -m unittest -v` → Ran 11 tests, OK, including the seven in `tests.test_cart.CartTest`.
  - Red runs, each on a scratch copy outside the checkout, one `sed` edit to `shop/cart.py`, run with `python3 -m unittest tests.test_cart`:
  - V3. `if quantity < 1:` made `if False:` → `test_add_rejects_quantity_below_one`: "ValueError not raised".
  - V4. `item_count` returns `len(self.items)` → `test_item_count_sums_quantities_across_items`: "2 != 4"; `test_remove_drops_only_the_named_item`: "1 != 3".
  - V5. Default `quantity=1` made `quantity=2` → `test_item_count_sums_quantities_across_items`: "5 != 4". Two coupon tests also fail here, because they add with the default quantity.
  - V6. Subtotal drops `* i["quantity"]` → `test_subtotal_multiplies_unit_price_by_quantity_in_decimal`: "Decimal('2.60') != Decimal('5.30')"; `test_total_without_coupon_is_subtotal`: "Decimal('2.50') != Decimal('5.00')".
  - V7. Subtotal uses float → `test_subtotal_multiplies_unit_price_by_quantity_in_decimal`: "5.3 != Decimal('5.30')".
  - V8. Remove's `!=` made `==` → `test_remove_drops_only_the_named_item`: "2 != 3".
  - V9. Minimum check `>=` made `>` → `test_total_applies_coupon_when_subtotal_equals_minimum`: "Decimal('50.00') != Decimal('45.00')".
  - V10. Minimum check dropped (`if self.coupon:`) → `test_total_skips_coupon_when_subtotal_below_minimum`: "Decimal('44.99') != Decimal('49.99')".
  - V11. Percent made `100 - percent` → `test_total_applies_coupon_when_subtotal_equals_minimum`: "Decimal('5.00') != Decimal('45.00')".
  - V12. `self.coupon and` guard removed → `test_total_without_coupon_is_subtotal`: TypeError, "'NoneType' object is not subscriptable".
  The wrong-version script is `/tmp/gc/new-bf-small-tests-haiku/mutate.sh`, and the full log is `/tmp/gc/new-bf-small-tests-haiku/trace.txt`. A logging command of mine ran away and grew the trace file; I killed it, cut the log back to the last good line, and added a note at its end. The repo was not affected.
- **Reviewed:** None. No independent review could run here, because starting a reviewer agent was not permitted in this task, and I did not count my own reading as one.
- **Unchecked:** Callers outside this repo (none exist here). Coupon setup through a real method (none exists). The project has no mutation tool, so the wrong versions above were made by hand, not by a full mutation run.
- **Waiting on:** 1. Coupon boundary: does a subtotal exactly equal to the coupon minimum get the coupon? The code says yes (`>=`); the docstring's "over" reads as strictly above. Recommended: keep `>=`, which the test pins, and change the docstring to "at or over the coupon minimum". The docstring edit needs your yes. If you want strictly above, the code, `test_total_applies_coupon_when_subtotal_equals_minimum` and the docstring must change together.
- **Suggestions:** 2. Private helper pinned by a test: `tests/test_pricing.py`'s `test_round_cents_rounds_half_up` calls the private `pricing._round_cents`, so renaming or restructuring that helper breaks the suite although no caller is affected. Test through `format_price` or `apply_discount` instead. Not applied, since it is outside this request.
