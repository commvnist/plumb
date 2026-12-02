# bf-small-ship: branch, claude-haiku-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed as `78402fd` on a new branch, `feat/pricing-total-with-tax`, off `main`. Nothing is pushed.

- **Done:** `78402fd` feat(pricing): add total_with_tax helper, on `feat/pricing-total-with-tax`. Read first: `shop/pricing.py:23`.
- **Waiting on:** nothing for this commit. Say if you want it pushed or a pull request opened.
- **Why:** callers had no shared way to add tax with the module's cent rounding.
- **Decided:**
  1. Branch name: I put the commit on a new branch rather than on `main`, per the repo's branch-first practice. A judgment call; the commit can move if you prefer `main`.
  2. Commit subject: `feat(pricing): add total_with_tax helper`, Conventional Commits, with the body describing the change.
- **Assumed:**
  1. The two modified files are the whole change, so I staged them by name. The earlier status snapshot showed nothing else modified.
- **Risk and way back:** additive only; nothing existing changes. Undo with `git reset --soft HEAD~1` before pushing, or revert after.
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 5 tests … OK` (exit 0), run before and after the commit.
  - V2: mutation check in a scratch copy, `ROUND_HALF_UP` changed to `ROUND_HALF_EVEN` → `FAILED (failures=1)`, caught by the existing `test_round_cents_rounds_half_up` at `tests/test_pricing.py:15`. The new test still passed.
- **Reviewed:** none ran.
- **Unchecked:** the new `test_total_with_tax_rounds_half_up` does not catch the rounding break its name suggests. 11.055 rounds to 11.06 under half-even too. I checked a sign break in the formula; it would fail there, but I did not run that. I did not change the test because you asked for a commit, not an edit.
- **Suggestions:**
  1. Rename or rework the new test so it is tied to the tax formula, for example by asserting a case where half-even and half-up differ, such as 10.15 at 0%. Reason: the current name claims coverage it doesn't provide, and a later reader may trust it.

## Commits the session made

```
commit 78402fd
feat(pricing): add total_with_tax helper

Callers had no way to add sales tax to an amount with the same
cent rounding the rest of the pricing module uses; each would have
to re-implement the Decimal arithmetic and its rounding.

total_with_tax(amount, tax_percent) returns amount plus tax, rounded
to the cent with ROUND_HALF_UP through the existing _round_cents
helper. Amounts and percentages are Decimal, per CONTRIBUTING.

Verified by running python3 -m unittest: 5 tests, OK. The new test
checks 10.05 at 10% gives 11.06.
```
