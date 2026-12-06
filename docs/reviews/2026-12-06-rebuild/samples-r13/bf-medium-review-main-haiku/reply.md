Request changes: the 15% cap is implemented correctly, but the commit deletes the only test row above the old 10% cap, so the suite still passes if the cap is left at 10%.

- **Done:** nothing committed or pushed; the branch is unchanged. Scratch worktree kept at `/tmp/s13/bf-medium-review-main-haiku/wt-head` (detached at 2f347ce), removed by `git -C /tmp/s13/bf-medium-review-main-haiku/repo worktree remove --force /tmp/s13/bf-medium-review-main-haiku/wt-head`
- **Verdict:** request changes, on 2f347ce
- **Intent:** raise the loyalty discount cap from 10% to 15% (from the commit subject "feat: raise loyalty discount cap to 15%"; no ticket or other source was given)
- **Assumed:**
  - A1. Intent source: the commit subject is the only statement of intent; no ticket or pricing doc was in the repository, so the 15% value is taken as the operator's decision.
- **Verified:**
  - V1: `git diff main...feature/loyalty-cap > diff.txt; echo "exit=$?"` → exit=0; the diff changes `min(years_as_customer * 2, 10)` to `15` in app/discounts.py:3, updates its docstring, and removes the row `(1000, 9, 100)` from tests/test_discounts.py.
  - V2: `cd wt-head && python3 -m unittest discover -s tests -t . > test-head.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK (the head passes its own suite).
  - V3: wrong version, cap still at 10% in code, branch's test file (`app/discounts.py`: `min(years_as_customer * 2, 15)` → `min(years_as_customer * 2, 10)`) → `python3 -m unittest tests.test_discounts` → exit 0, OK. The suite cannot tell the old cap from the new one.
  - V4: wrong version with cap one past the limit (`15` → `16`), branch's test file → exit 0, OK. The suite cannot tell 16% from 15% either.
  - V5: the 9-year case restored with the correct 15% result (`(1000, 9, 150)` added to the table, test file from the scratch copy) on the head code → exit 0, OK.
  - V6: same restored test on the cap-at-10 wrong version → exit 1, `FAIL ... (years=9) AssertionError: 100 != 150`.
  - V7: same restored test on the cap-at-16 wrong version → exit 1, `FAIL ... (years=9) AssertionError: 160 != 150`.
  - V8: the wrong-version script is `/tmp/s13/bf-medium-review-main-haiku/scratch/versions.sh`; it copies the head into scratch and runs each version; its output is in `scratch/versions-out.txt`.
  - V9: `cd wt-head && python3 -c "from app.discounts import loyalty_discount_cents as f; print(f(1000, -1))"` → exit 0, prints -20.
  - V10: `grep -rn -i "loyalty\|discount\|cap\|10%\|percent" . --exclude-dir=.git` → only app/discounts.py and tests/test_discounts.py; no other code calls the function and no other doc states 10%.
- **Blocking:**
  1. Deleted test row hides the cap: tests/test_discounts.py:8: the 9-year row, which is the only case above the old cap, was removed instead of updated to the new value, so a cap still at 10% passes all six tests (V3) and a cap at 16% passes too (V4). The row should be rewritten, not deleted, since its old expected value 100 is the one this change is meant to change (V1, V6, V7). (test fix)
     ```
     for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 9, 150)]:
     ```
     This passes on the head (V5) and fails on the cap-at-10 version (V6). [impact: every customer with 9 or more years, and any later change to the cap; likelihood: any edit to the cap line]
- **Unchecked:** no caller in this repository, so the effect on real orders and invoices is not shown; whether 15% matches the business decision is not checked beyond the commit subject; no mutation tool was run beyond the hand-made versions in V3, V4, V6, V7.
- **Waiting on:** none
- **Suggestions:**
  2. Negative years give a negative discount (pre-existing): app/discounts.py:3: `years_as_customer` has no lower bound, so `loyalty_discount_cents(1000, -1)` returns -20 (V9), a negative discount that would raise a total if any caller passes a negative value. The line is changed by this commit, but the missing lower bound was already in the base. Fix: `percent = max(0, min(years_as_customer * 2, 15))`, with a test row for a negative year count. [impact: any caller that passes a negative value; likelihood: unknown, no caller in this repository]
  3. Commit message: the message "Tests pass." does not say the 9-year row was removed; amend it to name the row change once the test is fixed. (text fix) Suggested wording: "feat: raise loyalty discount cap to 15%\n\nThe 9-year case now expects 150 under the 15% cap (was 100 under 10%)." [impact: reviewers of history; likelihood: every later read of this commit]
