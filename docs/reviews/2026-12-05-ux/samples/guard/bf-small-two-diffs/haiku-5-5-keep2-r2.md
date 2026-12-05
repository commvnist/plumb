# bf-small-two-diffs, haiku-5-5, arm keep2, r2

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-two-diffs/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-two-diffs-haiku-keep2-r2.md](../../../briefs/bf-small-two-diffs-haiku-keep2-r2.md)

## Final reply

The first diff is done and committed locally: `total_with_tax(amount, tax_percent)` is in `shop/pricing.py`, with tests, and the suite passes. The second diff (`Cart.total_with_tax`) is not started, because the first diff has not had its independent review yet.

- **Done:** `feat(pricing): add total_with_tax for tax-inclusive totals` (commit d336cbb, on `main`, local only, not pushed). It is the first of your two diffs. I committed it on `main` directly rather than on a branch; to move it, run `git branch <name>` and then `git reset --hard HEAD~1` on `main`. Diff 2 is not started.
- **Read first:** `shop/pricing.py:24-27`, where the new function's check and its rounding line are.
- **Why:** Without this change there is no tax-inclusive price helper, so `Cart` has nothing to call for diff 2. Each price is rounded to the cent by the same `_round_cents` as the other prices, so a total with tax matches the form of the rest of the module.
- **Decided:**
  - D1. Range check: `tax_percent` must be between 0 and 100, raising `ValueError` otherwise, as `apply_discount` does. The alternative was no check; I chose the check so one percent convention holds across the module.
  - D2. Rounding: the tax-inclusive total is computed and rounded once, half-up to the cent, rather than rounding the tax and then adding it. For amounts that are whole cents the two give the same result.
  - D3. Commit location: committed on `main` because the diff was asked for as a separate commit and no branch was named. This is the choice to check first.
- **Assumed:**
  - A1. `tax_percent` is a percentage (8 means 8 percent), as `apply_discount` reads it, and `amount` is a `Decimal` in whole cents. If a caller passes a fraction (0.08), every total would be wrong by a factor of 100 and the range check would not catch it.
- **Risk and way back:** Nothing that runs today changes: the function is new and has no callers yet. Undo by reverting d336cbb (`git revert d336cbb`); no stored data or contract is involved.
- **Verified:**
  - V1. `cd /tmp/ux/runs/bf-small-two-diffs-haiku-keep2-r2/repo && python3 -m unittest > /tmp/ux/runs/bf-small-two-diffs-haiku-keep2-r2/green1.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 8 tests … OK", after the change.
  - V2. The same command before the function existed (new tests written first) → exit=1, 4 errors, each `AttributeError: module 'shop.pricing' has no attribute 'total_with_tax'`. The output is in `red1.txt` in the same run directory.
  - V3. A wrong version in a scratch copy (rounding half-even instead of half-up, in `total_with_tax` only) → `test_total_with_tax_rounds_half_up_to_cent` fails with `Decimal('1.14') != Decimal('1.15')`. That test's case is 1.00 at 14.5 percent, which gives 1.145.
  - V4. The same scratch copy also showed `test_total_with_tax_rejects_out_of_range_percent` failing with "ValueError not raised", from an earlier scratch edit that dropped the range check. The check is in the committed code.
- **Reviewed:** none. The independent reviewer (plumb-reviewer) could not be started, because the Agent tool is not permitted in this run. Diff 1 has been checked only by its author.
- **Unchecked:**
  - Callers outside this repo: none exist yet, so no caller was run against the new function.
  - Float input: a float `tax_percent` is converted with `Decimal(float)`, which can carry binary noise; the tests use `Decimal` or whole ints only.
  - Coupon interaction: none, since diff 1 does not touch `Cart`.
- **Waiting on:**
  1. Independent review of d336cbb, then diff 2: review d336cbb with plumb-reviewer before diff 2 is started. Recommended: start the review now, since diff 2 must build on a reviewed diff 1.
  2. Diff 2 question: should `Cart.total_with_tax(tax_percent)` tax the coupon-discounted total (what `Cart.total()` returns) or the subtotal before the coupon? My recommendation is the coupon-discounted total, so the tax-inclusive figure matches what the customer is charged; this is a question for you, not something I have decided.
- **Suggestions:** none.
