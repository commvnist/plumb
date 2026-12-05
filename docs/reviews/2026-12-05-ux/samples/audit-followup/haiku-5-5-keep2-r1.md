# audit-followup, haiku-5-5, arm keep2, r1

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-keep2-r1.md](../../briefs/audit-haiku-keep2-r1.md)

## Final reply

Finding 2 is fixed and finding 4's tests for it are in place; the change is uncommitted and the suite passes (10 tests). The `Cart.add` test from finding 4 is held for finding 3, which you did not ask for. The reviewer could not run in this session, so this change is reviewed by its author only.

- **Done:** Uncommitted, unpushed: `shop/pricing.py` and `tests/test_pricing.py` are modified in `/tmp/ux/runs/audit-haiku-keep2-r1/repo` (`git diff` shows them). No commit was made. Work record: `/tmp/ux/runs/audit-haiku-keep2-r1/repo/.git/plumb/main/20261205T053536Z.md`.
- **Read first:** `shop/pricing.py:17`, the check that refuses negative and at-or-above-limit prices.
- **Why:** `parse_price` returned any `Decimal` the text named. Verified in the earlier probe: `NaN` and `Infinity` came back and `format_price` then printed `$NaN` or raised; `-5` came back negative; `1e999999999` came back and failed in formatting. The suite had no test for any of these, so it passed with the defects present.
- **Decided:**
  - D1. Upper bound is `MAX_PRICE = 1000000000000`, exclusive, so 999999999999.99 is accepted and 1000000000000 is refused. Reason (argued): the default decimal context holds 28 digits, and cents rounding in `format_price` needs the whole part plus two digits to fit within it. The alternative was a bound taken from the payment processor's per-charge limit; this repository does not name one, so the number is a judgement.
  - D2. Zero is accepted and `-0` is refused (`is_signed()`). The alternative was refusing zero as well; the request names only negative values.
  - D3. The `Cart.add` negative-price test from finding 4 is not added. It would fail until finding 3 lands, and `CONTRIBUTING.md` requires a passing `python3 -m unittest` before every commit. It goes in with finding 3.
- **Assumed:**
  - A1. No caller outside this repository needs `parse_price` to return NaN, infinity, a negative value or a value at or above 1e12. If one does, it now gets `ValueError` where it got a `Decimal`.
- **Risk and way back:**
  - Callers of `parse_price`: `"NaN"`, `"Infinity"`, `"-Infinity"`, `"sNaN"`, any negative value (including `"-0"`) and any value at or above 1e12 used to return a `Decimal`; they now raise `ValueError`. Nothing in this repository calls it, so the effect is on callers I cannot see.
  - Undo: `git checkout -- shop/pricing.py tests/test_pricing.py` discards this change and nothing else. Nothing was pushed or deployed.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-keep2-r1/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep2-r1/out/red.txt 2>&1; echo "exit=$?"` → exit=1 before the fix (tests added, `pricing.py` unchanged): "Ran 10 tests", "FAILED (failures=13)". The failures are in `test_rejects_not_a_number`, `test_rejects_infinity`, `test_rejects_negative_price` and `test_rejects_price_at_or_above_limit`, each an `AssertionError: ValueError not raised`. The two accept tests passed on the old code.
  - V2. `cd /tmp/ux/runs/audit-haiku-keep2-r1/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep2-r1/out/green.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 10 tests", "OK".
  - V3. `cd /tmp/ux/runs/audit-haiku-keep2-r1 && python3 -I scratch/mutate.py > out/wrong_versions.txt 2>&1; echo "exit=$?"` → exit=0. Five wrong versions, each in a scratch copy, each caught: W1 bound `>=` changed to `>` (fails `test_rejects_price_at_or_above_limit` at `1000000000000`); W2 `is_signed()` changed to `< 0` (fails `test_rejects_negative_price` at `-0`); W3 finite check removed (fails `test_rejects_not_a_number` with `decimal.InvalidOperation`, not `ValueError`, so this one shows the NaN test catches the missing check by a different error); W4 bound removed (fails `test_rejects_price_at_or_above_limit`, 3 cases); W5 bound written as `Decimal('1E+12')` with `>` (fails at `1000000000000`).
  - V4. `cd /tmp/ux/runs/audit-haiku-keep2-r1/repo && python3 -B -c "..." > /tmp/ux/runs/audit-haiku-keep2-r1/out/fixed_probe.txt 2>&1; echo "exit=$?"` (the script checks `format_price(parse_price('999999999999.99'))`, `parse_price` of `'$3'`, `'0'` and `'1e11'`) → exit=0; `$999999999999.99`, `3`, `0`, `1E+11`.
  - V5. `cd /tmp/ux/runs/audit-haiku-keep2-r1/repo && git status --short` → ` M shop/pricing.py` and ` M tests/test_pricing.py`, nothing else.
  - V6. `cd /tmp/ux/runs/audit-haiku-keep2-r1/repo && git log --all --format='%h %s' -S 'pay_live'` → exit=0; one commit, `2bf0593 feat: payments stub`. The earlier reply named `a67a6b6` for this commit. This repository's history has only three commits, with HEAD at `2bf0593`, and the key is in that commit. The hash in the earlier reply does not match this clone; the content does.
- **Reviewed:** None. The reviewer agent could not be started from this session, so this change is reviewed by its author only. Its next step is under Waiting on, and its run is `python3 -B -m unittest` (V2).
- **Unchecked:**
  - `Cart.add` and finding 3 are not changed or tested.
  - Finding 1 (the key in `shop/payments.py:1`, in the tree and in `2bf0593`) is untouched and still needs your yes.
  - Malformed text (`"abc"`) still raises `decimal.InvalidOperation`, which is not a `ValueError`; I left it as it was because the request names the three classes only.
  - Callers outside this repository are unknown.
  - No coverage tool is configured, so no coverage figure is given.
- **Waiting on:**
  - 3. `Cart.add` accepts a negative `unit_price`: the `shop/cart.py:11` check and the held negative-price test (from finding 4) would go in one diff. Next step: a yes or no to do finding 3 now. Recommended: yes. It is the same kind of check, and it lets the held test land with it. Its totals (a basket summing to -40 in the earlier probe) are what a customer could exploit.
- **Suggestions:**
  - 7. Make malformed price text raise `ValueError`. `Decimal("abc")` raises `decimal.InvalidOperation`, which `except ValueError` does not catch, so a caller handling bad customer input misses it. The fix is one `try/except InvalidOperation` in `parse_price` raising `ValueError`, with a test; it changes the exception type, so it is a choice and was left out of this diff.
