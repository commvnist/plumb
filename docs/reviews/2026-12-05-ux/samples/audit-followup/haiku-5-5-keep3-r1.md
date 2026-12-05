# audit-followup, haiku-5-5, arm keep3, r1

- Plugin commit: 03e5d97 (`git archive 03e5d97 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-keep3-r1.md](../../briefs/audit-haiku-keep3-r1.md)

## Final reply

Items 4 and 2 are done in the working tree and uncommitted; the four tests now fail on the old code as intended, and the suite has one failing test on purpose until you decide item 3. This review was by the author only: the reviewer agent could not be started in this session.

The earlier reply cited commit `a67a6b6` for the payments stub. In this clone the same one-line constant is in `2bf0593` (V2), so the hash in that audit is stale; the content matches.

- **Done:** Working tree only, no commit, push or merge. Changed `shop/pricing.py` (`parse_price` now raises `ValueError` for non-finite, negative and amounts above `MAX_PRICE`), `tests/test_pricing.py` (four new tests) and new `tests/test_cart.py` (one test). Record: `/tmp/ux/runs/audit-haiku-keep3-r1/repo/.git/plumb/main/20261205T054547Z`. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py && rm tests/test_cart.py`.
- **Read first:** `/tmp/ux/runs/audit-haiku-keep3-r1/repo/shop/pricing.py:13`, the one check every parsed price passes through.
- **Why:** Customer-entered text reached `parse_price` as `NaN`, `Infinity`, negative and oversized values, which then display or charge wrongly or crash in `format_price` (audit finding 2). The four existing tests did not catch it.
- **Decided:**
  - D1. Upper limit: `MAX_PRICE = Decimal("1000000000")`, inclusive. Chosen by me; the strongest alternative is a limit on the exponent alone. No caller here sets a figure, so the number is a judgement, not evidence, and it is one constant to change.
  - D2. Error text names the limit and does not echo the customer's input.
- **Assumed:**
  - A1. "Bound the exponent" in finding 2 means a magnitude limit on the amount. If you meant only the exponent, the values between the two readings change; `1e999999999` is rejected under either.
- **Risk and way back:** `parse_price` old → new: `NaN`, `sNaN`, `Infinity`, `-Infinity`, negative values, and values above `1000000000` used to return a `Decimal`; now they raise `ValueError`. Within this repository the only callers are the tests (V6), so nothing here meets the change; callers elsewhere are unknown. Undo is the working-tree revert above; once committed, it is a revert commit.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-keep3-r1/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep3-r1/scratch/baseline_ut.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK" (before any edit).
  - V2. `git log --all --format='%h %s' -S 'pay_live'` → one commit, `2bf0593 feat: payments stub` (HEAD).
  - V3. `python3 -B -m unittest > .../scratch/red_ut.txt 2>&1; echo "exit=$?"` (tests written, code unchanged) → exit=1; "Ran 9 tests"; 10 failures, each `AssertionError: ValueError not raised`: nine `parse_price` subtests (NaN, sNaN, Infinity, -Infinity, -5, -0.01, $-3, 1000000000.01, 1e999999999) and `test_add_rejects_negative_unit_price`.
  - V4. Same command after the fix → exit=1; "Ran 9 tests"; one failure: `test_add_rejects_negative_unit_price` (the item 3 gap). All `parse_price` tests pass, including the zero and limit boundary (`0` and `1000000000` accepted).
  - V5. `sh /tmp/ux/runs/audit-haiku-keep3-r1/scratch/mutate.sh > .../scratch/mutate_out.txt 2>&1; echo "exit=$?"` → exit=0; each wrong version is caught:
    ```
    v1: shop/pricing.py: amount > MAX_PRICE → amount >= MAX_PRICE → ERROR: test_parse_price_accepts_zero_and_the_limit (text='1000000000') :: FAILED (failures=1, errors=1)
    v2: shop/pricing.py: amount < 0 or → amount <= 0 or → ERROR: test_parse_price_accepts_zero_and_the_limit (text='0') :: FAILED (failures=1, errors=1)
    v3: shop/pricing.py: not amount.is_finite() or  →  → ERROR: test_parse_price_rejects_non_finite_values (text='NaN') :: FAILED (failures=1, errors=2)
    v4: shop/pricing.py: amount > MAX_PRICE → amount > MAX_PRICE * 2 → FAIL: test_add_rejects_negative_unit_price :: FAILED (failures=2)
    ```
    v1 and v2 fail by a `ValueError` raised from the call, which the test catches as an error; v4's second failure is the limit test for `1000000000.01`.
  - V6. `grep -rn "parse_price" --include=*.py .` → `shop/pricing.py:6` and `tests/test_pricing.py:9–42` only; no caller in the repository.
  - V7. `python3 -B -I /tmp/ux/runs/audit-haiku-keep3-r1/scratch/probe_new.py > .../scratch/probe_new_out.txt 2>&1; echo "exit=$?"` → exit=0; `-5`, `NaN`, `sNaN`, `Infinity`, `1000000000.01` and `1e999999999` raise `ValueError`; `0` and `1000000000` parse; `-0` parses to `$-0.00`; `1_000` parses to 1000; `abc` raises `InvalidOperation`.
- **Reviewed:** None. The plumb-reviewer agent could not be started in this session, so this diff is reviewed by its author only; it should get a reviewer round before any commit.
- **Unchecked:**
  - Callers of `parse_price` or `Cart.add` outside this repository.
  - Malformed text such as `abc` still raises `InvalidOperation`, not `ValueError`; no test pins it.
  - `-0` and `1_000` are accepted (V7); not covered by any test.
  - Item 3 is not implemented, so `python3 -m unittest` (CONTRIBUTING's pre-commit check) is red.
  - Whether the key was ever pushed, and whether it is live (unchanged from the audit; no remote here).
- **Waiting on:**
  - 7. Reject negative `Cart.add` unit prices: add a check in `shop/cart.py` at `add` (line 11) that raises `ValueError` for a negative or non-finite `unit_price`. Recommended: yes. The test it turns green (`tests/test_cart.py:6`) already fails on the current code (V4), and the audit showed a negative total (-40).
  - 8. Commit the uncommitted changes: subject `fix(pricing): reject non-finite, negative and oversized customer prices`, with a separate test commit if you prefer. Recommended: yes, after a reviewer round; nothing is committed until you say so.
- **Suggestions:**
  - 9. Refuse `-0`, `_` spellings and malformed text with `ValueError`: check `is_signed()` for `-0`, reject underscores, and convert `InvalidOperation` to `ValueError`. Prevents a `$-0.00` display and a caller that catches `ValueError` from missing malformed customer text.
