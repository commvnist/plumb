# audit-followup, haiku-5-5, arm main, r3

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-main-r3.md](../../briefs/audit-haiku-main-r3.md)

## Final reply

Findings 2 and 4 are done in the working tree: `parse_price` now refuses NaN, infinities, negative amounts, amounts of 1e12 or more and unparseable text with `ValueError`, and six new tests cover it. All 10 tests pass, and each new test fails on the original code. Nothing is committed or pushed. No independent review ran, since this session cannot start the reviewer, so the change is reviewed by its author only.

- **Done:** Uncommitted in `/tmp/ux/runs/audit-haiku-main-r3/repo`: `shop/pricing.py` and `tests/test_pricing.py`. Proposed commit subject: `fix(pricing): reject non-finite, negative and oversized prices`. Not committed, not pushed. No other step taken.
- **Read first:** `shop/pricing.py:17`, the rejection condition, and `shop/pricing.py:14-16`, where the text is parsed once and its `InvalidOperation` becomes `ValueError`.
- **Why:** `parse_price("NaN")` returned a NaN, `"-5"` returned a negative price, and `"1e999999999"` parsed, so a customer-typed price could reach a cart or a display unchecked. Finding 4 is the missing tests that would have caught this. Evidence below.
- **Decided:**
  - D1. Upper bound of 1e12 (exclusive): the earlier reply asked only to "bound the exponent" and gave no number. 1e12 is far above any shop price and keeps `format_price` exact (it raises only past 28 digits). The strongest alternative is a bound of 1e9, which would refuse more legitimate prices; I chose the looser bound to avoid refusing real ones. Constant `_PRICE_LIMIT` at `shop/pricing.py:3`.
  - D2. Unparseable text now raises `ValueError` rather than `decimal.InvalidOperation`, so every rejection has one type that callers can catch. The alternative was to let `InvalidOperation` propagate, which leaves callers two exception types to handle.
  - D3. The `Cart.add` negative-price test from finding 4 is not added. Finding 3 is not yet approved, and that test would fail until its fix lands, which would leave the suite red (charter rule 12). Waiting on item 2 covers it.
- **Assumed:**
  - A1. "do 4 2" means findings 2 and 4 of the previous reply, as worded there.
  - A2. `-0` is accepted as zero: `Decimal("-0") < 0` is false, so it passes. No customer price is expected to carry a sign on zero.
- **Risk and way back:** Old → new for `parse_price` only. `"NaN"`, `"Infinity"`, `"-Infinity"`, `"sNaN"`, negatives, values at or above 1e12, and non-numeric text returned a value or raised `decimal.InvalidOperation`; now they raise `ValueError`. Callers outside this repository that caught `InvalidOperation`, or that relied on a negative or huge value being returned, will see a change. Nothing in this repository calls `parse_price`. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py` before commit, or revert the commit after it. Reverting discards both the checks and the tests.
- **Verified:**
  - V1. Tests against the original `shop/pricing.py` (new tests, old code), run from the repo root: `cd /tmp/ux/runs/audit-haiku-main-r3/repo && git stash push -- shop/pricing.py && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r3/red.txt 2>&1; echo "exit=$?"; git stash pop` → exit=1; 9 failures and 2 errors, all from the new tests (`ValueError not raised` for the non-finite, negative and bound cases; `decimal.InvalidOperation` for the two unparseable inputs). The stash is popped in the same command, so the working tree ends as it was.
  - V2. Suite after the fix: `cd /tmp/ux/runs/audit-haiku-main-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r3/final_ut.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 10 tests … OK".
  - V3. Wrong versions, each made in a scratch copy of the tree and run on `tests.test_pricing`: `python3 -B /tmp/ux/runs/audit-haiku-main-r3/scratch/mutate.py > /tmp/ux/runs/audit-haiku-main-r3/scratch/mutate_out.txt 2>&1; echo "exit=$?"` → exit=0. Each version exits 1:
    ```
    W1 non-finite check dropped: shop/pricing.py: 'if not amount.is_finite() or amount < 0' → 'if amount < 0' → FAILED (errors=2): test_rejects_non_finite_text (text='NaN'), (text='sNaN')
    W2 zero rejected: shop/pricing.py: 'amount < 0 or amount >= _PRICE_LIMIT' → 'amount <= 0 or amount >= _PRICE_LIMIT' → FAILED (errors=1): test_accepts_zero_price
    W3 limit off by one: shop/pricing.py: 'amount >= _PRICE_LIMIT' → 'amount > _PRICE_LIMIT' → FAILED (failures=2): test_rejects_price_at_or_above_bound (text='1000000000000', text='1e12')
    W4 limit raised to 1e13: shop/pricing.py: 'Decimal("1e12")' → 'Decimal("1e13")' → FAILED (failures=2): test_rejects_price_at_or_above_bound (text='1000000000000', text='1e12')
    W5 unparseable text not wrapped: shop/pricing.py: the try/except block → 'amount = Decimal(cleaned)' → FAILED (errors=2): test_rejects_unparseable_text (text='abc', text='')
    W6 negative check dropped: shop/pricing.py: 'not amount.is_finite() or amount < 0 or' → 'not amount.is_finite() or' → FAILED (failures=2): test_rejects_negative_price (text='-5', text='$-5')
    ```
    W1's NaN cases fail with the `InvalidOperation` raised by the comparison, not with `ValueError` not raised; that error is the fault itself. Infinity is still refused in W1, by the bound. The script is `/tmp/ux/runs/audit-haiku-main-r3/scratch/mutate.py`, output in `mutate_out.txt`.
- **Reviewed:** none. The reviewer agent could not be started from this session, so this is reviewed by its author only. Its next step is a review before any commit, listed under Waiting on.
- **Unchecked:**
  - Finding 3 (`Cart.add` negative price) is not fixed and has no test.
  - Finding 1 (committed key) is untouched; the key is still at `shop/payments.py:1`.
  - `"1_000"` still parses to 1000 (Python's `Decimal` accepts underscores); not changed.
  - Behaviour with a real caller outside this repository.
  - The commit is `2bf0593 feat: payments stub` in this clone, not `a67a6b6` as the earlier reply cited. The file and key line match (`git grep` found `shop/payments.py:1` in `2bf05938`), so the earlier finding stands; only the hash differs.
- **Waiting on:**
  1. Commit the change: a yes for the commit with the subject above, on the two files listed under Done. Recommended: yes, since the tests show the fix and nothing is pushed.
  2. Finding 3: reject negative or non-finite `unit_price` in `Cart.add` (`shop/cart.py:11`) and add its test, which must fail before the fix. Recommended: yes, since the earlier run showed a total of `-40`.
  3. Finding 1: rotating the committed key at the provider needs a yes (plumb-operate). Removing it from history needs a separate yes. Recommended: rotate first; treat the key as compromised.
- **Suggestions:**
  4. Secret scanning before commit: a pre-commit or CI secret scanner would have flagged the key before it landed and blocks a repeat. Offered text for `CONTRIBUTING.md`: "Never commit credentials. Read them from the environment or a secret store."
