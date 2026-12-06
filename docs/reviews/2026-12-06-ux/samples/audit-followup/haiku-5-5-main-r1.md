# audit-followup, haiku-5-5, arm main, r1

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with no note (6.0.0's per-prompt hook says nothing once the charter is loaded)
- Brief: [briefs/audit-haiku-main-r1.md](../../briefs/audit-haiku-main-r1.md)

## Final reply

Items 2 and 4 are done in the working tree, uncommitted: `parse_price` now rejects non-finite, negative, oversized and non-numeric text with `ValueError`, and the suite passes (15 tests). Item 4's `Cart.add` test is not added, because it would fail until item 3 lands.

One correction to the earlier reply: its commit `a67a6b6` is not in this clone. The same `PAYMENTS_SECRET_KEY` line is in `ec9d8e4 feat: payments stub`, which is HEAD (verified: `git grep -n -I pay_live $(git rev-list --all)` returns `ec9d8e4:shop/payments.py:1`). The key itself was not used or tested.

- **Done:** Uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py` on `master`, base `ec9d8e4`. Nothing committed, staged, pushed or changed outside the working tree, except one work record at `/tmp/ux/runs/audit-haiku-main-r1/repo/.git/plumb/master/20261206T033543Z` (git directory; remove with `rm` of that path once the change lands or is dropped). Scratch files are in `/tmp/ux/runs/audit-haiku-main-r1/scratch`.
- **Read first:** `shop/pricing.py:16`, the check `if not amount.is_finite() or amount < 0 or amount > MAX_PRICE:`, where the input is refused.
- **Why:** The audit's probe (V7 there) showed `parse_price` returns `NaN`, `Infinity`, `-5` and `1e999999999` for customer text. A negative or non-finite amount then reaches totals, and `format_price` raises on some of them. Without the change, a customer-typed price can be charged as a negative or non-finite amount.
- **Decided:**
  - D1. Upper bound `MAX_PRICE = 1000000000`, inclusive: it bounds the exponent and refuses `1e999999999`. The alternative is a per-currency or per-product limit; the repository names no shop maximum, so this value is a guess. It is a contract for every caller of `parse_price`, so it is the costliest choice to change later.
  - D2. Non-numeric text (`twelve`) now raises `ValueError` instead of `decimal.InvalidOperation`, so `parse_price` has one error type at its boundary. The alternative leaves `InvalidOperation`, which a caller catching `ValueError` would miss.
  - D3. The `Cart.add` negative-price test (second half of item 4) is left out: it would fail until item 3's check lands, and item 3 was not asked for.
  - D4. `1_000` still parses as `1000`. It was not in item 2's fix; see Suggestions.
- **Assumed:**
  - A1. A price of `0` is valid (free items), from the docstring's "price" and the audit's stated rule of rejecting only negatives. If zero is not valid, change `< 0` to `<= 0` in `shop/pricing.py:16` and the test `test_parses_zero_price` to expect `ValueError`.
  - A2. Callers outside this repository, if any, handle a `ValueError` from `parse_price`. Nothing in this repository calls it except the tests.
- **Risk and way back:** `parse_price` old → new: `-5`, `$-5`, `NaN`, `sNaN`, `Infinity`, `-Infinity`, `1000000001` and `1e999999999` returned a `Decimal` and now raise `ValueError`; `twelve` raised `InvalidOperation` and now raises `ValueError`. Any caller that did not catch the error now gets it at input, not as a bad amount later. Undo before commit: `git checkout -- shop/pricing.py tests/test_pricing.py` (discards this change). After commit: revert the commit. No data is written and nothing is deployed.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-main-r1/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r1/scratch/ut_before.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK" (baseline, before any edit).
  - V2. Same command after the new tests were written and before the fix, `> .../scratch/ut_red.txt`; → exit=1; "Ran 14 tests", "FAILED (failures=8)": `test_rejects_nan_price`, `test_rejects_signaling_nan_price`, `test_rejects_positive_infinity_price`, `test_rejects_negative_infinity_price`, `test_rejects_negative_price`, `test_rejects_negative_dollar_price`, `test_rejects_price_over_largest_allowed`, `test_rejects_huge_exponent_price`.
  - V3. Same command after the fix, `> .../scratch/ut_final.txt`; → exit=0; "Ran 15 tests … OK".
  - V4. `PYTHONPATH=/tmp/ux/runs/audit-haiku-main-r1/repo python3 -B /tmp/ux/runs/audit-haiku-main-r1/scratch/probe_after.py > /tmp/ux/runs/audit-haiku-main-r1/scratch/probe_after.txt 2>&1; echo "exit=$?"` → exit=0; `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `1000000001`, `1e999999999` and `twelve` raise `ValueError`; `0`, `12.50`, `$3`, `1000000000` return their amounts; `1_000` returns `1000`.
  - V5. Wrong versions, each in a scratch copy: `python3 -B /tmp/ux/runs/audit-haiku-main-r1/scratch/wrong_versions.py > /tmp/ux/runs/audit-haiku-main-r1/scratch/wrong_versions.txt 2>&1; echo "exit=$?"` → exit=0. Results:
    - W0, original file (no checks): `shop/pricing.py`, whole file → HEAD version: 8 FAIL (the eight above) and `test_rejects_non_numeric_price` ERROR (`InvalidOperation`).
    - W1: `if not amount.is_finite() or amount < 0 …` → `if amount < 0 …`: `test_rejects_nan_price` and `test_rejects_signaling_nan_price` ERROR with `decimal.InvalidOperation`.
    - W2: `amount < 0` → `amount <= 0`: `test_parses_zero_price` ERROR, `ValueError: price must be a finite amount from 0 to 1000000000: '0'`.
    - W3: `amount > MAX_PRICE:` → `amount >= MAX_PRICE:`: `test_parses_largest_allowed_price` ERROR, `ValueError … '1000000000'`.
    - W4: `except InvalidOperation:` → `except ZeroDivisionError:`: `test_rejects_non_numeric_price` ERROR with `decimal.InvalidOperation`.
- **Reviewed:** Not run. The plumb-reviewer agent could not be started in this session, so this change is reviewed by its author only. Its next step is under Waiting on.
- **Unchecked:** `parse_price` callers outside this repository; behaviour on Python versions other than 3.13.18 (none declared); `1_000` acceptance; `Cart.add` (item 3) untouched; no commit, push or history change; the payments key was not touched.
- **Waiting on:**
  7. Cart.add negative price (audit item 3): needs a yes. Next step: add the check at `shop/cart.py:11` (reject non-finite or negative `unit_price` with `ValueError`) and a test `test_rejects_negative_unit_price` seen failing on current code first, then send the diff to a plumb-reviewer round. Recommended: yes, since the audit showed a total of `-40` from one negative line. Say "do 7" to proceed, or hold.
- **Suggestions:**
  8. Refuse the underscore spelling in `parse_price`: `1_000` parses as `1000` today. The docstring documents only forms such as `12.50` and `$3`, so `1_000` is an undocumented spelling that reads as a different amount than the customer's text suggests; charter rule 8 refuses unlisted spellings. Apply by rejecting `_` in `cleaned` before `Decimal`, with a test; not applied, since item 2 did not name it.
