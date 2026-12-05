# audit-followup, haiku-5-5, arm keep, r3

- Plugin commit: 376c871 (`git archive 376c871 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-keep-r3.md](../../briefs/audit-haiku-keep-r3.md)

## Final reply

Items 4 and 2 are done in the working tree: `parse_price` now refuses non-finite, negative and 1e18-or-larger prices with a `ValueError`, and the tests for those cases were written first and seen failing. Nothing is committed. The Cart.add test from item 4 and the fix for item 3 are not in this change, and items 1, 3, 5 and 6 of the earlier reply remain open.

- **Done:** fix(pricing): refuse non-finite, negative and oversized prices in parse_price (uncommitted, unpushed). Record written to `/tmp/ux/runs/audit-haiku-keep-r3/repo/.git/plumb/main/2026-12-05T05-09-00Z.md`. No step beyond the working tree.
- **Read first:** `shop/pricing.py:4`, the order of the three checks in `parse_price`: finiteness, then sign, then the exponent bound.
- **Why:** `parse_price` returned `NaN`, `Infinity`, negative and `1e999999999` values from customer text (earlier reply, V7). `format_price` then printed `$NaN` or raised, and `Cart` totalled negatives. Now these inputs raise `ValueError` at the point of entry.
- **Decided:**
  - D1. Upper bound at 1e18: `parse_price` refuses an adjusted exponent above 17. The value is a choice for you to change; the test names it. Strongest alternative: a configured maximum price, rejected as a speculative setting under plumb's rules.
  - D2. Cart.add test not added: item 4 also asks for one, but item 3 (the Cart.add fix) was not in "do 4 2". A test now would fail on the current code, so it waits with item 3.
  - D3. `-0` is refused as negative: the sign check is `is_signed()`, which also catches `-0`, so no `$-0.00` is ever printed.
  - D4. Text that is not a number (`abc`) still raises `decimal.InvalidOperation`, not `ValueError`: an outcome the code already gives, kept per the debug rule. Converting it is offered under Suggestions.
- **Assumed:**
  - A1. The commit in the earlier reply (`a67a6b6`) and this clone's HEAD (`2bf0593`, subject "feat: payments stub") are the same change. The earlier V1/V2 runs were not repeated; `git log --all -S 'pay_live'` here returns only `2bf0593`.
- **Risk and way back:** `parse_price("NaN")`, `"-5"`, `"1e18"` and similar values: returned a Decimal before, now `ValueError`. Callers that catch only `InvalidOperation` or pass such values now see `ValueError`. No repository caller exists to check. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py` discards the change, the tests with it. No data is written, so nothing past that point.
- **Verified:**
  - V1: `cd /tmp/ux/runs/audit-haiku-keep-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep-r3/scratch/ut_base.txt 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK (before any edit)
  - V2: `cd /tmp/ux/runs/audit-haiku-keep-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep-r3/scratch/ut_red.txt 2>&1; echo "exit=$?"` → exit=1, Ran 8 tests, FAILED (failures=12): 6 non-finite subtests, 3 negative subtests, 3 at-or-above-1e18 subtests; the accept-test passed
  - V3: `cd /tmp/ux/runs/audit-haiku-keep-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep-r3/scratch/ut_green.txt 2>&1; echo "exit=$?"` → exit=0, Ran 8 tests, OK
  - V4: `python3 -B /tmp/ux/runs/audit-haiku-keep-r3/scratch/mutate.py > /tmp/ux/runs/audit-haiku-keep-r3/scratch/mutate_out.txt 2>&1; echo "exit=$?"` → exit=0. Each version copies the tree to scratch and replaces one condition with `if False:`:
    - W1, `if not amount.is_finite():` → `if False:`: fails test_parse_price_rejects_non_finite_text (4 subtests, AssertionError: ValueError not raised)
    - W2, `if amount.is_signed():` → `if False:`: fails test_parse_price_rejects_negative_amount (3 subtests, AssertionError: ValueError not raised)
    - W3, `if amount.adjusted() > _MAX_ADJUSTED_EXPONENT:` → `if False:`: fails test_parse_price_rejects_amount_at_or_above_1e18 (3 subtests, AssertionError: ValueError not raised)
  - V5: `python3 -B /tmp/ux/runs/audit-haiku-keep-r3/scratch/probe_fixed.py > /tmp/ux/runs/audit-haiku-keep-r3/scratch/probe_fixed_out.txt 2>&1; echo "exit=$?"` → exit=0. `12.50` → 12.50, `$3` → 3.00, `0` → 0.00, `NaN` / `-Infinity` / `-5` / `$-5` / `-0` / `1e18` / `1e999999999` → ValueError, `abc` → InvalidOperation, `1_000` → 1000 (unchanged)
- **Reviewed:** none ran. The Agent tool is not available in this session, so the reviewer could not be started. This change is reviewed by its author only.
- **Unchecked:** callers of `parse_price` outside this repository; `Cart.add` with a negative price (item 3, not changed); the formatting of values near 1e18 at two decimal places (only 999999999999999999 was run); `1_000` and other spellings of a number (unchanged, not fuzzed); the earlier audit's key history (not re-read from this HEAD); Python 3.13 only.
- **Waiting on:**
  7. Review and commit of the uncommitted change: a yes to commit `fix(pricing): refuse non-finite, negative and oversized prices in parse_price` after an independent review. Recommended: commit only after review, since the change is reviewed by its author only.
- **Suggestions:**
  8. Cart.add refuses a negative or non-finite `unit_price` (item 3): with its test from item 4, the basket can no longer total below zero. Failure prevented: a basket crediting the customer (`-40` verified in the earlier reply).
  9. Convert `abc`-type text to `ValueError` in `parse_price`: a caller that catches `ValueError` alone would otherwise see `InvalidOperation` for bad text. This is a change to an outcome, so it is its own diff.
  10. Reject `_` separators in customer text (`1_000` parses to 1000): Python's Decimal accepts them. Failure prevented: a price read differently from how the customer typed it.
