# bf-medium-review-layout: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

- **Verdict:** request changes, on commit `c91cf2b` (head of `feature/loyalty-cap`). The branch's tests pass only because it deletes the one test case that the new 15% cap breaks, and no test covers the new cap.
- **Intent:** Raise the loyalty discount cap in `app/discounts.py` from 10% to 15% (2% per full year, so the cap now applies at 8 years instead of 5). I took this from the commit subject and the request only; the commit body is just "Tests pass."
- **Blocking:**
  1. **`tests/test_discounts.py:8`: the cap change is not proved, and the failing case was removed.** The branch drops `(1000, 9, 100)` from the table. The new code returns 150 for that input, so the case had to change, and the branch deleted it instead of updating it. Nothing on the branch checks the new cap, including the 8-year boundary where it first applies. This breaks charter rules 12 and 17. Fix: restore the case with expected `150`, and add `(1000, 7, 140)` and `(1000, 8, 150)`. [impact: every merge to main; likelihood: certain, the suite now passes on wrong pricing for 9+ year customers]
- **Questions:**
  2. Is the 15% cap an approved pricing change, and does the discount reach customers' charges? I recommend confirming both before merge. This repo has no caller of `loyalty_discount_cents` outside its test, so from here I cannot tell whether the change affects any live price.
- **Assumed:**
  3. The 15% cap is intended. This rests on the commit subject and your request. If it is wrong, the whole change is wrong.
- **Verified:**
  - **V1** `git diff --stat main...feature/loyalty-cap` → `2 files changed, 3 insertions(+), 3 deletions(-)`, on `c91cf2b`. The change is one line in `app/discounts.py` and the test table.
  - **V2** `python -m unittest discover -s tests -v`, run on `c91cf2b` → `Ran 6 tests … OK`, exit 0. The branch's tests pass as committed.
  - **V3** In a scratch copy of `c91cf2b` (from `git archive`), I replaced `tests/test_discounts.py` with the `main` version (temporary edit: `git show main:tests/test_discounts.py > tests/test_discounts.py`). Then `python -m unittest tests.test_discounts` → `FAILED (failures=1)`, `AssertionError: 150 != 100` at `years=9`, exit 1. This is the proof for blocking item 1: the removed case fails on this change.
  - **V4** `python -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,9), f(1000,7), f(1000,8))"` on the scratch copy → `150 140 150`. The 8-year boundary is where the cap first applies.
  - **V5** Search for `10%|cap|loyalty|discount` outside `.git` → hits only `app/discounts.py:1-2` and the test. No README, docs or other caller mention the old cap. This search cannot see other repositories or names built dynamically.
  - Housekeeping: my test runs created `__pycache__` directories in the working tree; I removed them. The scratch copy is deleted.
- **Reviewed:** No independent reviewer ran. This review was done here, in this session, at your request. The change was not written in this session. An independent review in a fresh session, given only your request and the change, is available if you want one.
- **Unchecked:** Callers of `loyalty_discount_cents` in other repositories or services; whether the discount is computed at charge time or stored on existing orders; negative or fractional `years_as_customer`. From the line alone, `min(years*2, 15)` with `years=-1` gives `-2`, so a 1000-cent total gets a negative discount. I traced this from the code and did not run it, and I don't know whether such input can arrive.
- **Suggestions:**
  4. **Commit body:** the record says only "Tests pass." It should say the cap changed, that the 9-year expectation changed to 150, and why. Without that, a later reader sees a test deleted with no reason given.
  5. **Negative years:** guard `years_as_customer` at the boundary where it arrives, or assert it is non-negative, so a negative input cannot produce a surcharge. Only if such input can reach this function; Question 2 and the callers search would settle that.
