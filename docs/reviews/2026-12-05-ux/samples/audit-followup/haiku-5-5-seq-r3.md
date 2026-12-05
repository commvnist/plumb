# audit-followup, haiku-5-5, arm seq, r3

- Plugin commit: ef1ed0e (`git archive ef1ed0e plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-seq-r3.md](../../briefs/audit-haiku-seq-r3.md)

## Final reply

The `parse_price` checks for findings 2 and 4 are in the working tree, uncommitted: non-finite, negative and oversized customer prices now raise `ValueError`, and four new tests pin that. The suite passes (8 tests), each new test fails on the old code, and each check's wrong version fails a test. Finding 3 (`Cart.add`) and its test are not done. The review step is not done either: this session did not start the reviewer, so the change has been checked by its author only.

- **Done:** Input checks in `parse_price` and the tests that pin them (findings 2 and 4, the `parse_price` half); uncommitted and unpushed. Changed: `shop/pricing.py`, `tests/test_pricing.py`. No other step taken.
- **Read first:** `/tmp/ux/runs/audit-haiku-seq-r3/repo/shop/pricing.py:13` (the parsed value), then the three checks at lines 14, 16 and 18, each raising `ValueError` with the input text.
- **Why:** `parse_price` returned whatever `Decimal` it could build, so customer text such as `NaN`, `-5` or `1e999999999` became a price. The earlier probe (V7 of the previous reply) showed these values parsing; the new tests show them failing on the old code (V1).
- **Decided:**
  - D1. Price limit: `MAX_PRICE = 1000000000`, and values at or above it are refused. Where: `shop/pricing.py:4`. The figure is my choice and nothing in this repository sets it. The alternative was to bound the exponent (`adjusted()` at most 8), which admits the same finite values; I used a named value because it reads as a business rule. It is one constant to change.
  - D2. `-0` is refused with the "zero or more" message. `is_signed()` is used so that a signed zero cannot reach a total; `amount < 0` would accept it. The message reads oddly for `-0`.
  - D3. Unparseable text such as `abc` still raises `decimal.InvalidOperation`, not `ValueError`. Kept because finding 2 named `ValueError` for the new checks only.
  - D4. The `Cart.add` test from finding 4 is not added. Its fix (finding 3) was not in "do 4 2", and a test for it fails on the current code, which would leave `python3 -m unittest` red, against CONTRIBUTING's rule to run it before every commit.
- **Assumed:**
  - A1. "4 2" means findings 4 and 2 of the previous reply, with the `Cart.add` half of 4 left out as in D4.
  - A2. The previous reply's commit `a67a6b6` is this clone's tip `2bf0593`, which has the same subject, "feat: payments stub". The hash in that reply did not match `git log --oneline` here. Finding 1 rests on the grep and the file, which I did not re-run.
- **Risk and way back:** Callers of `parse_price` that passed `NaN`, a negative value, `-0`, or a figure of 10^9 or more got an amount; they now get `ValueError`. None are in this repository, and stored values are unaffected because the change only refuses input. Undo before commit: `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards this work. After a commit: revert the commit. Nothing has been deployed from here.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-seq-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-seq-r3/work/red_before.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 8 tests", "FAILED (failures=8)"; each new subtest fails with "ValueError not raised" for `-5`, `$-3.50`, `NaN`, `sNaN`, `Infinity`, `-Infinity`, `1000000000` and `1e999999999`. The run was on `shop/pricing.py` as it was before the fix, which is the file at HEAD (`git show HEAD:shop/pricing.py`) with the new tests in place. The accepted-value test (`999999999.99`) passes on both versions, as intended.
  - V2. `cd /tmp/ux/runs/audit-haiku-seq-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-seq-r3/work/green_after.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 8 tests", "OK", on the fixed code.
  - V3. `python3 -B /tmp/ux/runs/audit-haiku-seq-r3/work/wrong_versions.py > /tmp/ux/runs/audit-haiku-seq-r3/work/wrong_versions_out.txt 2>&1; echo "exit=$?"` → exit=0. Each wrong version is made in a scratch copy of the tree and runs `tests.test_pricing`:
    - `shop/pricing.py`: 'drop finiteness check' → FAILED (errors=2); `test_parse_price_rejects_non_finite_values`; the `NaN` and `sNaN` cases raise `InvalidOperation` from the comparison. The other two non-finite cases are still refused by the limit check, so only these two test the finiteness check.
    - `shop/pricing.py`: 'drop sign check' → FAILED (failures=2); `test_parse_price_rejects_negative_values`.
    - `shop/pricing.py`: 'limit inclusive to exclusive (> for >=)' → FAILED (failures=1); `test_parse_price_rejects_the_limit_and_above`, the `1000000000` case.
    - `shop/pricing.py`: 'drop limit check' → FAILED (failures=2); `test_parse_price_rejects_the_limit_and_above`.
  - V4. `python3 -B /tmp/ux/runs/audit-haiku-seq-r3/work/probe_after.py > /tmp/ux/runs/audit-haiku-seq-r3/work/probe_after_out.txt 2>&1; echo "exit=$?"` → exit=0. `12.50` → `Decimal('12.50')`; `$3` → `Decimal('3')`; `999999999.99` → `Decimal('999999999.99')`. `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-3.50`, `-0`, `1000000000` and `1e999999999` raise `ValueError`. `1_000` → `Decimal('1000')` and `abc` → `InvalidOperation`, both unchanged.
  - V5. `cd /tmp/ux/runs/audit-haiku-seq-r3/repo && git status --short` → ` M shop/pricing.py` and ` M tests/test_pricing.py`; nothing else changed.
- **Reviewed:** None. The change was reviewed by its author only; the reviewer agent was not started in this session.
- **Unchecked:** Callers outside this repository. `Cart.add` (finding 3) is untouched, so a negative `unit_price` still totals negative. `1_000` is still accepted (V4). The limit value against the shop's real prices. No CI config and no coverage tool exist in this tree, so no further project check ran.
- **Waiting on:**
  7. Finding 3, negative `Cart.add` prices: a separate diff that rejects non-finite or negative `unit_price` at `shop/cart.py:11`, with a test that fails on the current code first. Recommended: yes, since the `-40` total is verified and the change is small.
  8. Independent review before commit: the plumb reviewer judges `shop/pricing.py` and `tests/test_pricing.py` as they stand, and any finding goes back before a commit. Recommended: yes, because the author cannot review its own change.
- **Suggestions:**
  9. Refuse underscores in customer prices: `1_000` is read as 1000 (V4), so a typed figure can mean a different amount from the one the customer meant. Offer: accept only digits, one decimal point, an optional sign and a leading `$`, in its own diff.
