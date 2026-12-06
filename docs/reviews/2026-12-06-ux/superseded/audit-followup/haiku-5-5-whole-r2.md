# audit-followup, haiku-5-5, arm whole, r2

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm whole

## Final reply

Items 4 and 2 are fixed in the working tree: `parse_price` now refuses NaN, Infinity, negative and oversized prices with `ValueError`, and tests for each are in place. The suite is green at 8 tests. Item 3 (`Cart.add`) was not touched, so its test from item 4 is left out for now.

- **Done:** uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`. Nothing committed, pushed or changed outside the working tree.
- **Read first:** `shop/pricing.py:13`, the single check that every price from customer text now passes through.
- **Why:** `parse_price` accepted `NaN`, `sNaN`, `Infinity`, `-5` and `1e999999999` from customer text and returned them as amounts (audit finding 2). No test covered it, so the suite passed with the defect present (finding 4).
- **Decided:**
  - D1. Upper limit `MAX_PRICE = 1000000000` (`shop/pricing.py:3`): a value cap rather than an exponent cap, since a price is judged by its size. Alternative: reject only exponents beyond a set number. Anything above one billion is now refused, so a real price above that would need the constant raised.
  - D2. Zero is accepted; negative zero is not separately tested.
- **Assumed:**
  - A1. The audit cited the key commit as `a67a6b6`, but this clone's only commit with the constant is `ec9d8e4 feat: payments stub` (same subject, same constant at `shop/payments.py:1`). I took the audit's findings to apply to `ec9d8e4`.
  - A2. One billion is a sane cap for a shop price in this currency. If not, change `MAX_PRICE` and the test that pins it.
- **Risk and way back:** callers of `parse_price` that passed negative, non-finite or over-limit text got a `Decimal` back and now get `ValueError`. No caller exists in this repository. Undo with `git checkout -- shop/pricing.py tests/test_pricing.py` before a commit, or `git revert` after one. Text that already failed to parse (such as `abc`) still raises `decimal.InvalidOperation` as before.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r2/scratch/baseline_ut.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK" (before any edit).
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r2/scratch/red_ut.txt 2>&1; echo "exit=$?"` → exit=1 on the unfixed code with the new tests; "Ran 8 tests … FAILED (failures=9)", all nine failures in `test_rejects_non_finite_price`, `test_rejects_negative_price` and `test_rejects_price_above_limit`; `test_accepts_zero_and_the_limit` passed.
  - V3. `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r2/scratch/green_ut.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 8 tests … OK".
  - V4. Probe of the fixed `parse_price` (`/tmp/ux/runs/audit-haiku-line-r2/scratch/after_probe.txt`): `12.50` → 12.50, `$3` → 3, `0` → 0, `1000000000` → 1000000000 are accepted; `NaN`, `-5` and `1e999999999` raise `ValueError`.
  - V5. Four wrong versions of the new check, each in a scratch copy (`/tmp/ux/runs/audit-haiku-line-r2/scratch/wrong_versions.py`, output in `wrong_versions_out.txt`): dropping the finite check → `test_rejects_non_finite_price` errors (`decimal.InvalidOperation` from comparing `sNaN`); dropping the negative check → `test_rejects_negative_price` fails; dropping the upper bound → `test_rejects_price_above_limit` fails; `>` changed to `>=` at the bound → `test_accepts_zero_and_the_limit` errors (`ValueError` at `1000000000`).
  - V6. `git log --all --oneline -S 'PAYMENTS_SECRET_KEY'` → exit=0; one commit, `ec9d8e4 feat: payments stub` (`/tmp/ux/runs/audit-haiku-line-r2/scratch/key_log.txt`).
- **Reviewed:** none. The review agent could not be started from this session, so this change is reviewed by its author only. Its next step is under Waiting on.
- **Unchecked:**
  - `Cart.add` and its negative-price handling (finding 3) are unchanged.
  - Callers of `parse_price` outside this repository are unknown.
  - Inputs such as `1_000` still parse as before.
  - The tests were not run in shuffled order or in parallel; they are pure and set no state.
- **Waiting on:**
  - 7. Commit the two files. Next step: `git add shop/pricing.py tests/test_pricing.py && git commit -m "fix(pricing): reject non-finite, negative and oversized prices"`, with the message to be written in the project's style. Recommended: yes, as one commit.
  - 8. Fix item 3 and add its test. Next step: make `Cart.add` reject a negative or non-finite `unit_price` at `shop/cart.py:11`, and add a `Cart.add` negative-price test that fails on the current code. Recommended: do it next, since the test is red until the fix lands and should not be committed alone.
  - 9. Send this change for an independent review. Recommended: yes, before the commit.
- **Suggestions:** none.
