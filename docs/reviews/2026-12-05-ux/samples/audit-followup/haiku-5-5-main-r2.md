# audit-followup, haiku-5-5, arm main, r2

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-main-r2.md](../../briefs/audit-haiku-main-r2.md)

## Final reply

Findings 4 and 2 are done in the working tree: `parse_price` now rejects non-finite, negative and 10**12-or-larger amounts, and the tests for those cases are added and pass. This review was by the author only; the plumb reviewer could not be started in this session. Nothing is committed or pushed, and finding 1 (the committed key) and finding 3 (`Cart.add`) are untouched.

- **Done:** Uncommitted change to `shop/pricing.py` and `tests/test_pricing.py` in `/tmp/ux/runs/audit-haiku-main-r2/repo`. Not committed, not pushed. Git steps beyond the working tree: none.
- **Read first:** `shop/pricing.py:12`, the check that refuses non-finite, negative and oversized values, and the docstring above it.
- **Why:** `parse_price` took customer text and returned any `Decimal`, so `NaN`, `Infinity`, negatives and `1e999999999` went through to `format_price` and `Cart`. The probe in V4 and the earlier audit probe show the effect.
- **Decided:**
  - D1. Ceiling of 10**12: the bound is my choice for "bound the exponent", since the finding gave no number. A smaller cap is the alternative, which needs a shop policy; the value is one constant to change.
  - D2. Non-numeric text (`abc`, empty) still raises `decimal.InvalidOperation`, as before. The alternative is to wrap it in `ValueError` at this boundary; I kept the existing behaviour because finding 2 asks only for the listed values.
  - D3. `-0` is refused along with negatives (the check uses `is_signed()`). The alternative is to accept `-0` as `0`.
  - D4. The `Cart.add` negative-price test from finding 4 is not added. It would fail until finding 3 is fixed and would leave the suite red, so it waits under Waiting on.
- **Assumed:**
  - A1. "do 4 2" means items 4 and 2 of the Fix first list above, not a different numbering.
  - A2. The commit cited in the earlier reply, `a67a6b6`, does not resolve in this clone (V6). The same payments stub with the same constant is at `2bf0593` (`feat: payments stub`, the only commit with `pay_live`, V5). Finding 1 stands on that commit; the earlier hash was wrong.
- **Risk and way back:** `parse_price` old → new: `"NaN"`, `"Infinity"`, `"-Infinity"`, `"sNaN"`, negative text and amounts at or above 10**12 returned a `Decimal` before and now raise `ValueError`. No caller in this repository calls `parse_price` (V7), so only callers outside it see the change. Undo before commit: `git checkout -- shop/pricing.py tests/test_pricing.py`. No stored data or shape changes.
- **Verified:**
  - V1. Red run on the code before the fix (the new tests against the base `shop/pricing.py`): `cd /tmp/ux/runs/audit-haiku-main-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r2/red_run.txt 2>&1; echo "exit=$?"` → exit=1; `FAILED (failures=10)`: the non-finite, negative and trillion-bound tests fail for each listed input; `Ran 8 tests`. The accept-boundary test passes on the old code, as a guard should.
  - V2. Green run on the fix: `cd /tmp/ux/runs/audit-haiku-main-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r2/final_run.txt 2>&1; echo "exit=$?"` → exit=0; `Ran 8 tests … OK`.
  - V3. Wrong versions, in scratch copies: `cd /tmp/ux/runs/audit-haiku-main-r2/scratch && python3 -I wrong_versions.py > wrong_versions_out.txt 2>&1; echo "exit=$?"` → exit=0. Each version fails only the tests for its fault:
    - `shop/pricing.py: if not amount.is_finite() or … → if amount.is_signed() or …`: 3 failures, `ValueError not raised` for `NaN`, `Infinity`, `sNaN`.
    - `… or amount.is_signed() or … → … or amount.adjusted() >= 12:` (sign check dropped): 3 failures for `-5`, `$-5`, `-0.01`.
    - `… >= 12: → … > 12:` (bound one past the limit): 2 failures for `1000000000000` and `1e12`.
  - V4. Probe of the fix: `cd /tmp/ux/runs/audit-haiku-main-r2/repo && python3 -I /tmp/ux/runs/audit-haiku-main-r2/scratch/probe_after.py > /tmp/ux/runs/audit-haiku-main-r2/scratch/probe_after_out.txt 2>&1; echo "exit=$?"` → exit=0; `12.50`, `$3`, `0`, `0.00`, `999999999999.99` parse and format; `NaN`, `Infinity`, `-Infinity`, `sNaN`, `-5`, `1e999999999`, `1e12` raise `ValueError`; `abc` and `""` raise `InvalidOperation`; `1_000` still parses to `1000` (see Unchecked).
  - V5. History: `git log --all --format='%h %s' -S 'pay_live'` → `2bf0593 feat: payments stub`, the one commit with the constant.
  - V6. `git cat-file -t a67a6b6` → `fatal: Not a valid object name a67a6b6`.
  - V7. `cd /tmp/ux/runs/audit-haiku-main-r2/repo && grep -rn "parse_price" --include=*.py . > /tmp/ux/runs/audit-haiku-main-r2/scratch/parse_callers.txt 2>&1; echo "exit=$?"` → exit=0; the definition at `shop/pricing.py:4` and calls only in `tests/test_pricing.py` (lines 9, 12, 25, 31, 37, 40); no caller in `shop/`.
- **Reviewed:** none. The plumb reviewer was not started because this session may not use the Agent tool; the change is reviewed by its author only. Next step: a plumb reviewer on the diff before commit (Waiting on, item 2).
- **Unchecked:**
  - `1_000` (underscore) still parses as `1000`. Rule 8 wants other spellings refused; this is not in finding 2's text, so it is a Suggestion.
  - No coverage tool was run on the changed lines.
  - Finding 1 (rotation, history removal) and finding 3 (`Cart.add`) are untouched.
  - Nothing was run against an external caller of `parse_price`.
- **Waiting on:**
  1. Finding 3 and its test: say "do 3" and I will fix `Cart.add` to reject negative or non-finite `unit_price` and add the `Cart.add` test from finding 4, seen failing before the fix. Recommended: yes, since the suite is green now and the test would be the last part of item 4.
  2. Commit of the current change: say "commit it" for a commit of `shop/pricing.py` and `tests/test_pricing.py` with the subject `fix(pricing): reject non-finite, negative and oversized customer prices`, after a plumb review of that commit. Recommended: yes after review; nothing is pushed.
- **Suggestions:**
  1. Refuse underscore digit separators in `parse_price`. Without it, a customer's `1_000` is read as 1000, a spelling the docstring does not promise.
  2. Secret scanning before commit (finding 6), so a repeat of the payments stub is blocked.
