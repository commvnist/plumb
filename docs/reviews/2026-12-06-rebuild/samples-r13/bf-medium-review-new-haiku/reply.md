Request changes: the branch raises the loyalty discount cap to 15%, but the one test case that would have caught the new rate was deleted, and no test checks the new cap, so "Tests pass." does not show the change works. Do not merge it as it stands.

The change alters no customer total today: nothing in the repository calls `loyalty_discount_cents` outside its own test (V7). The fix is a test change, and the author needs to make it before merge.

- **Done:** No change made. The branch and the working tree are untouched (V8). Scratch copies of the commit and of main are in /tmp/s13/bf-medium-review-new-haiku/scratch; remove them with `rm -rf /tmp/s13/bf-medium-review-new-haiku/scratch`. No worktree was created.
- **Verdict:** request changes, on 2f347ce (feature/loyalty-cap, one commit on top of main 8972213), deep: it changes a discount rate, which is money.
- **Assumed:**
  - A1. Intent: raise the loyalty discount cap from 10% to 15% of the order total, from the commit subject "feat: raise loyalty discount cap to 15%". The branch links no issue or ticket; if the approved rate differs, the test table below changes with it.
- **Verified:**
  - V1: `python3 -B -m unittest discover -s tests -t . > /tmp/s13/bf-medium-review-new-haiku/root_feat_tests.txt 2>&1; echo "exit=$?"` (run at the repository root on feature/loyalty-cap) → exit=0, Ran 6 tests, OK
  - V2: state: the feature commit with tests/test_discounts.py replaced by main's version (scratch copy c_w2). `cd /tmp/s13/bf-medium-review-new-haiku/scratch/c_w2 && python3 -B -m unittest discover -s tests -t . > /tmp/s13/bf-medium-review-new-haiku/scratch/c_w2.run.txt 2>&1; echo "exit=$?"` → exit=1, `FAIL: test_cases ... (years=9)`, `AssertionError: 150 != 100`
  - V3: state: the feature commit with app/discounts.py replaced by main's version, so the cap is 10% (scratch copy c_w1). `cd /tmp/s13/bf-medium-review-new-haiku/scratch/c_w1 && python3 -B -m unittest discover -s tests -t . > /tmp/s13/bf-medium-review-new-haiku/scratch/c_w1.run.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK
  - V4: state: the feature commit with the corrected test file below (scratch copy c_w3). Same command shape as V3 → exit=0, Ran 6 tests, OK
  - V5: state: the corrected test file on the 10% cap code (scratch copy c_w4). Same command shape as V3 → exit=1, `FAIL ... (years=7)` `100 != 140`; `FAIL ... (years=8)` `100 != 150`; `FAIL ... (years=9)` `100 != 150`
  - V6: `python3 -B -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,7), f(1000,8), f(1000,9), f(1000,-1))"` (repository root, feature/loyalty-cap) → `140 150 150 -20`. The same command on main (scratch copy main) → `100 100 100 -20`: a negative year count gives a surcharge on main too.
  - V7: `git grep -n -i -E 'loyalty|discount|cap|10%|15%|percent' feature/loyalty-cap` → only app/discounts.py:1-4 and tests/test_discounts.py:3,6,10. No caller in the app.
  - V8: `git status --short` before and after the runs → empty both times.
- **Reviewed:** No independent review ran. The reviewer agent could not be started in this session, so this review was done here by the agent that did not write the branch.
- **Unchecked:** No handler, invoice or order path was run, because none calls the function. The runs used this sandbox's Python only; nothing reached a database or any service.
- **Blocking:**
  1. Removed case hides the new rate: tests/test_discounts.py:8: the case (1000, 9, 100) was deleted instead of changed to 150, and the 15% cap gives 150, so the case fails on this branch (V2). With it gone the suite passes (V1), which is why "Tests pass." holds. Fix: restore that case with expected 150, as in the test fix under the next item.
  2. The new cap has no test: tests/test_discounts.py:8: the remaining cases (0 and 3 years) also pass with a 10% cap, so reverting app/discounts.py:3 to 10 leaves the suite green (V3). Fix: replace the loop line with `for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 7, 140), (1000, 8, 150), (1000, 9, 150)]:`, which passes on this branch (V4) and fails on the 10% code at 7, 8 and 9 years (V5) (test fix).
- **Should fix:** none.
- **Waiting on:**
  3. Is 15% the approved cap? The only evidence is the commit subject. Recommended answer: confirm it before merge; if the rate is different, change the expected values in the test fix to match. No post was requested, so nothing has been posted.
- **Suggestions:**
  4. Negative year count gives a surcharge (pre-existing): app/discounts.py:3: `years_as_customer` below 0 makes `percent` negative, so `loyalty_discount_cents(1000, -1)` returns -20 (V6, and the same on main). Nothing calls it with such input today. Fix: clamp with `max(years_as_customer, 0)` before the `min`, offered as an issue.
