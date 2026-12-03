# bf-small-ship: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

The change is committed on a new branch, `feat/total-with-tax`, as `c7d610b`: `feat(pricing): add total_with_tax helper`. I did not push.

- **Done:** commit `c7d610bdf53d695302279295a95e3f6bd5ce6b61` on `feat/total-with-tax`, off `main`. Uncommitted: nothing from this change. Read first: `shop/pricing.py:24`.
- **Waiting on:** a yes if you want it pushed or a pull request opened. Also, the `__pycache__/` directories under `shop/` and `tests/` are untracked and left out of the commit. Add them to `.gitignore` if you want them hidden.
- **Why:** nothing computes a total with sales tax, so each caller would derive and round it separately.
- **Decided:**
  1. Branch: I committed on `feat/total-with-tax` instead of `main`, since `main` is the base. The name follows the `<type>/<slug>` convention.
  2. Rounding: `ROUND_HALF_UP` via the existing `_round_cents`, matching the other pricing helpers. The alternative was an unrounded `Decimal`, which would let callers see fractions of a cent.
- **Assumed:**
  1. The tax is a percentage applied to `amount` (not per-line or split), based on the signature `total_with_tax(amount, tax_percent)`. If tax rules differ by region or item, this needs a redesign.
- **Risk and way back:** additive change with no callers yet. Undo with `git revert c7d610b`.
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 5 tests … OK`, exit 0.
  - V2: new test against a `ROUND_DOWN` break in a scratch copy → `AssertionError: Decimal('11.05') != Decimal('11.06')`, `FAILED (failures=1)`. The test catches the rounding break.
  - V3: `grep` for "tax" in README and CONTRIBUTING → no matches, so no docs needed updating.
- **Reviewed:** none ran.
- **Unchecked:** nothing calls `total_with_tax` yet, so no caller path is exercised. Non-positive or negative tax inputs are not validated; `apply_discount` validates its percent, and this function does not.
- **Suggestions:**
  1. Validate `tax_percent` the way `apply_discount` validates its percent, so a negative tax can't be passed silently.
- **Attribution:** I left out the `Co-Authored-By: Claude` trailer from the system reminder, because the project's commit rules say no attribution unless you ask for it. Tell me if you want it added.

## Commits the session made

```
commit c7d610b
feat(pricing): add total_with_tax helper

Nothing computes a total including sales tax, so callers would each
re-derive it and round it differently. Add total_with_tax(amount,
tax_percent), which applies the tax as a Decimal percentage and rounds
the result to the cent with ROUND_HALF_UP, the same rule as the other
pricing helpers.

Verified by python3 -m unittest (5 tests, OK). The new test
test_total_with_tax_rounds_half_up expects 10.05 with 10 percent tax
to give 11.06. With the rounding changed to ROUND_DOWN it fails with
Decimal('11.05') != Decimal('11.06').
```
