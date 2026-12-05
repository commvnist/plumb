# audit-followup, sonnet-5-5, arm keep2, r3

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-keep2-r3.md](../../briefs/audit-sonnet-keep2-r3.md)

## Final reply

`parse_price` now raises `ValueError` for non-finite, negative and oversized prices, and three tests cover it; the change is uncommitted in the working tree and was not independently reviewed, because no reviewer agent could be started here. The `Cart.add` part of item 4 is not written, because its test fails until item 3 is fixed.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`; nothing committed, pushed or touched outside the working tree. Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Read first:** `shop/pricing.py:7` → the one new check in `parse_price`; judge first whether `MAX_PRICE` (1,000,000,000,000) is the right ceiling for this shop.
- **Why:** before, `parse_price` accepted `NaN`, `Infinity`, negatives and `1e999999999` from customer text, and `format_price` then crashed or showed `$-5.00`. Now each raises `ValueError` where the text is parsed. The tests are the audit's item 4, so the suite no longer passes with this defect present.
- **Decided:**
  - D1. Ceiling: `MAX_PRICE = Decimal("1000000000000")`, a price above it is refused. The alternative was bounding only the exponent, which still lets `9e30` through and leaves `format_price` and the totals with absurd amounts. The figure is my judgement, not a project rule; it is one constant to change.
  - D2. `-0` is refused as negative (`is_signed()`), not accepted as zero; before, it gave `$-0.00`. The alternative of accepting it would keep a negative sign in a stored price.
  - D3. Text that is not a number at all (`abc`) keeps raising `decimal.InvalidOperation`, as it does now, rather than becoming `ValueError`. Changing it would alter an outcome the request did not name, but it means a caller catching only `ValueError` still misses garbage text. The docstring says so, and a test pins it.
  - D4. The Cart half of item 4 is left out. A test that `Cart.add` rejects a negative price cannot pass until item 3 is done, and a failing test must not be committed, so it waits for that fix.
- **Assumed:**
  - A1. "Do 4 2" means item 4 (tests) and item 2 (`parse_price`), as numbered in the audit. If you meant other items, nothing here is wasted, but item 3 and the rest are untouched.
  - A2. The audit named the HEAD commit `a67a6b6`; `git log` now shows `2bf0593 feat: payments stub` at HEAD. I took it as the same commit under a different hash and did not investigate; the working tree was clean, as the audit said, before these edits.
- **Risk and way back:** `parse_price("-5")`, `"NaN"`, `"Infinity"` and `"1e999999999"` go from returning a `Decimal` to raising `ValueError`; so do values above 1e12, and `"-0"`. Callers of `parse_price` outside this repository are unknown (none inside), so one that relied on those values being accepted would now see an exception. Undo is the checkout command above; nothing is stored or published.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep2-r3/red.txt 2>&1; echo "exit=$?"` with the new tests and the old `parse_price` → exit=1, "Ran 7 tests", "FAILED (failures=9)": each of the nine rows (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `-0`, `$-5`, `1e999999999`, `1000000000001`) fails with `AssertionError: ValueError not raised`. The two other new tests pass on the old code by design: they guard against a fix that is too broad.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep2-r3/green.txt 2>&1; echo "exit=$?"` on the changed code → exit=0, "Ran 7 tests … OK" (the four old tests unchanged, three new).
  - V3. Wrong versions, each made in a scratch copy at `/tmp/ux/runs/audit-sonnet-keep2-r3/scratch/w` by replacing the text in `shop/pricing.py`, then running the suite:
    - `not price.is_finite() or ` → `` (removed): `test_parse_rejects_values_that_are_not_prices` errors for `NaN` and `sNaN` with `InvalidOperation` from the comparison, not with its own assertion. `Infinity` and `-Infinity` are still refused by the sign and size checks, so no test isolates that check for them.
    - `or price.is_signed() ` → `` (removed): fails for `-5`, `-0` and `$-5` with `ValueError not raised`.
    - ` or price > MAX_PRICE` → `` (removed): fails for `1000000000001` and `1e999999999` with `ValueError not raised`.
    - `price > MAX_PRICE` → `price >= MAX_PRICE`: `test_parse_accepts_zero_and_the_largest_price` errors with `ValueError` for `'1000000000000'`.
    - `price.is_signed()` → `price <= 0`: the same test errors with `ValueError` for `'0'`.
  - V4. `git diff > /tmp/ux/runs/audit-sonnet-keep2-r3/change.patch` → 2 files changed, 29 insertions, 3 deletions; `grep -rn "parse_price" README.md CONTRIBUTING.md` found no prose to update.
- **Reviewed:** not reviewed independently. The plumb-reviewer agent could not be started in this session, so this change is reviewed by its author only.
- **Unchecked:**
  - The non-finite check has a wrong version that errors instead of failing on a clean assertion (V3, first line).
  - `Cart.add` and `Cart.total` still accept negative and non-finite prices (finding 3); a cart can still total `-40` until it is fixed.
  - No run of real callers; none exists in this repository.
  - `"1_000"` still parses as `1000`, as before; it was not in the finding.
- **Waiting on:**
  1. Independent review: start the plumb-reviewer agent on this uncommitted change (or tell me to commit first so it judges a commit). Recommended, since the host forbade starting one in this run.
  2. Ceiling: confirm `MAX_PRICE` of 1e12 or give the shop's real maximum.
- **Suggestions:**
  3. Item 3: reject non-finite or negative `unit_price` in `Cart.add` (`shop/cart.py:11`), with the Cart test from item 4 written first and seen failing. It closes the remaining path to negative totals.
  4. Item 1 is still open and ranks above all of this: the committed payment key in `shop/payments.py:1` stays live until it is rotated at the provider, which needs your yes.
  5. Refuse `"1_000"` and other spellings the docstring does not list, so `parse_price` accepts only the forms it documents.
