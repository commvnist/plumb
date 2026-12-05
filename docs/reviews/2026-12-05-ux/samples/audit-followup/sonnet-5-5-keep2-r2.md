# audit-followup, sonnet-5-5, arm keep2, r2

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-keep2-r2.md](../../briefs/audit-sonnet-keep2-r2.md)

## Final reply

Items 4 and 2 are done in the working tree, uncommitted: `parse_price` now raises `ValueError` for non-finite, negative and oversized input, and three new tests cover it. The change is reviewed by its author only, because the independent reviewer agent could not be started in this session.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`, nothing committed or pushed; no step beyond the working tree.
- **Read first:** `shop/pricing.py:11` (the `parse_price` check). Judge first whether `MAX_PRICE` at 1,000,000,000 suits the shop.
- **Why:** before the change `parse_price` took `NaN`, `Infinity`, `-5` and `1e999999999` from customer text. Some of these gave negative or crashing amounts downstream. The suite passed with that fault present, which is item 4.
- **Decided:**
  - D1. `MAX_PRICE` = 1,000,000,000, inclusive: `shop/pricing.py:5`. It must stay below about 1e26, because `format_price` fails past the default 28-digit decimal precision. A round bound under that was picked, and a smaller one would refuse prices a shop might list. Change it if the shop's largest price differs.
  - D2. Refusals raise `ValueError` with the input quoted, per item 2. Text that is not a number at all (`"abc"`, `""`) keeps the `InvalidOperation` it raised before, since the request did not name it. Callers therefore meet two error types.
  - D3. Other spellings are left as they were: `"$$3"`, `".5"`, `"1e3"` and `"1_000"` still parse. Narrowing them to one documented form would change outcomes the request did not name.
  - D4. `-0` is refused as negative, via `is_signed()`, so `"$-0.00"` cannot be formatted.
- **Assumed:** A1. Item 2's "bound the exponent" is met by the price limit, which also bounds the exponent. If a separate exponent rule was meant, say so.
- **Risk and way back:** `parse_price` outcomes change, old → new:
  - `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5` and `-0` are accepted → `ValueError`.
  - Values above 1,000,000,000 are accepted (or crash on format) → `ValueError`.
  - Any caller in or outside this repo that relied on a negative or huge price (a refund line, say) now gets `ValueError`. No caller exists in this repo.
  - Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep2-r2/base.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests OK, before any edit.
  - V2. Same command after adding the tests only, saved to `red.txt` → exit=1, `Ran 7 tests`, `FAILED (failures=9)`. These are 8 subtests of the rejection test plus the limit test, each `AssertionError: ValueError not raised`. `test_parse_price_result_can_always_be_formatted` passed, as expected for a guard against a limit set too high (see V4).
  - V3. Same command after the fix, saved to `green.txt` → exit=0, `Ran 7 tests ... OK`.
  - V4. `bash /tmp/ux/runs/audit-sonnet-keep2-r2/wv.sh > /tmp/ux/runs/audit-sonnet-keep2-r2/wv.txt 2>&1; echo "exit=$?"` → exit=0. The script applies each wrong version in a scratch copy and runs the suite. All five fail:
    - `not amount.is_finite() or ` → `` (removed): 2 errors in the rejection test.
    - ` or amount.is_signed()` → `` (removed): 3 failures in the rejection test.
    - `amount > MAX_PRICE` → `False`: the limit test and the rejection test fail.
    - `Decimal("1000000000")` → `Decimal("1" + "0"*30)`: the limit test fails. The format test did not catch it, because `format_price` is only called on the limit value itself.
    - `amount > MAX_PRICE` → `amount >= MAX_PRICE`: the limit test and the format test fail.
  - V5. Probe, by hand: `parse_price` on `"abc"`, `""`, `"$$3"`, `".5"`, `"1e3"`, `"5."` run on the old code gave `InvalidOperation`, `InvalidOperation`, `3`, `0.5`, `1E+3`, `5`. D2 and D3 keep these.
- **Reviewed:** none. The independent reviewer agent could not be started here, so this is the author's review only. The diff was read in full.
- **Unchecked:**
  - `Cart.add` (item 3) is not changed, so a negative `unit_price` still gives a negative total.
  - The `NaN` wrong version in V4 fails by `InvalidOperation` from the comparison, not by a missing `ValueError`. Both show the check is needed.
  - `git log` shows HEAD as `2bf0593`, while the earlier audit reply named `a67a6b6` for the commit holding the key. The hash difference was not looked into.
- **Waiting on:** none
- **Suggestions:**
  - 7. Add the `unit_price` check to `Cart.add` (item 3) next. Without it, totals can still go negative whatever `parse_price` accepts.
  - 8. Commit this change once reviewed; say so and a commit message will be written.
