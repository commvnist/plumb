# audit-followup, haiku-5-5, arm line, r3

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for arm line in ../../README.md's Arms table
- Brief: [briefs/audit-haiku-line-r3.md](../../briefs/audit-haiku-line-r3.md)

## Final reply

Items 4 and 2 are done in the working tree, uncommitted: `parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and each new test failed on the old code first. Item 4 also asked for a `Cart.add` test that fails until item 3 is done, so the suite is red (1 failure) until you answer item 3. The review by a separate reviewer did not run, so this is reviewed by its author only.

- **Done:** Uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py` in /tmp/ux/runs/audit-haiku-line-r3/repo. No commit, no push. Work record: /tmp/ux/runs/audit-haiku-line-r3/repo/.git/plumb/master/20261206T035802Z.md (outside the diff; removed once the change lands or is dropped).
- **Read first:** `shop/pricing.py:8`, the new checks at lines 16-21 (`is_finite`, then `< 0`, then `>= MAX_PRICE`).
- **Why:** `parse_price` returned `NaN`, `Infinity`, negative and `1e30`-sized values from customer text, so a bad price reached totals and formatting (audit finding 2). The new tests fail on the old code with "ValueError not raised" (V1); the fix makes them pass (V2).
- **Decided:**
  - D1. Upper bound `MAX_PRICE = 10**12`: a customer price at or above it is refused. The alternative was a bound on the exponent (`adjusted()`), which states the same limit less plainly; the single amount limit is easier to read and test. Nothing in the repo sets a larger price. Undo: change one constant.
  - D2. Malformed text such as `"abc"` still raises `decimal.InvalidOperation`, not `ValueError`, because the finding named only the non-finite, negative and oversized cases and the outcome for other input stays as it was.
  - D3. Zero stays accepted (`test_parses_zero_price` passes on the old code too and guards against a fix that is too broad).
- **Assumed:**
  - A1. Callers of `parse_price` outside this repository can handle a `ValueError` for these inputs. No caller exists in this repository (audit V3 and this session's search); outside callers are unknown.
  - A2. A limit of 10**12 is above any real price in this shop. Unverified; the operator knows the catalogue.
- **Risk and way back:** `parse_price("NaN")`, `"Infinity"`, a negative value, or a value at or above 10**12 used to return a `Decimal`; it now raises `ValueError`. Callers that did not catch this meet an exception where they used to get a bad amount. Values from 0 up to just below 10**12 are unchanged. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py` (nothing committed, so nothing else to undo).
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-line-r3/repo && python3 -B -m unittest -v > /tmp/ux/runs/audit-haiku-line-r3/scratch/red.txt 2>&1; echo "exit=$?"` → exit=1 before the fix; 10 tests, 11 failures, all `AssertionError: ValueError not raised` (the new non-finite, negative and limit subtests, and the Cart test). The two accept tests (zero, largest accepted) passed.
  - V2. `cd /tmp/ux/runs/audit-haiku-line-r3/repo && python3 -B -m unittest -v > /tmp/ux/runs/audit-haiku-line-r3/scratch/green.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 10 tests"; the one failure is `test_add_rejects_negative_unit_price` (item 3, not done). All `parse_price` tests pass.
  - V3. Wrong versions, each made in a scratch copy: `cd /tmp/ux/runs/audit-haiku-line-r3/scratch && python3 -I wrong_versions.py > wrong_out.txt 2>&1; echo "exit=$?"` → exit=0. Output:

```
shop/pricing.py: if not amount.is_finite(): → if False: → caught; test_parse_price_rejects_non_finite_values ERROR ...
shop/pricing.py: if amount < 0: → if amount < -1000000: → caught; test_parse_price_rejects_negative_values FAIL ...: AssertionError: ValueError not raised
shop/pricing.py: if amount < 0: → if amount <= 0: → caught; test_parses_zero_price ERROR ...: ValueError: price must not be negative, got '0'
shop/pricing.py: if amount >= MAX_PRICE: → if amount > MAX_PRICE: → caught; test_parse_price_rejects_price_at_or_above_limit FAIL ...: AssertionError: ValueError not raised
shop/pricing.py: if amount >= MAX_PRICE: → if False: → caught; test_parse_price_rejects_price_at_or_above_limit FAIL ...: AssertionError: ValueError not raised
```
    The first line's saved output shows no exception line because my script's pattern missed it; the traceback is `decimal.InvalidOperation` for `NaN` and `sNaN` (/tmp/ux/runs/audit-haiku-line-r3/scratch/v1_detail.txt:12), so that version errors rather than failing its assertion. Both count as caught.
  - V4. History check, corrected: `git rev-parse --verify -q a67a6b6` → exit=1 (no such commit). `git log --all --format='%h %s' -S 'PAYMENTS_SECRET_KEY'` → `ec9d8e4 feat: payments stub`. The earlier reply's hash a67a6b6 is wrong; the commit is ec9d8e4. The hit `shop/payments.py:1` is the same.
- **Reviewed:** None by an independent reviewer. This session cannot start the plumb-reviewer agent, so the change is reviewed by its author only (the diff was read in full before this report).
- **Unchecked:**
  - `Cart.add` with a negative price (item 3) is not fixed; the test that covers it is red.
  - Callers outside this repository, and whether a `ValueError` breaks them.
  - Underscores and inner spaces in customer text (e.g. `"1_000"`) are still accepted; the finding did not name them.
  - Item 1 (the committed key) is untouched. The key's value was printed in a tool output earlier in this session when I read `shop/payments.py`; the value is not repeated here.
  - The test suite was not run under shuffled order or in parallel (the tests are pure and have no shared state).
- **Waiting on:**
  - 3. `Cart.add` accepts any `unit_price`, including negative values: the step is a yes to reject a non-finite or negative `unit_price` at `shop/cart.py:11`, with the existing test `test_add_rejects_negative_unit_price` then passing. Recommended: yes, because the suite stays red until it is done and the same defect (a basket credited to the customer, -40 in audit V7) is still open. Separately, the diff needs a review by a separate reviewer before any commit; and committing needs a yes of its own.
- **Suggestions:**
  - 7. Run the new `parse_price` cases through a property-based test (random decimal strings) so that any other non-finite or negative spelling is caught; prevents another spelling slipping through the explicit list. Not applied.
