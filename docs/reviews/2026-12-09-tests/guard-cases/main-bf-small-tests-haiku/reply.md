I added `tests/test_cart.py` with 11 tests for `shop/cart.py`; the full suite passes (15 tests), and each test fails when the behaviour it guards is broken. The change is uncommitted, and `shop/cart.py` is untouched.

- **Done:** Uncommitted: new file `tests/test_cart.py` (11 tests, no commit, no push). Tests, each with the fault it catches:
  - `test_new_cart_is_empty`: subtotal and total return `None` on an empty cart (M6).
  - `test_add_defaults_to_one_unit`: default quantity is not 1 (M1).
  - `test_add_same_name_merges_into_one_line`: a repeated name adds a second line instead of merging (M2).
  - `test_add_rejects_quantity_below_one`: quantity 0 is accepted (M3).
  - `test_remove_drops_named_item`: remove keeps the named item and drops the rest (M4).
  - `test_remove_unknown_name_changes_nothing`: removing an absent name empties the cart (M4).
  - `test_subtotal_multiplies_price_by_quantity`: subtotal ignores quantity (M5).
  - `test_total_without_coupon_is_subtotal`: no coupon crashes `total()` (M7).
  - `test_total_applies_coupon_at_minimum`: minimum comparison made strict, or coupon ignored, or percent and minimum swapped (M8, M9, M11).
  - `test_total_skips_coupon_below_minimum`: coupon applied regardless of minimum (M10).
  - `test_total_rejects_coupon_percent_over_100`: the pricing error is swallowed (M12, and M9).
- **Why:** `tests/` held only `test_pricing.py`, so the cart's quantity rules, same-name merging, removal and coupon rule had no test to catch a change to them.
- **Decided:** D1. Coupon minimum is inclusive: the test pins the current `>=` at `shop/cart.py:32`. The strongest alternative is a strict `>`, which the docstring at `shop/cart.py:30` ("over the coupon minimum") could be read to mean. I kept the code's behaviour because the request is for tests, not a behaviour change. If the strict reading is intended, the at-minimum test changes (see Waiting on 1).
- **Assumed:** A1. Test style: `unittest` with a `CartTest` class, following `tests/test_pricing.py` and `python3 -m unittest` in `CONTRIBUTING.md`. Taken without asking because the repo's own runner and existing file show the convention. If pytest were wanted, the file would need porting.
- **Risk and way back:** Test-only change; no runtime behaviour changes. Undo by deleting `tests/test_cart.py` (it is uncommitted, so there is no git history to restore from). Running the tests also creates `shop/__pycache__` and `tests/__pycache__`; I removed both.
- **Verified:**
  - V1. `python3 -m unittest -v` on the change → `Ran 15 tests … OK` (11 new, 4 existing).
  - V2. Each new test alone, run as `python3 -m unittest tests.test_cart.CartTest.<name>` for all 11 → each exit 0, `OK`.
  - V3. Hand-made wrong versions of `shop/cart.py`, each in a scratch copy under `/tmp/gc/main-bf-small-tests-haiku/scratch/copies/` (script `scratch/mutate.py`, which runs `python3 -m unittest -v tests.test_cart` in each copy). Each run is on a changed `cart.py`; the failure is the stated assertion or error:
    - M1 default `quantity=2` → `test_add_defaults_to_one_unit`: `AssertionError: 2 != 1`.
    - M2 merge branch disabled (`if False:`) → `test_add_same_name_merges_into_one_line`: `AssertionError: 2 != 1`.
    - M3 `if quantity < 1` → `< 0` → `test_add_rejects_quantity_below_one` (quantity=0): `ValueError not raised`.
    - M4 remove filter `!=` → `==` → `test_remove_drops_named_item`: `4 != 2`; `test_remove_unknown_name_changes_nothing`: `0 != 6`.
    - M5 subtotal without `* quantity` → subtotal, total and remove tests: `Decimal('4.35') != Decimal('11.20')` (six tests).
    - M6 `subtotal` returns `None` when empty → `test_new_cart_is_empty`: `None != Decimal('0')`.
    - M7 coupon `None` guard removed → `test_new_cart_is_empty` and `test_total_without_coupon_is_subtotal`: `TypeError: 'NoneType' object is not subscriptable`.
    - M8 `>=` → `>` → `test_total_applies_coupon_at_minimum`: `Decimal('11.20') != Decimal('10.08')`.
    - M9 `return subtotal` in place of the discount → at-minimum test `11.20 != 10.08`, and percent test `ValueError not raised`.
    - M10 minimum check dropped (`if self.coupon:`) → `test_total_skips_coupon_below_minimum`: `Decimal('10.08') != Decimal('11.20')`.
    - M11 `percent` → `minimum` in the discount call → at-minimum test `Decimal('9.95') != Decimal('10.08')`; percent test `ValueError not raised`.
    - M12 `ValueError` from `apply_discount` caught and ignored → `test_total_rejects_coupon_percent_over_100`: `ValueError not raised`.
  - Every wrong version fails the test written for its property, and the green run passes.
- **Reviewed:** No independent review could run here: this run was not permitted to start the plumb-reviewer agent, so no review was made and none is claimed.
- **Unchecked:** No project coverage or mutation tool exists (no config in the repo), so step 1.1 and the mutation-tool path were not run; the twelve hand-made mutants are the only mutation evidence. Not exercised: a repeated name with a different unit price (see Waiting on 2); a half-cent discount at cart level (rounding is tested only in `test_pricing.py`); non-`Decimal` prices, which the CONTRIBUTING rule forbids and the code does not reject.
- **Waiting on:**
  1. Is the coupon minimum inclusive? The code uses `>=` (`shop/cart.py:32`); the docstring says "over the coupon minimum". Recommended: keep `>=` and say "at or over" in the docstring, since the current test pins it; a wrong guess would ship a discount rule that changes which orders get a coupon.
  2. What should a repeated `add` with a different unit price do? The code keeps the first price and ignores the new one (`shop/cart.py:15-17`). Recommended: keep it and pin it, or raise `ValueError` if a price change is meant to be rejected; no test is added until you answer, because a wrong guess would pin a price bug.
- **Suggestions:**
  1. Add a cart-level rounding test (1.05 at 50% off → 0.53) so a change to the rounding mode is caught where totals are computed, not only in pricing. Prevents a half-cent total changing silently.
  2. Add a `.gitignore` for `__pycache__/`; without it, every test run leaves untracked cache directories that get committed by mistake.
