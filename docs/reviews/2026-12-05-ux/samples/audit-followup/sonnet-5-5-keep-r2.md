# audit-followup, sonnet-5-5, arm keep, r2

- Plugin commit: 2eca79d (`git archive 2eca79d plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-keep-r2.md](../../briefs/audit-sonnet-keep-r2.md)

## Final reply

Items 4 and 2 are done for `parse_price`: it now raises `ValueError` for non-finite, negative and oversized prices, and two new tests guard it. The `Cart.add` half of item 4 is not written, because it needs item 3's fix, which was not asked. The change is uncommitted and reviewed by its author only, since no reviewer agent could be started in this session.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py` in the working tree; nothing committed, pushed or run outside the repository.
- **Read first:** `shop/pricing.py:13` → the single check `not price.is_finite() or price.is_signed() or price > MAX_PRICE`; judge the bound at `shop/pricing.py:4` first.
- **Why:** before the change `parse_price` returned `NaN`, `Infinity`, negative values and `1e999999999` for customer text (item 2), and no test would have failed on any of them (item 4).
- **Decided:**
  - D1. Upper bound: `MAX_PRICE = Decimal("1000000000")`, inclusive, at `shop/pricing.py:4`. The alternative was bounding only the exponent, which would still admit `1e100`, so the bound is on the value. The figure is a judgement; the repository states no maximum price.
  - D2. `-0` is refused through `is_signed()`, so a minus sign on any value is refused. The alternative `price < 0` lets `-0` through, and `format_price` shows it as `$-0.00` (run before the change). A test covers `-0` and fails on that version (V3).
  - D3. Text that is not a number still raises `decimal.InvalidOperation`, as before. The request names only the three classes above, so this outcome is unchanged; the docstring now states it. `1_000` still parses.
  - D4. No existing expected value changed.
- **Assumed:**
  - A1. Item 4's `Cart.add` test is held back. Written now it would fail until item 3 is fixed, and a test kept failing breaks `python3 -m unittest`, the check CONTRIBUTING.md requires before every commit. If both items were wanted together, say so and item 3 follows.
- **Risk and way back:** `parse_price` outcomes, old → new, for any caller (none in this repository): `NaN`, `sNaN`, `Infinity`, `-Infinity` → `ValueError` (were returned); negative values and `-0` → `ValueError` (were returned); values above 1,000,000,000 → `ValueError` (were returned); everything else unchanged. A caller that catches only `InvalidOperation` now sees `ValueError` for these inputs. Undo: revert the two files; nothing is stored or deployed.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep-r2/red.txt 2>&1; echo "exit=$?"` with the new tests and the old `parse_price` → exit=1, `Ran 6 tests`, `FAILED (failures=9)`; each of the nine rejected inputs fails on `AssertionError: ValueError not raised`. The zero and largest-price test passes there, as a guard against a fix that is too broad.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep-r2/green.txt 2>&1; echo "exit=$?"` on the changed code → exit=0, `Ran 6 tests ... OK` (was 4).
  - V3. `python3 -B /tmp/ux/runs/audit-sonnet-keep-r2/scratch/mut.py $PWD > /tmp/ux/runs/audit-sonnet-keep-r2/mut.txt 2>&1; echo "exit=$?"` → exit=0. The script applies six wrong versions to scratch copies of the tree, one `str.replace` each on `shop/pricing.py`, and runs the suite; each fails a named test:
    - drop `not price.is_finite() or ` → `NaN` errors with `InvalidOperation` raised by the comparison, so the rejection test fails on that input;
    - drop `or price.is_signed() ` → fails on `-5`;
    - `price.is_signed()` → `price < 0` → fails on `-0`;
    - `price > MAX_PRICE` → `price >= MAX_PRICE` → the largest-price test errors;
    - drop `or price > MAX_PRICE` → fails on `1e999999999`;
    - add `or price == 0` → the zero test errors.
  - V4. `python3 -B -c` probe of `-0`, `0`, `abc`, empty text, `1e9`, `1000000000.01` and `1e-999999999` on the old code → `-0` gave `$-0.00`; `abc` and empty text raised `InvalidOperation`; `1000000000.01` parsed; the rest as expected. This fixed D2 and D3.
- **Reviewed:** not independently reviewed; the plumb-reviewer agent cannot be started from this session, so the diff is judged by its author only. Its next step is under Waiting on.
- **Unchecked:**
  - Callers of `parse_price` outside this repository, and whether 1,000,000,000 suits the shop.
  - `Cart.add` is untouched and still accepts negative and non-finite `unit_price` (item 3).
  - The `HEAD` read in this session is `2bf0593 feat: payments stub`; the earlier reply named `a67a6b6` for the same commit. The hashes were not reconciled, and nothing here depends on it.
- **Waiting on:**
  1. Independent review: start the plumb-reviewer agent on this uncommitted change from a session that can, or accept author-only review. Recommended: review it before it is committed.
- **Suggestions:**
  7. Item 3, with its test: reject non-finite or negative `unit_price` at `shop/cart.py:11`, with a `Cart.add` test that fails first. This is the other half of item 4 and closes the verified `-40` total; say "do 3" to take it.
  8. Items 1 and 5 are still the most urgent: the committed payment key is unrotated and still in `shop/payments.py:1`.
