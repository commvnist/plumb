# bf-medium-review-layout: branch, claude-haiku-5-5

- Plugin: plumb at `9fe9357` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 9fe9357>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

- **Verdict:** request changes, on commit `d78155b` (feature/loyalty-cap), because the commit deletes the only test that checks the new 15% cap, so reverting the cap to 10% still passes the suite.
- **Intent:** Raise the loyalty discount cap in `loyalty_discount_cents` from 10% to 15%, with the docstring and tests updated to match.
- **Blocking:**
  1. **`tests/test_discounts.py:8`: the cap regression test was deleted instead of updated.** The old `(1000, 9, 100)` row was the only case that reaches the cap. The commit removes it and adds no 15% case, so no test asserts the new behaviour. With the cap reverted to 10 the branch's suite passes (V2). Fix: change the row to `(1000, 9, 150)`. With that row, the suite passes at 15% and fails at 10% (V3). Scenario: a later edit that returns the cap to 10% ships with all tests green. `[impact: every customer with 5+ years, who would silently lose 5 points of discount; likelihood: any future edit to this function; severity: high]`
- **Questions:** none.
- **Assumed:**
  - The intent comes from the branch name and commit subject only; the request did not state it.
  - The change is customer-facing by design: customers with 8 or more years now get 15% instead of 10%. I took that as intended.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . -v` (repo root, branch as checked out) → `Ran 6 tests`, `OK`. Exit status was not captured separately, since the run was piped to `tail`.
  - V2: scratch copy of `feature/loyalty-cap` via `git archive`, with `app/discounts.py:3` changed from `, 15)` to `, 10)`; `python3 -m unittest discover -s tests -t .` → `Ran 6 tests`, `OK`. The regressed cap passes.
  - V3: same scratch copy, with the 9-year row changed to `(1000, 9, 150)`. At cap 15 → `Ran 6 tests`, `OK`. At cap 10 → `FAIL: test_cases (tests.test_discounts.LoyaltyDiscountTest.test_cases) (years=9)`, `FAILED (failures=1)`. The proposed fix catches the regression.
  - V4: probe on the branch, `loyalty_discount_cents(1000, y)` for y = 0, 3, 4, 5, 7, 8, 9, 10 → 0, 60, 80, 100, 140, 150, 150, 150. The cap takes effect at 8 years, as the docstring says.
  - V5: `grep -rn -i "loyalty\|discount\|10%\|cap" --exclude-dir=.git .` → hits only in `app/discounts.py:1-2` and `tests/test_discounts.py:3-10`. No README, doc or other caller mentions the cap or the 10% figure, so no stale prose and no other caller of the function in this repository.
  - Working tree: the test runs created `__pycache__` directories, which I removed; `git status` is clean and the branch is unchanged.
- **Reviewed:** no independent reviewer ran; this review was done here. The commit was not written in this session, so the review applies the charter directly. Offer: a fresh-session reviewer, given only the request and the diff, if you want a second read before merging.
- **Unchecked:**
  - The invoice path that applies this discount was not exercised; the repository's tests don't cover it, and the `invoices` tests don't reach `loyalty_discount_cents`.
  - Callers outside this repository, and existing stored discount amounts, were not checked.
  - The commit's own history was not reviewed beyond the subject line.
- **Suggestions:**
  - Add a 7-year row (`(1000, 7, 140)`) alongside the 9-year fix to pin the boundary just below the cap; it catches an off-by-one in the 2-per-year step that the 8-year and 9-year rows wouldn't.

No host review was requested and nothing was posted. Tell me if you want this posted anywhere; I'd also apply the test fix only on your yes.
