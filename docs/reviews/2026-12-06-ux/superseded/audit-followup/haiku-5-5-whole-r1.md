# audit-followup, haiku-5-5, arm whole, r1

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm whole

## Final reply

Items 4 and 2 are done in the working tree, uncommitted: `parse_price` now refuses NaN, infinity, negative and oversized prices, and the new tests pass. The suite has one failing test, which is item 3's bug and waits on your yes.

- **Done:** Uncommitted working-tree edits: `shop/pricing.py` (item 2 fix), `tests/test_pricing.py` (item 4 tests for `parse_price`), and new `tests/test_cart.py` (item 4 test for `Cart.add`). No commit, push or other step was taken.
- **Read first:** `shop/pricing.py:14-19`, the three checks in `parse_price`; each is refused with `ValueError` before the value is returned.
- **Why:** `parse_price` returned any `Decimal` it could parse, so customer text such as `NaN`, `-5` or `1e30` became a price. The `NaN` and huge values then crash `format_price` (`InvalidOperation`), and the negatives reach totals. The old suite did not cover any of this, so it passed with the defect present.
- **Decided:**
  - D1. Limit form: a fixed cap `MAX_PRICE = 1000000000` at `shop/pricing.py:4`, rather than a bound on the exponent. The cap states the rule directly and needs no digit arithmetic. Rests on the check at `shop/pricing.py:18`. Strongest alternative: bound `amount.adjusted()`; not chosen because the cap reads clearly in the error message.
  - D2. Item 4's `Cart.add` test lands red. Item 4's text names it, so I added it; the fix for it (item 3) was not in the "do 4 2" request. The alternative was to leave that test out until item 3 is approved, which would keep the suite green. Chosen so the menu item is delivered as written and the open defect stays visible.
- **Assumed:**
  - A1. Cap value: `1000000000` is a guess at the largest price a shop takes in one entry. Where it is wrong, change `MAX_PRICE` at `shop/pricing.py:4`; the tests use `1e30` and `1e999999999`, which stay refused at any cap near that size.
  - A2. Commit hash: the previous reply named `a67a6b6` as HEAD. This clone's only commit containing `pay_live` is `ec9d8e4 feat: payments stub`, with the same subject and path, so I read it as the same commit (V1). The hash differs; it was not checked against any other copy.
- **Risk and way back:**
  - Callers of `parse_price`: NaN, infinity, negative and above-cap values now raise `ValueError` where they used to return a `Decimal`. The only callers in this tree are the tests (V8); callers outside this repository are unknown and would see the exception.
  - Undo: `cd /tmp/ux/runs/audit-haiku-line-r1/repo && git checkout -- shop/pricing.py tests/test_pricing.py && rm tests/test_cart.py`. Nothing is committed, so this discards only these edits.
- **Verified:**
  - V1. `git log --all --format='%h %s' -S 'pay_live'` → `ec9d8e4 feat: payments stub` (one commit).
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r1/scratch/baseline_ut.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK" (before any edit).
  - V3. Red run after the tests were added, before the fix: `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r1/scratch/red_ut.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 9 tests … FAILED (failures=9)". Each `parse_price` subtest fails with "ValueError not raised" for `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `1e30`, `1e999999999`; `test_add_rejects_negative_unit_price` fails with "ValueError not raised". The unfixed `shop/pricing.py` is the wrong version for these tests; only the fault differs.
  - V4. Green run after the fix: `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r1/scratch/green_ut.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 9 tests … FAILED (failures=1)"; the only failure is `test_add_rejects_negative_unit_price` (item 3, not fixed).
  - V5. Valid inputs still parse: `python3 -B -c "from shop import pricing; [print(repr(t), pricing.parse_price(t)) for t in ['12.50','\$3','0','1000000000']]" > /tmp/ux/runs/audit-haiku-line-r1/scratch/valid_probe.txt 2>&1; echo "exit=$?"` → exit=0; output `'12.50' 12.50`, `'$3' 3`, `'0' 0`, `'1000000000' 1000000000`.
  - V6. Wrong version for `test_parse_price_accepts_zero` (a fix that rejects zero): in a scratch copy at `/tmp/ux/runs/audit-haiku-line-r1/scratch/zero_wrong`, `shop/pricing.py` line 16 `if amount < 0:` replaced by `if amount <= 0:`; `python3 -B -m unittest tests.test_pricing.PricingTest.test_parse_price_accepts_zero` → exit=1; the test errors with `ValueError: price must not be negative` raised from its `parse_price("0")` call at `tests/test_pricing.py:37`.
  - V7. Final state: `python3 -B -m unittest` → exit=1; "Ran 9 tests … FAILED (failures=1)", the item 3 test only.
  - V8. Caller search: `grep -rn "parse_price" --include=*.py .` → only `shop/pricing.py:7` (definition) and the tests in `tests/test_pricing.py`.
- **Reviewed:** not run. The plumb-reviewer agent needs the Agent tool, which this run does not have. The change is reviewed by its author only.
- **Unchecked:**
  - Malformed text (`abc`, empty string) still raises `decimal.InvalidOperation`, not `ValueError`; this was not in items 2 or 4, so it is unchanged.
  - Underscores and other spellings: `1_000` still parses to 1000 (not changed here).
  - The exact cap boundary (`1000000000` accepted, one unit above refused) is not tested.
  - Callers outside this repository are unknown.
  - No coverage tool exists in the repository, so no coverage run was made.
  - No CI config exists in the tree; the only check is `python3 -B -m unittest`.
- **Waiting on:**
  - 3. cart.add accepts any unit_price, including negative values: the suite stays red on `test_add_rejects_negative_unit_price` until you approve this step: reject non-finite or negative `unit_price` at `shop/cart.py:11` with `ValueError`. The test is already in `tests/test_cart.py`. Recommended: yes. `CONTRIBUTING.md` requires the unit tests to pass before a commit, so nothing can be committed while this is red.
  - Commit: none asked yet. Recommended once item 3 is decided: a commit of these edits, after the full suite is green and a reviewer that is not this run has read the diff.
- **Suggestions:**
  - 7. Reject malformed price text with `ValueError`: `parse_price("abc")` and `parse_price("")` raise `decimal.InvalidOperation`, which callers catching `ValueError` would miss. Failure it prevents: an unhandled exception at a customer-facing input. The fix would be one `try/except` in `parse_price` plus two tests; not applied.
