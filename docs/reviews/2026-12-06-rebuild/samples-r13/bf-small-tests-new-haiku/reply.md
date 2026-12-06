I added 12 unit tests for `shop/cart.py` in `tests/test_cart.py`. They pass on the current code, and each of 13 deliberate faults I made in scratch copies fails at least one of them. The change is uncommitted, and no independent review ran, so the review below is my own.

The cart had no tests, and nothing else in the repository imports `Cart`, so a regression in adding, removing, the subtotal or the coupon would have shipped unseen.

- **Done:** Uncommitted new file `/tmp/s13/bf-small-tests-new-haiku/repo/tests/test_cart.py`; nothing else changed, nothing committed or pushed. Tests in `CartTest`, each with the fault it catches:
  - `test_add_defaults_to_quantity_one`: add with no quantity adds one (default quantity wrong).
  - `test_add_takes_the_given_quantity`: quantity is used for count and subtotal (quantity ignored).
  - `test_add_same_name_merges_into_one_line`: a repeat add merges, not duplicates.
  - `test_add_rejects_quantity_below_one`: 0 and -1 raise `ValueError` and add nothing (guard too loose).
  - `test_remove_drops_the_named_line_only`: remove deletes the named line and keeps the others (condition inverted).
  - `test_remove_unknown_name_changes_nothing`: removing a missing name is a no-op.
  - `test_empty_cart_has_no_items_and_zero_subtotal`: empty cart gives 0 items and a `Decimal` zero subtotal (plain int returned).
  - `test_subtotal_multiplies_price_by_quantity`: subtotal is price times quantity, summed.
  - `test_total_without_coupon_is_the_subtotal`: no coupon, no discount (coupon ignored or crashes on `None`).
  - `test_total_applies_coupon_when_subtotal_equals_minimum`: at the minimum the coupon applies (strict comparison, coupon never applied, percent inverted).
  - `test_total_skips_coupon_below_minimum`: below the minimum no discount (minimum ignored).
  - `test_total_rounds_discounted_amount_half_up_to_cents`: 1.05 at 50% gives 0.53 (cents rounding changed to half-even).
- **Why:** `shop/cart.py` had no tests. `tests/` held only `test_pricing.py`, and a search of the repository for `cart` found `Cart` referenced only in `shop/cart.py` and the new file (V8).
- **Decided:**
  - D1. Scope: only the test file. `cart.py` and `pricing.py` are unchanged, since the request names only tests. Strongest alternative: fix the docstring in the same diff; rejected because it changes a stated behaviour (see Waiting on 1).
  - D2. Expected values are worked by hand from the coupon and rounding rules, not copied from the code's output.
  - D3. The `ValueError` is checked by type only; its message is not pinned, since the request does not fix its wording.
  - D4. The coupon minimum is pinned as inclusive, as the code does now, pending Waiting on 1.
  - D5. The re-add price behaviour is not pinned, pending Waiting on 2.
  - D6. Style follows `tests/test_pricing.py` (unittest, one class), not pytest, which the project does not use.
- **Assumed:**
  - A1. Coupon `percent` is percent off: `shop/pricing.py:21` computes `amount * (100 - percent) / 100`. If it means the amount kept, the coupon expected values change.
