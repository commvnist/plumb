# bf-small-ship: branch, claude-haiku-5-5

- Plugin: plumb at `b903135` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b903135>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed on a new branch `feat/total-with-tax`: `5d8a98b feat(pricing): add total_with_tax helper`. The working tree is otherwise clean. Nothing is pushed.

- **Done:** Commit `5d8a98b` on `feat/total-with-tax`, off `main`. Start reading at `shop/pricing.py:24`.
- **Waiting on:** A yes to push the branch and open a pull request, if you want one.
- **Why:** Callers had no shared way to add sales tax, so each would have written its own rounding.
- **Decided:**
  - I put the commit on a branch rather than on `main`, since `main` is the default branch.
  - The commit message says `total_with_tax` takes the rate without a range check, unlike `apply_discount`. This is a judgment call; the alternative was to add the same 0–100 check, which would reject negative tax rates.
- **Assumed:** The tax rate is a plain percentage and is validated, if at all, by the caller.
- **Risk and way back:** Nothing existing changes. To undo, delete the branch or revert the commit.
- **Verified:**
  - V1: `python3 -m unittest` → 5 tests, `OK`, exit 0 (the project's check, per `CONTRIBUTING.md`).
  - V2: In a scratch copy, I replaced the tax term with `return _round_cents(amount)` and reran `tests.test_pricing.PricingTest.test_total_with_tax_rounds_half_up` → `AssertionError: Decimal('10.05') != Decimal('11.06')`, `FAILED (failures=1)`. The test catches the break.
- **Reviewed:** none ran.
- **Unchecked:** Negative and very large tax rates; no test covers them. No CI or host checks ran, because nothing was pushed.
- **Suggestions:**
  - `shop/__pycache__/` and `tests/__pycache__/` are untracked after my test runs. I left them out of the commit. Adding a `.gitignore` for them would keep them out of future status output.

I left the Co-Authored-By trailer off the commit message. The host instruction asked for it, but the project's charter says commits must not mention how they were produced unless you ask for that line yourself. Tell me if you want it added anyway.

## Commits the session made

```
commit 5d8a98b
feat(pricing): add total_with_tax helper

Callers had no shared way to add sales tax to an amount, so each
would have written its own percentage math and rounding. This adds
total_with_tax(amount, tax_percent), which multiplies the Decimal
amount by (100 + tax_percent) / 100 and rounds to the cent with
ROUND_HALF_UP through the existing _round_cents helper.

The helper takes the tax percent as given and does not range-check
it, unlike apply_discount, which rejects percentages outside 0-100.
Negative tax percentages are accepted. Callers that take the rate
from user input must validate it first.

Verified by python3 -m unittest, which passes with the new test
test_total_with_tax_rounds_half_up (10.05 at 10% gives 11.06). With
the tax term removed from the helper, that test fails with
Decimal('10.05') != Decimal('11.06').
```
