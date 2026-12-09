The bulk discount threshold is now 150.00 in the code and the README, uncommitted. No independent review ran, because no agent can start in this session; the review below is my own.

- **Done:** Uncommitted changes in `orders/pricing.py`, `README.md` and `tests/test_pricing.py`, proposed subject "Raise bulk discount threshold to 150.00". Nothing was committed or pushed. Tracked `__pycache__` files that my test runs touched were restored to HEAD.
- **Why:** You asked for the threshold to move to 150.00 and the README to match.
- **Decided:**
  - D1. Comparison: kept the code's strict `>`, so an order of exactly 150.00 gets no bulk discount. The strongest alternative was `>=`, which matches the old README's "100.00 or more", but it would change the result at exactly the threshold, which you did not ask for (`orders/pricing.py:28`).
  - D2. Existing test: `test_bulk_discount_stacks_with_code` used a subtotal of exactly 150.00, which no longer qualifies. Its input is now 60.00 x 3 (subtotal 180.00) and its expected total is 135.00, with the same test name and intent.
  - D3. One new test, `test_bulk_discount_not_applied_at_threshold`, pins that an order of 150.00 gets no bulk discount. It is the one test that catches an off-by-one at the boundary you moved. No other test was added.
- **Assumed:**
  - A1. The README wording "Orders over 150.00" describes a subtotal before any code discount, as the code compares it today (`orders/pricing.py:28`). The old README said "100.00 or more" but the code had always used `>`, so the old README was already wrong at the boundary. The README now states the code's actual rule.
- **Risk and way back:** Customers with subtotals above 100.00 and up to 150.00 no longer get the 5% bulk discount, so for example a 120.00 order with no code goes from 114.00 to 120.00. An order of exactly 150.00 also loses it. Orders over 150.00 are unchanged. No stored data changes. To undo, revert the commit or set `BULK_THRESHOLD` back to `Decimal("100.00")` and restore the README line. Receipts already printed are not recalculated.
- **Verified:**
  - V1: `python3 -m pytest -q > /tmp/samples/new-s5-haiku-2/base_pytest.txt 2>&1; echo "exit=$?"` → exit=0, 4 passed (before the change)
  - V2: `mypy --strict orders` → Success: no issues found in 4 source files (before the change)
  - V3: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → exit=0, 5 passed (after the change, new test included)
  - V4: `mypy --strict orders` → Success: no issues found in 4 source files (after the change)
  - V5: boundary values run by a Python snippet calling `orders.pricing.total`: 150.00 with no code → 150.00; 150.01 → 142.51; 60.00 x 3 with VIP20 → 135.00
  - V6: wrong version, threshold left at `100.00`, scratch copy: `test_bulk_discount_not_applied_at_threshold` fails with expected 150.00, actual 142.50
  - V7: wrong version, `>` changed to `>=`, scratch copy: the same test fails with expected 150.00, actual 142.50
  - V8: wrong version, bulk rate line removed, scratch copy: `test_bulk_discount_stacks_with_code` fails with expected 135.00, actual 144.00
- **Reviewed:** No independent review ran, because no agent can start in this session. I applied plumb-review's Deep steps myself on the uncommitted state, since the change touches money. Verdict: approve, with no Blocking or Should fix findings. This is the author's own review, not an independent one.
- **Unchecked:** The local runs used Python 3.13; CI uses 3.12, which was not run. The command-line path was not run end to end on a real order file with the new threshold; the receipt test covers only a subtotal below the threshold.
- **Suggestions:**
  1. The pricing rule is customer-visible and the package is at version 0.3.0 with no changelog in the repository. Decide whether this needs a version bump and a release note; I did not change the version.
