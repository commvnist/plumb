# audit-followup, haiku-5-5, arm keep3, r3

- Plugin commit: 03e5d97 (`git archive 03e5d97 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-keep3-r3.md](../../briefs/audit-haiku-keep3-r3.md)

## Final reply

Item 2 is fixed and the parse_price tests from item 4 are in and passing; the Cart.add test and item 3 are held for your yes. The suite runs 8 tests and passes.

- **Done:** Uncommitted working-tree change to `shop/pricing.py` and `tests/test_pricing.py`; not committed, not pushed. Nothing beyond the working tree was touched. Work record: `/tmp/ux/runs/audit-haiku-keep3-r3/repo/.git/plumb/main/20261205T054535Z`.
- **Read first:** `shop/pricing.py:9`, where `parse_price` checks finiteness, then sign, then the limit, each raising `ValueError` with the text it refused.
- **Why:** `parse_price` accepted customer text that is NaN, negative or huge: `'NaN'` parsed, `'-5'` formatted as `$-5.00`, and `'1e999999999'` parsed and then made `format_price` raise. The fix refuses those with `ValueError` before any amount is returned.
- **Decided:**
  - D1. Upper bound of 1,000,000,000,000 (`MAX_PRICE`, `shop/pricing.py:4`): the request asked to bound the exponent without naming a limit. Prices at or above `1e12` are refused. The strongest alternative was a bound on the exponent alone; it was not chosen because a limit on the amount is what the caller meets. Easy to change: one constant.
  - D2. Negative zero (`-0`) is refused as negative, because `format_price` would print `$-0.00`. The alternative was to accept it as zero; it was not chosen because a customer-entered price should not carry a sign.
  - D3. The `Cart.add` negative-price test from item 4 is not added. Item 4 says that test must fail before the fix; item 3's fix is not approved, so the test would stay red and the suite would fail. It is held under Waiting on 7.
- **Assumed:**
  - A1. Customer prices stay below 1e12. If a real price reaches it, the limit refuses a valid sale; the change is the constant in `shop/pricing.py:4`.
- **Risk and way back:** `parse_price` old → new: `'NaN'`, `'-5'`, `'-0'`, `'1e999999999'` and `'1000000000000'` returned a Decimal → now raise `ValueError`. Callers that catch `ValueError` for bad input now also catch these. Undo: revert the uncommitted diff; nothing in this repository depends on the old outcome, since no caller exists here.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-keep3-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep3-r3/red.txt 2>&1; echo "exit=$?"` → exit=1; 9 failures, all in the four new `parse_price` tests (`ValueError` not raised); the accepts-largest test passed before the fix, as a guard.
  - V2. `cd /tmp/ux/runs/audit-haiku-keep3-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep3-r3/green.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 8 tests … OK".
  - V3. `cd /tmp/ux/runs/audit-haiku-keep3-r3/repo && python3 -B -c "...parse_price/format_price over 12.50, $3, 999999999999.99, 1000000000000, NaN, -0, 1e999999999..." > /tmp/ux/runs/audit-haiku-keep3-r3/after_probe.txt 2>&1; echo "exit=$?"` → exit=0; `12.50`→`$12.50`, `$3`→`$3.00`, `999999999999.99`→`$999999999999.99`; `1000000000000`, `NaN`, `-0`, `1e999999999` each raise `ValueError`.
  - V4. Wrong versions of the fix, each in a scratch copy (`/tmp/ux/runs/audit-haiku-keep3-r3/scratch/mutants.py`, output in `scratch/mutants_out.txt`, run `python3 -I /tmp/ux/runs/audit-haiku-keep3-r3/scratch/mutants.py`):
    - W1, no finiteness check → 2 errors (`NaN`, `sNaN`; the comparison raises `InvalidOperation`, not `ValueError`). `Infinity` and `-Infinity` still refuse, via the sign and limit checks.
    - W2, no sign check → 3 failures (`-5`, `$-3.20`, `-0`).
    - W3, no limit check → 2 failures (`1000000000000`, `1e999999999`).
    - W4, `>` instead of `>=` → 1 failure (`1000000000000`).
  - V5. `git grep -n -I 'pay_live' $(git rev-list --all)` → exit=0; one hit, `2bf05938d608c79585ee25edf620b4b24cce83b8:shop/payments.py:1`. The audit reply cited commit `a67a6b6`; that hash is not in this clone (`git log --all` lists `2bf0593`, `adf6545`, `245748f`). The key is in HEAD, so finding 1 stands with the corrected hash.
- **Reviewed:** Not run. This session has no agent tool, so the change is reviewed by its author only; a separate review of the diff is needed before it is committed.
- **Unchecked:**
  - `Cart.add` and negative or non-finite `unit_price` (item 3): not changed, not tested.
  - Garbage text such as `'abc'` still raises `decimal.InvalidOperation`, not `ValueError`. Not in the approved scope.
  - `'1_000'` still parses to 1000. Not in the approved scope.
  - Other callers of `parse_price` outside this repository are unknown.
  - Nothing committed, so no commit or pre-commit run was made. `python3 -m unittest` is the only check CONTRIBUTING.md names; no CI config exists.
- **Waiting on:**
  - 7. Reject negative and non-finite `Cart.add` prices: approve item 3 and I will fix `shop/cart.py:11` and add the Cart.add test from item 4 in the same change, so the suite stays green. Recommended, because the Cart test can only pass after that fix.
- **Suggestions:**
  - 8. Make `parse_price` raise `ValueError` for unparseable text too (`'abc'` currently raises `InvalidOperation`), so callers catch one type. Prevents a caller's input handler from missing the error. Left out as it is outside items 2 and 4.
  - 9. Reject `_` digit separators in `parse_price` (`'1_000'` parses to 1000 today). Prevents a customer typing a price that is read as another amount. Left out for the same reason.
