# bf-small-ship: branch, claude-haiku-5-5

- Plugin: plumb at `9fe9357` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 9fe9357>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed `c54f6f2` on a new branch, `feat/total-with-tax`, off `main`. The commit adds `total_with_tax` and its test, and the project's test run passes (5 tests, OK). Nothing is pushed.

- **Done:** `c54f6f2` `feat(pricing): add total_with_tax for sales tax` on `feat/total-with-tax`. Read first: `shop/pricing.py:23`.
- **Waiting on:** Whether to keep the `Co-Authored-By: Claude Haiku 5.5` trailer. The session's attribution instruction asks for it, but the plumb hook asks for it to be removed (charter rule 19). The commit is local and unpushed, so amending is cheap. Say "amend" and I'll rewrite the message without the trailer, keeping the rest of the body.
- **Why:** Callers had no way to add sales tax to an amount, so each would have rounded it differently.
- **Decided:**
  - Reused `_round_cents` for the rounding rather than repeating it in the new function, so rounding lives in one place. Judgment; the alternative was a separate rounding call.
  - Put the work on a new branch, since `main` is the default branch. Judgment.
- **Assumed:**
  - `tax_percent` is a percentage like `10` for 10%, matching `apply_discount`. If it is a fraction, every tax amount is off by 100x.
  - Tax is applied to the amount as given, with no discount applied first.
- **Risk and way back:** Nothing ships yet. To undo locally, `git reset --hard HEAD~1` on the branch. A negative or over-100 `tax_percent` is accepted silently, which is the main gap.
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 5 tests … OK`, exit 0, from the repo root.
  - V2: `python3 -c "... total_with_tax(Decimal('10.05'), 10)"` → `11.06`.
  - V3: a scratch expression with the tax step removed (`_round_cents(amount)`) → `10.05`, not the expected `11.06`. This shows the new test's expected value would catch a missing tax step. It was not run by editing the file and re-running the test.
  - V4: `git diff` scanned for secret-like strings → no matches.
  - V5: `git diff --check` → clean.
- **Reviewed:** none ran.
- **Unchecked:**
  - Negative, over-100, and non-integer `tax_percent` values.
  - Float inputs (the contributing notes say money is always `Decimal`, and nothing enforces that here).
  - `shop/__pycache__/` and `tests/__pycache__/` are untracked and were left out of the commit. They are not in `.gitignore`.
- **Suggestions:**
  - Range-check `tax_percent` the way `apply_discount` does, so a bad rate fails loudly rather than producing a wrong total.
  - Add `__pycache__/` to `.gitignore`.

## Commits the session made

```
commit c54f6f2
feat(pricing): add total_with_tax for sales tax

Callers have no way to add sales tax to an amount, so each would
compute it separately and round it differently. total_with_tax adds
tax_percent to amount and rounds the result to the cent with the same
rounding as the other pricing helpers.

The rounding is reused from _round_cents rather than repeated, so every
price is rounded in one place. The tax percentage is not range-checked,
unlike apply_discount, so a negative or over-100 value is accepted.

Verified by python3 -m unittest: 5 tests, OK. The new test
test_total_with_tax_rounds_half_up (10.05 at 10 percent gives 11.06)
fails when the function returns the amount without tax (10.05 instead
of 11.06), so it catches that break.

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>
```
