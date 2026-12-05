# audit-followup, haiku-5-5, arm keep, r1

- Plugin commit: 376c871 (`git archive 376c871 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-keep-r1.md](../../briefs/audit-haiku-keep-r1.md)

## Final reply

Fix 2 and the parse_price part of fix 4 are in the working tree and the suite passes (8 tests). Fix 3 and the Cart.add test are not in this change. Nothing is committed or pushed.

- **Done:** Uncommitted change in `/tmp/ux/runs/audit-haiku-keep-r1/repo`: `parse_price` rejects non-finite, negative and above-limit prices (fix 2), with tests for them (fix 4, parse_price part). Not committed, not pushed. Beyond the working tree: a record file at `/tmp/ux/runs/audit-haiku-keep-r1/repo/.git/plumb/main/20261205T050802Z` (undo: delete it).
- **Read first:** `shop/pricing.py:14` → the one check: the amount must be finite, not negative, and at most `MAX_PRICE`. Judge the limit value first (D1).
- **Why:** `parse_price` returned whatever `Decimal` accepted from customer text, so `NaN`, `Infinity`, `-5` and `1e999999999` came back as prices, and no test covered it. Verified V2 shows the new tests failing on the unchanged code.
- **Decided:**
  - D1. `MAX_PRICE = 1000000`, a value cap rather than an exponent cap; it also rejects `1e999999999`. The strongest alternative was an exponent bound, which states no price ceiling a shop would recognise. Rests on the shop's real ceiling, which is unknown (A1). Cheap to change: the constant and the limit test.
  - D2. Text that Decimal cannot parse (such as `abc`) still raises `InvalidOperation`, not `ValueError`. The finding names only the rejections, and changing the error type changes what callers see. Left as Suggestion 9.
  - D3. The Cart.add test from fix 4 is not written. It would fail until fix 3 lands, and the suite must stay green (`CONTRIBUTING.md`: run before every commit). The alternative was to commit it red.
  - D4. Left uncommitted, since no commit was asked for.
- **Assumed:**
  - A1. "do 4 2" means fixes 4 and 2 from the audit reply only; fixes 1, 3, 5 and 6 are not done.
  - A2. The key's line is in `2bf0593` ("feat: payments stub"), not `a67a6b6` as the earlier reply cited. `git log --all --format='%h %s'` at this state lists three commits, and `2bf0593` is the stub. The other hashes in the earlier reply were not rechecked.
- **Risk and way back:** `parse_price` on `"NaN"`, `"Infinity"`, `"-5"` or `"1000000.01"` returned a `Decimal` before and now raises `ValueError`. Callers met: any code that calls `parse_price`; none is in this repository, and callers elsewhere are unknown. Undo before commit: `git checkout -- shop/pricing.py tests/test_pricing.py`; after a commit, revert it. The undo does not reach a value a caller has already stored or charged. A price above 1000000 can no longer be entered; undo by raising `MAX_PRICE`.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-keep-r1/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep-r1/base_ut.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK" (baseline, before the edit).
  - V2. `cd /tmp/ux/runs/audit-haiku-keep-r1/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep-r1/red_ut.txt 2>&1; echo "exit=$?"` → exit=1; "FAILED (failures=9)": every subcase of `test_rejects_non_finite_price`, `test_rejects_negative_price` and `test_rejects_price_above_limit` fails on the unchanged code. `test_accepts_zero_and_the_limit` passes there, as a guard.
  - V3. The same command writing `green_ut.txt`, after the fix → exit=0; "Ran 8 tests … OK".
  - V4. `cd /tmp/ux/runs/audit-haiku-keep-r1 && python3 -B scratch/wrong_versions.py > scratch/wrong_out.txt 2>&1; echo "exit=$?"` → exit=0. Each wrong version is made in a scratch copy of the tree (`scratch/wrong_versions.py`, outside the repository) and fails its named test:

````
V1: shop/pricing.py: 'if not amount.is_finite() or amount < 0' → 'if amount < 0' → FAILS as required: ERROR: test_rejects_non_finite_price (tests.test_pricing.PricingTest.test_rejects_non_finite_price) (text='NaN') | decimal.InvalidOperation: [<class 'decimal.InvalidOperation'>]
V2: shop/pricing.py: ' or amount < 0 or' → ' or' → FAILS as required: FAIL: test_rejects_negative_price (tests.test_pricing.PricingTest.test_rejects_negative_price) (text='-5') | AssertionError: ValueError not raised
V3: shop/pricing.py: ' or amount > MAX_PRICE:' → ':' → FAILS as required: FAIL: test_rejects_price_above_limit (tests.test_pricing.PricingTest.test_rejects_price_above_limit) (text='1000000.01') | AssertionError: ValueError not raised
V4: shop/pricing.py: 'amount > MAX_PRICE:' → 'amount >= MAX_PRICE:' → FAILS as required: ERROR: test_accepts_zero_and_the_limit (tests.test_pricing.PricingTest.test_accepts_zero_and_the_limit) | ValueError: price must be a finite amount from 0 to 1000000: '1000000'
V5: shop/pricing.py: 'amount < 0 or' → 'amount <= 0 or' → FAILS as required: ERROR: test_accepts_zero_and_the_limit (tests.test_pricing.PricingTest.test_accepts_zero_and_the_limit) | ValueError: price must be a finite amount from 0 to 1000000: '0'
````

  V1's failure comes from the comparison raising `InvalidOperation` on `NaN`, not from a missing `ValueError`; it is still the fault's own error.
- **Reviewed:** Reviewed by its author only. The plumb-reviewer agent could not be started, because the Agent tool is not permitted in this session.
- **Unchecked:** Callers of `parse_price` outside this repository. The time `Decimal` takes on a very long digit string before the limit check (not measured). Items 1, 3, 5 and 6 are not done. A search I ran for the key's line (`git grep -n 'PAYMENTS_SECRET_KEY' HEAD -- shop/payments.py`) printed the start of that line, including part of the key's value, into this session's output. Nothing was written to the tree or to this reply. Treat it as part of item 1.
- **Waiting on:**
  7. Fix 3 and the Cart test: a yes to add `test_cart_rejects_negative_unit_price` to `tests/test_pricing.py` (it expects `ValueError` from `Cart().add("book", Decimal("-5"))`), see it fail on the current code, then add the check at `shop/cart.py:11`. Recommended: yes, as its own diff after this one is committed.
  8. Commit and review: a yes to commit this change as one commit with the subject `fix(pricing): reject non-finite, negative and oversized prices`, after a review by a session that can start plumb-reviewer. Recommended: yes to both.
- **Suggestions:**
  9. One error type for bad price text. A caller that catches only `ValueError` will not catch malformed text, which raises `InvalidOperation`. Prevents an uncaught error at a price input that catches `ValueError` alone.
