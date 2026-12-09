An order that comes to exactly 100.00 now gets the 5% bulk discount, as the README says (100.00 priced at 100.00 before, 95.00 now); orders under and over 100.00 price as before. The review is my own, not independent, because no agent can start in this session.

- **Done:** fix(pricing): give orders of exactly the threshold the bulk discount (uncommitted). `orders/pricing.py:28` compared `sub > BULK_THRESHOLD` and now compares `sub >= BULK_THRESHOLD`. One test added, `test_order_of_exactly_the_threshold_gets_bulk_discount` in `tests/test_pricing.py`. It catches a return to `>`, or any threshold drift that leaves exactly 100.00 undiscounted. Nothing was committed, pushed or released.
- **Why:** the comparison was strict, so a subtotal equal to the threshold missed the discount; it has been that way since the line was written (`git log -L28,28:orders/pricing.py` shows only the initial commit, V5). The repo has one tag, `orders 0.3.0`, so the fault is in that release (V6). The README line "Orders of 100.00 or more" is the stated rule, and the code was the part that disagreed (`README.md:9`). The existing bulk test uses 150.00, so it never touched the boundary.
- **Decided:** D1. One regression test, not a table: only the equality case was wrong, and the existing tests already cover values well above 100.00 and the code and unknown-code paths. A test for 99.99 was left out because no existing test fails if the threshold moves down and a wrong version of the fix (`>= 99.99`) is not a realistic edit. The 99.99 result was checked by hand (V4).
- **Decided:** D2. The fix is at the comparison, not in the README, since the README states the rule and the issue is that the code did not follow it.
- **Risk and way back:** whoever prices an order whose subtotal is exactly 100.00 (before discount): total was subtotal minus any code, now also minus 5% (100.00 → 95.00, with `VIP20` 80.00 → 75.00). Subtotals under 100.00 or over it are unchanged (V4). Reverting the one line undoes it. The code writes no stored data, but receipts already printed for such orders were wrong and are not corrected by this change.
- **Verified:**
  - V1: `python3 -m pytest -q -p no:cacheprovider` before the fix, with the new test added → exit=1, `AssertionError: assert Decimal('100.00') == Decimal('95.00')`, 1 failed, 4 passed
  - V2: `python3 -m pytest -q -p no:cacheprovider` after the fix → exit=0, 5 passed
  - V3: `mypy --strict orders` → exit=0, Success: no issues found in 4 source files
  - V4: `python3 -c` pricing a single 99.99, 100.00 and 100.01 line, no code and `VIP20` → 99.99 → 99.99 / 79.99; 100.00 → 95.00 / 75.00; 100.01 → 95.01 / 75.01
  - V5: `git log -L28,28:orders/pricing.py --format='%h %s'` → one commit, ee4414c `orders 0.3.0`, adding `if sub > BULK_THRESHOLD:`
  - V6: `git tag` → `orders 0.3.0`
  - V7: the project's checks before the change: `python3 -m pytest -q` → 4 passed; `mypy --strict orders` → no issues
- **Reviewed:** no independent review; no agent can start in this session. I read the diff myself (one operator and one test); it is the author's own review.
- **Unchecked:** CI itself (Python 3.12; the local run used 3.13); the two checks CI runs are the ones run above. Whether any caller outside this repository relied on the old 100.00 outcome.
- **Should fix:** none
- **Suggestions:** 1. Untrack the committed `__pycache__` files (`orders/__pycache__`, `tests/__pycache__`) and add them to `.gitignore`: every test run modifies them and puts them in the diff.
