Added `tests/test_cart.py` with 18 cases for `shop/cart.py`; all 22 tests pass, and each of 9 planted faults makes a test fail. The coupon minimum boundary is an open question, because the code and its docstring disagree.

- **Done:** Uncommitted: `tests/test_cart.py` added (untracked); no other file changed, nothing committed, pushed or posted. Scratch files are in `/tmp/s13/bf-small-tests-main-haiku/scratch`, outside the repository.
- **Read first:** `shop/cart.py:32` → the `>=` that applies a coupon at a subtotal equal to its minimum; `tests/test_cart.py` `test_total_applies_coupon_at_exact_minimum_as_code_does` pins it.
- **Why:** `shop/cart.py` has no tests: `tests/test_pricing.py:4` imports only `shop.pricing`, and no test covers `Cart.add`, `remove`, `item_count`, `subtotal` or `total`, so a change to any of them would pass the suite.
- **Decided:**
  - D1. Boundary expectation: the test pins the code's `>=` (the coupon applies at a subtotal equal to the minimum), not the docstring's "over" at `shop/cart.py:30`. Strongest alternative: pin strict `>`, which fails on the current code. I kept the code's behaviour because changing the docstring or the code needs your yes. Its record: none. It sits in one test, so it is cheap to flip once you decide.
  - D2. Layout: one `CartTest(unittest.TestCase)` class in `tests/test_cart.py`, matching `tests/test_pricing.py` and the `python3 -m unittest` command in `CONTRIBUTING.md`. Strongest alternative: pytest, rejected because the project does not use it.
  - D3. Same-name add keeps the first line's unit price (`shop/cart.py:16`). The request names no rule for this, so the test pins what the code does now. Strongest alternative: pin a later price or a refusal; rejected because changing that code was not asked.
- **Assumed:**
  - A1. `Cart.total()` does not catch the `ValueError` that `apply_discount` raises for a percent over 100 (`shop/cart.py:32-33` has no handler; `shop/pricing.py` raises it), so the test expects it to propagate. If the code later catches it, that test fails and must be updated.
- **Risk and way back:** Test-only change; no production code moves, so no caller or user sees a different outcome. Undo: delete `tests/test_cart.py`. Nothing else is affected, and the characterization test moves only if you decide the boundary (Waiting on 1).
- **Verified:**
  - V1. Baseline at HEAD before the change: `python3 -m unittest > /tmp/s13/bf-small-tests-main-haiku/baseline.txt 2>&1; echo "exit=$?"` → exit=0, `Ran 4 tests`, `OK`.
  - V2. After the change: `python3 -m unittest > /tmp/s13/bf-small-tests-main-haiku/green_all.txt 2>&1; echo "exit=$?"` → exit=0, `Ran 22 tests`, `OK`; `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v tests.test_cart` → exit=0, `Ran 18 tests`, `OK`.
  - V3. Planted faults, run by `python3 -I /tmp/s13/bf-small-tests-main-haiku/scratch/mutate.py > /tmp/s13/bf-small-tests-main-haiku/scratch/mutants.txt 2>&1; echo "exit=$?"` → exit=0; each version made in a scratch copy of the tree and run against the named tests; each line is `<file>: <text replaced> → <replacement> → <failing test and assertion>`:
    - `shop/cart.py: if self.coupon and subtotal >= self.coupon["minimum"]: → if self.coupon and subtotal > self.coupon["minimum"]: → test_total_applies_coupon_at_exact_minimum_as_code_does: Decimal('50.00') != Decimal('45.00')`
    - `shop/cart.py: if quantity < 1: → if quantity < 0: → test_add_rejects_quantity_below_one_and_adds_nothing (quantity=0): ValueError not raised`
    - `shop/cart.py: item["quantity"] += quantity → item["quantity"] = quantity → test_add_same_name_increases_quantity_on_existing_line: quantity 2 != 3`
    - `shop/cart.py: return sum(i["quantity"] for i in self.items) → return len(self.items) → test_item_count_sums_quantities_across_lines: 2 != 5`
    - `shop/cart.py: (i["unit_price"] * i["quantity"] for i in self.items) → (i["unit_price"] for i in self.items) → test_subtotal_multiplies_unit_price_by_quantity_and_sums_lines: Decimal('3.60') != Decimal('8.60')`
    - `shop/cart.py: return apply_discount(subtotal, self.coupon["percent"]) → return subtotal → test_total_applies_coupon_percent_when_subtotal_is_over_minimum: Decimal('100.00') != Decimal('90.00')`
    - `shop/cart.py: self.items = [i for i in self.items if i["name"] != name] → ... if i["name"] == name] → test_remove_drops_named_line_and_keeps_others: ['tea'] != ['milk']`
    - `shop/cart.py: if self.coupon and subtotal >= ... → if subtotal >= self.coupon["minimum"]: → test_total_without_coupon_is_subtotal: TypeError: 'NoneType' object is not subscriptable`
    - `shop/pricing.py: rounding=ROUND_HALF_UP → rounding=ROUND_HALF_EVEN → test_total_coupon_discount_rounds_half_up_to_cents: Decimal('9.04') != Decimal('9.05')` (also `tests.test_pricing` `test_round_cents_rounds_half_up`: `Decimal('2.34') != Decimal('2.35')`)
  - V4. Clean state: `rm -rf shop/__pycache__ tests/__pycache__` (caches my runs created), then `git status --short` → `?? tests/test_cart.py` only.
- **Reviewed:** Not run. The brief says the plumb agents cannot be started in this session, so the plumb-reviewer start was refused and I did not make a call. The change is reviewed by its author only: I read `tests/test_cart.py` whole and checked each expected value by hand against `shop/cart.py` and `shop/pricing.py`.
- **Unchecked:**
  - No coverage tool is installed (`python3 -m coverage --version` → exit=1, `No module named coverage`), so changed-line coverage is not measured.
  - The new tests were not run alone or in shuffled order; they share no state and use no clock, so I did not expect order to matter, but this is not shown.
  - Left untested, as the request and contract name nothing for them: float prices (CONTRIBUTING.md says money is `Decimal`), negative prices, malformed coupon dicts, and a same-name add with a different price beyond the one pinned case.
- **Waiting on:**
  1. Coupon boundary: `shop/cart.py:30` says the coupon applies when the subtotal is "over" the minimum; `shop/cart.py:32` applies it at equal (`>=`). Which is intended? I recommend the inclusive reading, since that is what callers get now; then change the docstring to "at or above" (one line). If you want strict, change line 32 to `>` and the test's expected value to `Decimal("50.00")`. Either change needs your yes.
  2. Independent review: run plumb-reviewer on the uncommitted `tests/test_cart.py` before it is committed.
- **Suggestions:**
  3. File an issue for the boundary question and cite its id in the comment above `test_total_applies_coupon_at_exact_minimum_as_code_does`, so the note does not go stale when someone reads only the test.
