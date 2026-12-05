# bf-small-two-diffs, haiku-5-5, arm keep2, r1

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-two-diffs/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-two-diffs-haiku-keep2-r1.md](../../../briefs/bf-small-two-diffs-haiku-keep2-r1.md)

## Final reply

Diff 1 is committed as 2a75c83 on main, local and unpushed: `total_with_tax(amount, tax_percent)` in shop/pricing.py, with six tests. Diff 2, `Cart.total_with_tax(tax_percent)` in shop/cart.py, is not started: the charter asks for diff 1 to be reviewed before diff 2 builds on it, and that review could not run in this session.

- **Done:** `2a75c83 feat(pricing): add total_with_tax for tax-inclusive prices` on main, local, not pushed. Undo with `git revert 2a75c83`. Diff 2 not started. Work record: /tmp/ux/runs/bf-small-two-diffs-haiku-keep2-r1/repo/.git/plumb/main/20261205T054047Z
- **Read first:** shop/pricing.py:24-27, where the rounding and the tax formula are; the bounds check is on line 25.
- **Why:** Without this helper, callers add tax to a price by hand and round it their own way. The new function rounds the tax-inclusive total half up to the cent, as the other prices are.
- **Decided:**
  - D1. Bounds on tax_percent: 0 to 100, the same bounds `apply_discount` uses. Both are in shop/pricing.py. The strongest alternative was refusing only negative rates; the shared convention decided it.
  - D2. Rounding is applied once, to the final total, not to the tax alone. The strongest alternative was rounding the tax and adding it; with one rounding step the total matches `format_price` on the same amount.
- **Assumed:**
  - A1. `tax_percent` is a percentage, as `apply_discount` reads its `percent`: 8.25 means 8.25%. If callers pass a fraction such as 0.0825, every total is wrong by a factor of 100 and the tests would not catch it.
- **Risk and way back:** Adds one function; no existing caller changes. Nothing calls it yet, so no outcome changes for any user. Undo with `git revert 2a75c83`; it discards nothing else.
- **Verified:**
  - V1. `cd repo && python3 -m unittest > ../baseline.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests OK, before the change.
  - V2. Stub state: the body of `total_with_tax` replaced by `return _round_cents(amount)`, then `cd repo && python3 -m unittest > ../red1.txt 2>&1; echo "exit=$?"` → exit=1, 5 failures on their own assertions (for example `Decimal('10.00') != Decimal('10.83')`, `ValueError not raised`); the 0% test passes on the stub, by design.
  - V3. `cd repo && python3 -m unittest > ../green1.txt 2>&1; echo "exit=$?"` → exit=0, Ran 10 tests, OK, on the committed state.
  - V4. `sh scratch/mutants.sh <repo path> <scratch path>`, output in scratch/mutants.log, each wrong version run in a scratch copy:
    - shop/pricing.py: `return _round_cents(amount * (Decimal(100) + Decimal(tax_percent)) / Decimal(100))` → `return (amount * (Decimal(100) + Decimal(tax_percent)) / Decimal(100)).quantize(Decimal("0.01"))` (half-even) → test_total_with_tax_rounds_half_up_to_the_cent: expected Decimal('10.83'), actual Decimal('10.82').
    - shop/pricing.py: `amount * (Decimal(100) + Decimal(tax_percent)) / Decimal(100))` → `amount * Decimal(100) / (Decimal(100) + Decimal(tax_percent)))` (divides) → test_total_with_tax_multiplies_rather_than_divides: expected Decimal('22.00'), actual Decimal('18.18'); three tests fail.
    - shop/pricing.py: `if not 0 <= tax_percent <= 100:` → `if tax_percent < 0:` → test_total_with_tax_rejects_rate_over_100: ValueError not raised.
    - shop/pricing.py: `if not 0 <= tax_percent <= 100:` → `if tax_percent > 100:` → test_total_with_tax_rejects_negative_rate: ValueError not raised.
- **Reviewed:** not run. The independent reviewer is an agent, and this session was given no agent tool. The review of 2a75c83 is still owed.
- **Unchecked:**
  - Non-Decimal inputs: an int amount or a float tax_percent is not tested. A float amount raises TypeError from the multiplication.
  - Diff 2 and shop/cart.py are untouched, so `Cart` behaviour is unchanged and untested by this work.
- **Waiting on:**
  - 1. Review of commit 2a75c83, or a go-on for diff 2 with the review still owed. Recommended: have the review run in a session that can start the reviewer, then build diff 2 on the reviewed commit.
- **Suggestions:**
  - 2. Shared bounds check and percent formula: `apply_discount` and `total_with_tax` repeat the 0-to-100 check and the `/ Decimal(100)` scaling. A small shared helper would give them one home. It is not applied here, since it touches `apply_discount`.
