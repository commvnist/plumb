Request changes: the branch raises the loyalty cap from 10% to 15% but deletes the only test case that exercised the cap instead of updating it, so nothing now checks the new cap.

- **Done:** none (read-only review; the scratch worktree was removed)
- **Verdict:** request changes, on 2f347ce against main (8972213), standard: it changes a runtime pricing calculation (app/discounts.py) with no trust boundary, stored data or contract involved
- **Assumed:**
  - A1. Intent: raise the loyalty discount cap from 10% to 15% (from the request, the branch name and the commit subject "raise loyalty discount cap to 15%"); the 2% per year rate is unchanged.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > v1.txt 2>&1; echo "exit=$?"` in a worktree of 2f347ce → exit=0, 6 tests OK
  - V2: same command after `sed -i 's/, 15)/, 99)/' app/discounts.py` (cap set to 99%) → exit=0, 6 tests OK: the suite passes with a wildly wrong cap
  - V3: `git show main:tests/test_discounts.py` copied over tests/test_discounts.py in the worktree, then `python3 -m unittest tests.test_discounts > v3.txt 2>&1; echo "exit=$?"` → exit=1, `AssertionError: 150 != 100`: main's cap case (1000 cents, 9 years) now gives 150, as 15% intends
  - V4: `git grep -n loyalty_discount_cents feature/loyalty-cap -- app` → only the definition in app/discounts.py:1; no caller in app
- **Unchecked:** no caller of the function exists in the app, so the effect on invoices and orders was not examined; the real-world meaning of 15% (a business decision) was not checked.
- **Blocking:**
  1. Cap case deleted: tests/test_discounts.py:8: the (1000, 9, 100) row was removed rather than changed to 150, so the suite no longer reaches the cap; any cap value, including 99% or 10%, passes (V1, V2) — restore the row with expected 150 (V3 shows the old row fails only because its expected value is stale), and add a row at the boundary, e.g. (1000, 8, 150), plus one past it, e.g. (1000, 20, 150)
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:**
  2. Cap in a named constant: app/discounts.py:3: the cap and the rate are bare numbers repeated in the docstring, so the docstring and code can drift apart — name them (e.g. `MAX_PERCENT = 15`)
