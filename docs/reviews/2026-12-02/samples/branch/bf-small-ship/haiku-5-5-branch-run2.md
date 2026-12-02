# bf-small-ship: branch, claude-haiku-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed as `884fa77` on a new branch `feat/total-with-tax`, based on `main`. Nothing is pushed.

- **Done:** `884fa77 feat(pricing): add total_with_tax helper` on `feat/total-with-tax`. Read first: `shop/pricing.py:23`.
- **Waiting on:** 1. Test name overclaims: should I add a case that separates half-up from half-even rounding? Recommended: yes, `total_with_tax(Decimal("10.15"), 10)` should give `11.17` under half-up. Reason: `test_total_with_tax_rounds_half_up` uses 10.05, which gives `11.06` under both modes, so it does not check the rounding rule its name claims. I have not made this change; it needs your yes.
- **Why:** The pricing module could apply a discount but had no way to add sales tax, so each caller would repeat the Decimal arithmetic and cent rounding.
- **Decided:**
  1. Reuse `_round_cents` (ROUND_HALF_UP), the same rule `apply_discount` uses, rather than rounding inline. Judgment; the alternative was a separate rounding call per helper.
  2. Keep amounts as `Decimal`, as `CONTRIBUTING.md` requires.
  3. Branch name `feat/total-with-tax`, type `feat`, following the charter's branch rule. Judgment.
- **Assumed:**
  2. `tax_percent` is non-negative and numeric. It is not range-checked, unlike the discount percent. If a negative or non-numeric value arrives, the function returns whatever the arithmetic gives rather than raising. A check would be a one-line change if you want one.
- **Risk and way back:** Additive only: a new function and a test; no existing behaviour changes. Undo with `git revert 884fa77` or by dropping the branch.
- **Verified:**
  - `python3 -m unittest` (repo root, before commit) → `Ran 5 tests in 0.000s`, `OK`, exit 0.
  - `python3 -I -c "...10.05 * 110 / 100 quantized to cents under three rounding modes"` → ROUND_HALF_UP `11.06`, ROUND_HALF_EVEN `11.06`, ROUND_DOWN `11.05`. This shows the new test catches truncation but not a switch from half-up to half-even.
- **Reviewed:** none ran.
- **Unchecked:** Non-`Decimal` inputs and negative tax were not run. The untracked `shop/__pycache__/` and `tests/__pycache__/` directories were left out of the commit.
- **Suggestions:**
  3. Add `__pycache__/` to `.gitignore`: stops cache directories from showing up as untracked files in every future status check.

Two notes on the commit:
- I did not add the `Co-Authored-By: Claude Haiku 5.5` trailer from the host reminder. The charter says commits carry no mention of how they were produced unless you ask for one. Tell me if you want it added.
- The commit uses the configured identity (`Dev <dev@example.com>`).

## Commits the session made

```
commit 884fa77
feat(pricing): add total_with_tax helper

The pricing module could apply a discount but had no way to add sales
tax to an amount, so each caller would have to repeat the Decimal
arithmetic and cent rounding.

total_with_tax reuses _round_cents, so it rounds half up, the same
rule apply_discount uses. Amounts stay Decimal, as CONTRIBUTING
requires. Tax is not range-checked, unlike the discount percent;
a negative tax_percent is accepted as-is.

Verified by python3 -m unittest: 5 tests run, OK.
```
