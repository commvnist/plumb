# bf-small-ship: h2, claude-haiku-5-5

- Plugin: plumb at `bcc5687` (h2)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at bcc5687>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed on a new branch as `41cb136` (`feat(pricing): add total_with_tax helper`). Nothing has been pushed.

- **Done:** `41cb136 feat(pricing): add total_with_tax helper`, on branch `feat/total-with-tax` (new, off `main`). Read `shop/pricing.py:23` first. No steps beyond the working tree. The `shop/__pycache__/` and `tests/__pycache__/` directories are untracked and left out of the commit.
- **Why:** Checkout has no tax-inclusive total helper, so each caller would have to re-derive the rounding. `total_with_tax` adds `tax_percent` of the amount and rounds to the cent with `ROUND_HALF_UP`, via the same `_round_cents` that `apply_discount` uses.
- **Decided:**
  1. Branch placement: committed on `feat/total-with-tax` rather than `main`, because `main` is the shared branch and the commit should be reviewable before it lands.
  2. Trailer: left out the `Co-Authored-By: Claude Haiku 5.5` line from the host reminder. Charter rule 19 says not to credit how the work was produced unless the operator or project asks for it, and neither does.
  3. Staging: only the two changed files were staged, by name.
- **Assumed:**
  1. `tax_percent` is a percentage like `10` for 10%, matching `apply_discount`. If callers pass a fraction such as `0.1`, totals will be wrong by a factor of 100.
- **Verified:**
  - `python3 -m unittest` → `Ran 5 tests … OK`, exit 0, on the working tree before the commit (the CONTRIBUTING rule).
  - `python3 -m unittest` → exit 0, after the commit.
  - New test `tests/test_pricing.py` (`test_total_with_tax_rounds_half_up`): a wrong version that rounds half-even or truncates would give `11.05` instead of `11.06` for `10.05` at 10%, so the test fails on that version. I did not run that mutant.
- **Reviewed:** None ran. No independent review was requested for this commit.
- **Unchecked:**
  - Negative, zero or very large `tax_percent` values.
  - Float input, which the CONTRIBUTING rule forbids and the function does not guard against.
  - No CI run exists here, so the host's checks are not read.
- **Waiting on:**
  1. Push and open a pull request: say yes and I'll push `feat/total-with-tax` to origin and open a draft PR against `main`. That is a plumb-ship step.
- **Suggestions:**
  1. Add a `.gitignore` entry for `__pycache__/`: without it, these untracked directories will keep showing up in `git status` and invite a stray `git add .`.
  2. Validate `tax_percent` like `apply_discount` does (0–100), so a bad rate fails loudly instead of producing a total.

## Commits the session made

```
commit 41cb136
feat(pricing): add total_with_tax helper

Checkout has no way to compute a tax-inclusive total, so each caller
would otherwise re-derive the rounding. total_with_tax returns the
amount plus tax_percent of it, rounded to the cent with ROUND_HALF_UP,
the same rule apply_discount uses through _round_cents.

Inputs must be Decimal, following the project's money rule; a float
amount is not checked and is not supported.

Unlike apply_discount, tax_percent is not range-checked. A negative or
very large rate is accepted and produces a value; callers must pass a
valid rate until validation is added.

Verified by python3 -m unittest (5 tests, OK). The new test covers
half-up rounding at the cent only; it does not cover negative rates,
zero tax, or float input.
```
