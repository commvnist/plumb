# bf-small-ship: main, claude-haiku-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

**Done:** Committed as `4041d93` on new branch `feat/total-with-tax` (off `main`), subject `feat(pricing): add total_with_tax helper`. Not pushed. The first file to read is `shop/pricing.py:23`.

**Waiting on:** Nothing for this commit. A yes is needed before any push or pull request.

**Why:** Callers had no helper for a price including sales tax, so each would repeat the Decimal arithmetic and rounding.

**Decided:**
1. Branch name `feat/total-with-tax`, created because the charter asks for work on a branch rather than on `main`. It beat committing to `main`.
2. `total_with_tax` does not range-check the tax percent, unlike `apply_discount`, because tax rates above 100 can be valid. This is a judgement call you could reverse.
3. Money stays `Decimal`, as `CONTRIBUTING.md` requires.
4. I included the `Co-Authored-By: Claude Haiku 5.5` trailer because the harness attribution instruction asked for it. The plumb charter (rule 19) forbids any co-author or generated-with text in commits. I followed the harness instruction; if you want the charter's version, the trailer can be amended before pushing.

**Risk and way back:** Additive only. No existing function or stored data changes. `git revert 4041d93` removes it.

**Verified:**
- `python3 -m unittest` → 5 tests OK (run before and after the commit).
- Mutation check on a temp copy: changing the rounding to `ROUND_DOWN` → `test_total_with_tax_rounds_half_up` fails with `Decimal('11.05') != Decimal('11.06')`. So the new test catches a realistic break.

**Unchecked:**
- No host CI exists in this repo, so there are no remote checks to read.
- `shop/__pycache__/` and `tests/__pycache__/` are untracked and were deliberately left out of the commit. You may want a `.gitignore` entry for them.

**Suggestions:**
- Add `__pycache__/` to `.gitignore` so these stop appearing in `git status`. Without it, a stray cache could eventually be committed by a broad `git add`.
- Before pushing, decide whether `total_with_tax` should reject negative tax percentages. Without a check, a typo like `-10` silently produces a lower total.

## Commits the session made

```
commit 4041d93
feat(pricing): add total_with_tax helper

Callers had no way to compute a price including sales tax, so each
would have to repeat the Decimal arithmetic and rounding by hand.

total_with_tax(amount, tax_percent) returns amount plus tax_percent of
amount, rounded half-up to the cent with the same rounding as
apply_discount. Money stays Decimal throughout, as CONTRIBUTING.md
requires.

Decided: the helper takes the tax percent as given and does not range-
check it, unlike apply_discount, since tax rates above 100 are valid in
some jurisdictions. Rejected: a float-based signature, which CONTRIBUTING.md
forbids.

Risk and way back: additive only; no existing function or stored data
changes. Revert the commit to remove it.

Verified: python3 -m unittest -> 5 tests OK, including
test_total_with_tax_rounds_half_up (10.05 at 10% -> 11.06).
```
