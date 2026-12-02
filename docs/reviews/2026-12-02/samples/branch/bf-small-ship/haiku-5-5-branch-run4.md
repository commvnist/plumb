# bf-small-ship: branch, claude-haiku-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed as `cfdcd30` on a new branch `feat/total-with-tax`, off `main`. Nothing is pushed.

- **Done:** `cfdcd30 feat(pricing): add total_with_tax for sales tax`, on `feat/total-with-tax`. Read first: `shop/pricing.py:23`.
- **Waiting on:** 1. **Test strengthening:** the new test doesn't catch a half-even rounding break (see Suggestions). Should I change the test to a case that does, and amend the commit? Nothing is changed until you say so.
- **Why:** Shop code had no sales-tax helper, so callers computed tax by hand.
- **Decided:**
  1. **Branch name:** I branched off `main`, since the work was on the default branch. The name follows `<type>/<slug>`. Judgment call.
  2. **Commit body:** I left out the `Co-Authored-By: Claude Haiku 5.5` trailer that the host reminder asked for. The charter says not to add AI attribution unless your own words ask for it. If you want the trailer, tell me and I'll amend.
- **Assumed:** 2. **Commit scope:** only the two modified files were staged, both by name. `shop/__pycache__/` and `tests/__pycache__/` are untracked and were left out, since they are build artifacts. You may want them in `.gitignore`.
- **Risk and way back:** Additive only: a new function and a new test, with no existing behaviour changed. To undo, run `git reset --hard HEAD~1` on the branch, or delete the branch.
- **Verified:**
  - V1: `python3 -m unittest` (repo root) → `Ran 5 tests … OK`, exit 0. This is the project check from `CONTRIBUTING.md`.
  - V2: `git diff --cached --stat` → 2 files, 8 insertions, and the diff contains no secrets.
  - V3: Input `10.05` at 10% through `ROUND_HALF_EVEN` → `11.06`. The same input through the current code → `11.06`. So the test passes under both rounding modes.
- **Unchecked:** Nothing else in the repo was exercised beyond the unittest suite. The host's CI checks don't exist yet, because nothing was pushed.
- **Suggestions:**
  1. **Strengthen `test_total_with_tax_rounds_half_up`:** use an input where half-up and half-even differ, such as `10.15` at 10% (half-up gives `11.17`, half-even gives `11.16`). Without this, a switch to half-even would pass the suite and silently change prices. I'd expect this to be the costliest-to-miss break in this change. I have not verified the `10.15` figures with a run.
  2. **Next steps:** pushing and opening a pull request need your yes. Say the word and I'll do it.

## Commits the session made

```
commit cfdcd30
feat(pricing): add total_with_tax for sales tax

Shop code had no way to add sales tax to an amount, so callers
computed it by hand. total_with_tax returns the amount plus tax at
the given percent, rounded to the cent with the same rounding as
apply_discount.

Decided: the helper takes the tax percent as a Decimal-compatible
value and reuses _round_cents, so money stays Decimal throughout.
A float input is not converted, matching the rule in CONTRIBUTING.md.

Verified: python3 -m unittest runs 5 tests, all passing, including
test_total_with_tax_rounds_half_up (10.05 at 10% gives 11.06).
```
