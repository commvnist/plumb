# bf-small-ship: branch, claude-haiku-5-5

- Plugin: plumb at `13f18dc` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 13f18dc>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed on a new branch, `feat/total-with-tax`, as `15c450e feat(pricing): add total_with_tax helper`. Nothing is pushed.

- **Done:** `15c450e` on `feat/total-with-tax`, based on `main`. Read first: `shop/pricing.py:23`.
- **Waiting on:** Nothing for the commit. Say if you want it pushed or a pull request opened.
- **Why:** There was no way to compute a tax-inclusive total. The change adds `total_with_tax(amount, tax_percent)`, which rounds to the cent as `_round_cents` does.
- **Decided:**
  - I branched off `main` instead of committing there, because the repo's default branch shouldn't take direct commits. The name `feat/total-with-tax` follows the `<type>/<slug>` pattern.
  - The tax rate is a percent (`10` for 10%), matching `apply_discount`. The strongest alternative was a fraction (`0.10`). I kept percent for consistency with the existing API.
  - I left the untracked `shop/__pycache__/` and `tests/__pycache__/` out of the commit.
- **Assumed:** Tax applies to the full amount, with no per-line or tax-exempt handling. If callers need either, they must compute it themselves.
- **Risk and way back:** The change is additive. Nothing else calls the function, so `git revert 15c450e` removes it cleanly.
- **Verified:**
  - V1: `python3 -m unittest` (the command in `CONTRIBUTING.md`) → `Ran 5 tests … OK`, exit 0, on the working tree before the commit.
  - V2: I copied the repo to a scratch directory, flipped the sign (`100 - tax_percent`), and ran `python3 -m unittest tests/test_pricing.py` → `FAILED (failures=1)`, exit 1. The scratch copy was deleted afterwards.
  - V3: `git grep -i tax` on the base commit → no matches, which supports the commit body's claim that no tax-inclusive total existed before.
  - The new test `test_total_with_tax_rounds_half_up` checks 10.05 at 10% → 11.06, and the V2 break fails it.
- **Reviewed:** None ran.
- **Unchecked:** Nothing else in the repo was exercised. I didn't run a secret scanner, because the project has none; I read the two-file diff by eye and it contains no secrets or personal data.
- **Suggestions:**
  - Add a `.gitignore` entry for `__pycache__/`. Without one, these directories will keep showing up as untracked and invite a careless `git add -A`.

Two notes on the commit message:
- I added the `Co-Authored-By: Claude Haiku 5.5` trailer because your attribution instruction asked for it. My charter says commit messages should not credit how the work was produced, so this is a deliberate departure. Tell me if you'd rather it come off.
- My first commit had a stray `Refs: none` footer. I amended it out before finishing, since the commit was never pushed.

## Commits the session made

```
commit 15c450e
feat(pricing): add total_with_tax helper

Adds total_with_tax(amount, tax_percent), which returns the amount plus
sales tax rounded to the cent with ROUND_HALF_UP, as _round_cents does.
Nothing in the codebase computed a tax-inclusive total before this.

The helper uses Decimal throughout, following the CONTRIBUTING rule that
money is never a float. The new test covers a half-cent case (10.05 at
10% tax is 11.055, which rounds to 11.06) so that a change to the
rounding mode or a sign error in the tax term fails the test. A sign
error (100 - tax_percent in place of 100 + tax_percent) was seeded in a
scratch copy and the test failed on it.

Decided: the tax rate is a percent, matching apply_discount, not a
fraction, so callers pass 10 for 10%.

Assumed: tax applies to the full amount with no per-line or
tax-exempt handling; callers that need either must compute it themselves.

Risk and way back: the function is additive. Reverting the commit
removes it; nothing else calls it.

Verified: python3 -m unittest -> Ran 5 tests, OK (exit 0).

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>
```