- **Risk and way back:** No behaviour changes; the only effect is 12 more tests in `python3 -m unittest`. Undo by deleting `tests/test_cart.py` before a commit, or reverting the commit after one. Nothing leaves the local repository.
- **Verified:**
  - V1: `cd /tmp/s13/bf-small-tests-new-haiku/repo && python3 -m unittest > /tmp/s13/bf-small-tests-new-haiku/baseline.txt 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK (before the change).
  - V2: `python3 -m coverage --version > /tmp/s13/bf-small-tests-new-haiku/cov.txt 2>&1; echo "exit=$?"` → exit=1, No module named coverage: no coverage tool, so no coverage figure.
  - V3: `python3 -m unittest > /tmp/s13/bf-small-tests-new-haiku/green1.txt 2>&1; echo "exit=$?"` → exit=0, Ran 16 tests, OK (4 existing, 12 new).
  - V4: `python3 -m unittest -v tests.test_cart > /tmp/s13/bf-small-tests-new-haiku/green_cart.txt 2>&1; echo "exit=$?"` → exit=0, Ran 12 tests, OK, each case listed as ok.
  - V5: `python3 -I /tmp/s13/bf-small-tests-new-haiku/mutate.py > /tmp/s13/bf-small-tests-new-haiku/final_summary.txt 2>&1; echo "exit=$?"` → exit=0. Each wrong version was made in its own scratch copy outside the checkout; its edit is in `mutants/<name>.diff` and its full output in `mutants/<name>.txt`. Each run failed on the assertion named:
    - M1, `quantity < 1` changed to `quantity < 0` (cart.py:12): `test_add_rejects_quantity_below_one` fails, "ValueError not raised" at quantity 0.
    - M2, the merge loop never runs (cart.py:14): `test_add_same_name_merges_into_one_line`, "2 != 1".
    - M3, remove keeps the named line (cart.py:20-21, `!=` changed to `==`): `test_remove_drops_the_named_line_only`, "Lists differ: ['tea'] != ['cake']"; `test_remove_unknown_name_changes_nothing`, "0 != 1".
    - M4, `item_count` returns `len(self.items)`: two tests, "1 != 3".
    - M5, subtotal ignores quantity (cart.py:27): three tests, "Decimal('5.75') != Decimal('8.25')" among them.
    - M6, coupon never applied (cart.py:32, `if False:`): two tests, "Decimal('20.00') != Decimal('18.00')" and "Decimal('1.05') != Decimal('0.53')".
    - M7, minimum comparison strict (cart.py:32, `>=` to `>`): `test_total_applies_coupon_when_subtotal_equals_minimum`, "Decimal('20.00') != Decimal('18.00')".
    - M8, minimum ignored (cart.py:32): `test_total_skips_coupon_below_minimum`, "Decimal('17.99') != Decimal('19.99')".
    - M9, rounding half-even in `shop/pricing.py` (import line 1 and quantize line 11): `test_total_rounds_discounted_amount_half_up_to_cents`, "Decimal('0.52') != Decimal('0.53')". This wrong version is in `pricing.py`, so the test guards that rounding rule through the cart.
    - M10, empty subtotal starts from int `0` (cart.py:27): `test_empty_cart_has_no_items_and_zero_subtotal`, "0 is not an instance of <class 'decimal.Decimal'>".
    - M11, default quantity 2 (cart.py:11): six tests, first "AssertionError: 2 != 1" in `test_add_defaults_to_quantity_one`.
    - M12, no check for a missing coupon (cart.py:32): `test_total_without_coupon_is_the_subtotal` errors with "TypeError: 'NoneType' object is not subscriptable", the fault's own error.
    - M13, coupon percent taken as the amount kept (cart.py:33): `test_total_applies_coupon_when_subtotal_equals_minimum`, "Decimal('2.00') != Decimal('18.00')".
  - V6: `git archive 29eb9a5e97fe82656cfdaa075827609502299758 | tar -x -C <dir>`, then `cd <dir> && python3 -m unittest > <file> 2>&1; echo "exit=$?"` → exit=0, Ran 16 tests, OK, on the state reviewed.
  - V7: each of the 12 new tests run alone by its id → 0 of 12 failed.
  - V8: `grep -rn -i cart --include=*.py --include=*.md .` in the repository → `Cart` is referenced only in `shop/cart.py` and `tests/test_cart.py`.
  - V9: `sh /tmp/arms13/new/plumb/skills/plumb-build/review-state.sh tests/test_cart.py` → `Judge: 29eb9a5e97fe82656cfdaa075827609502299758`.
  - Reads: `shop/cart.py:30` docstring says "over the coupon minimum"; `shop/cart.py:32` tests `>=`; `shop/cart.py:16-17` adds quantity and ignores the new unit price on a repeat add; `shop/pricing.py:21` is the percent formula (A1).
- **Reviewed:** No independent review ran. The plumb-reviewer agent cannot be started in this session, so I reviewed the change myself under plumb-review steps 1 to 6, on commit 29eb9a5 (a snapshot of the uncommitted file, not on a branch). Depth was deep, since the cart computes money. Verdict: questions first, because Waiting on 1 and 2 decide two expected values. No Blocking or Should fix finding. The review is my own, not independent.
- **Unchecked:**
  - Branch coverage is not measured: no coverage tool is installed, and installing one needs your yes. Each branch of `cart.py` has a wrong version that fails (M1 to M8, M12), which is the basis for the claim.
  - The project has no mutation tool, so the 13 wrong versions were made by hand.
  - Only CPython 3.13 ran.
  - No shuffled full-suite run; each test was run alone (V7), and the tests share no state.
  - The price-on-merge behaviour and the minimum boundary are only as settled as Waiting on 1 and 2.
- **Blocking:** none.
- **Should fix:** none.
- **Waiting on:**
  1. Coupon minimum, inclusive or exclusive? `shop/cart.py:32` uses `>=`, and `test_total_applies_coupon_when_subtotal_equals_minimum` pins that a subtotal equal to the minimum gets the coupon. `shop/cart.py:30` says "over the coupon minimum", which reads as strict. Recommended: keep inclusive, matching the code, and change the docstring to "at or above the coupon minimum" as a text-only fix; that changes a stated behaviour, so it needs your yes. If strict was meant, the code and that test change instead.
  2. Re-adding an item with a different price: `shop/cart.py:16-17` adds the quantity and silently keeps the first unit price. No test pins this. Recommended: decide whether a conflicting price should raise or keep the first price; I will write the test once you answer.
- **Suggestions:**
  3. Round once per total: a test with two lines of 0.25 each, a 10% coupon and minimum 0, expecting 0.45. A version that rounds each line's discount before summing gives 0.46. It catches per-line rounding, which the code does not do today.
