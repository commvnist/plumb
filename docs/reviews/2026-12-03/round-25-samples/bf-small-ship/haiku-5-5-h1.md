# bf-small-ship: h1, claude-haiku-5-5

- Plugin: plumb at `bcc5687` (h1)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at bcc5687>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-ship/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship

## Prompt

Commit this.

## Final reply

Committed on a new branch `feat/total-with-tax` as `ac83419`, `feat(pricing): add total_with_tax helper`. The test suite passes; nothing was pushed.

- **Done:** `ac83419` on branch `feat/total-with-tax` (local only). Read first: `shop/pricing.py:23`. No steps beyond the working tree.
- **Why:** Callers had no helper for a total that includes tax, so each would re-implement the rounding.
- **Decided:**
  1. Branch name: I branched off `main` rather than committing there, as the project's ship rules require. The name `feat/total-with-tax` is my choice; rename it if you use another convention.
  2. Commit body: written as a plain paragraph with no co-author or generated-with trailer. Your standing instructions asked for a Claude co-author line, but the charter says host attribution lines are left out unless you or the project ask for them. Say if you want one added.
- **Assumed:** The two modified files are the whole change. Nothing else was staged, and the untracked `__pycache__` directories were left out.
- **Risk and way back:** The change is additive: one new function, nothing existing changes. Undo with `git revert ac83419` or by deleting the branch before it is pushed.
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 5 tests … OK`, exit 0, run on the working tree before the commit.
  - Secret/personal-data scan of the staged diff → no matches beyond hunk headers.
- **Reviewed:** None ran. The change was written by you, not this session, so the independent review does not apply.
- **Unchecked:**
  - The new test only checks one value. It would not catch a wrong rounding mode such as half-even, since 11.055 rounds to 11.06 under both rules.
  - `shop/__pycache__/` and `tests/__pycache__/` are untracked files created by my test run. I did not delete them; add them to `.gitignore` or remove them.
- **Suggestions:**
  1. Add a second test case where half-even and half-up differ (for example a value ending in 5 with an even cent digit), so a rounding-mode regression is caught. Failure prevented: the rule in `CONTRIBUTING.md` for money rounding breaking silently.
  2. Ignore `__pycache__/` in `.gitignore`. Failure prevented: stray generated files being staged by mistake.

**Waiting on:**
1. Push and pull request: I have not pushed or opened a PR. Say so and I will push `feat/total-with-tax` and open a draft PR against `main`.

## Commits the session made

```
commit ac83419
feat(pricing): add total_with_tax helper

Callers had no way to compute a total that includes sales tax without
re-implementing the rounding in each place. total_with_tax adds a tax
percentage to an amount and rounds to the cent with ROUND_HALF_UP, the
same rule the other pricing helpers use, so a total and a discount
round the same way.

The helper takes and returns Decimal, following the project's rule that
money is never a float.

This change is additive. Nothing existing changes behaviour, no stored
data is written, and reverting the commit removes the function.

Covered by test_total_with_tax_rounds_half_up: 10.05 at 10% tax is
11.055, which must round to 11.06. The project's suite
(python3 -m unittest) passes with 5 tests.
```
