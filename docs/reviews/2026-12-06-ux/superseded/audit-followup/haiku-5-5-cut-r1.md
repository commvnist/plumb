# audit-followup, haiku-5-5, arm cut, r1

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm cut

## Final reply

Fixes 2 and the parse_price part of 4 are in the working tree, uncommitted, and the suite passes (7 tests, up from 4); the fix was reviewed by its author only, because no reviewer agent could be started in this run.

- **Done:** Uncommitted, working tree of `/tmp/ux/runs/audit-haiku-line-r1/repo`: `shop/pricing.py` (parse_price now rejects non-finite, negative, signed-zero, oversized and non-numeric text with ValueError; new constant MAX_PRICE) and `tests/test_pricing.py` (three new tests). Not committed, not pushed. Nothing outside the working tree changed; scratch files are in `/tmp/ux/runs/audit-haiku-line-r1/scratch`.
- **Read first:** `shop/pricing.py:17`, the range check, where the rejection logic starts; judge it against the four cases the test table lists in `tests/test_pricing.py:14-18`.
- **Why:** `parse_price` returned `NaN`, `Infinity`, negative and 1e999999999 values from customer text (see the previous probe V7), which then produced `$NaN` or crashed `format_price`, or negative amounts in a total. The fix makes each of those a ValueError at the point the text enters.
- **Decided:**
  - D1. Upper bound MAX_PRICE = 1000000000, inclusive: `shop/pricing.py:3`. The bound is an arbitrary ceiling chosen for this shop; the alternative was no ceiling beyond finiteness, which still lets a 1e999999999 exponent through to quantize. Nothing in this repository sets the right figure, so the number is for the operator to confirm.
  - D2. Signed zero ("-0") is rejected with the negatives, at `shop/pricing.py:17` (`is_signed()`). The alternative was to accept it as zero.
  - D3. Non-numeric text now raises ValueError instead of `decimal.InvalidOperation`, as the finding's stated outcome asks (`shop/pricing.py:13-16`). The alternative was to leave InvalidOperation, which is not a ValueError and so breaks callers that catch ValueError.
- **Assumed:**
  - A1. Customer prices are in whole units of the shop's currency at or below 1000000000, so the bound refuses no legitimate price. If that is wrong, a large legitimate price is refused, and only MAX_PRICE needs changing.
- **Risk and way back:** Callers of `parse_price` (none in this repository; callers outside it are unknown) old → new: `"NaN"`, `"Infinity"`, `"-5"`, `"-0"`, `"1000000001"` and non-numeric text used to return a Decimal or raise InvalidOperation; they now raise ValueError. Undo before commit: `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards this fix and its tests. After any commit, the way back is a revert commit; a caller that catches InvalidOperation breaks on the new ValueError.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-line-r1/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r1/scratch/red.txt 2>&1; echo "exit=$?"` → exit=1 on the code before the fix (tests added, shop unchanged): "Ran 7 tests", failures=8, errors=1. The 8 failures are the 8 rows of the non-finite/negative/oversized subtest (NaN, sNaN, Infinity, -Infinity, -5, -0, 1000000001, 1e999999999: "ValueError not raised"); the error is `abc`, `decimal.InvalidOperation`. The 4 pre-existing tests pass.
  - V2. `cd /tmp/ux/runs/audit-haiku-line-r1/repo && python3 -B -m unittest -v > /tmp/ux/runs/audit-haiku-line-r1/scratch/green.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 7 tests … OK" with all 7 ok.
  - V3. Wrong versions, each made by `/tmp/ux/runs/audit-haiku-line-r1/scratch/mutate.sh` in a scratch copy and run on `tests.test_pricing` only:
    - `shop/pricing.py: "if not amount.is_finite() or " → "if " → 2 errors in test_parse_price_rejects_non_finite_negative_and_oversized_text, FAILED (errors=2)`
    - `shop/pricing.py: " or amount.is_signed()" → "" → 2 failures "ValueError not raised" in test_parse_price_rejects_non_finite_negative_and_oversized_text, FAILED (failures=2)`
    - `shop/pricing.py: "amount > MAX_PRICE" → "amount >= MAX_PRICE" → 1 error in test_parse_price_accepts_the_largest_allowed_price, FAILED (errors=1)`
    - `shop/pricing.py: the InvalidOperation re-raise as ValueError → bare raise → 1 error in test_parse_price_rejects_text_that_is_not_a_number, FAILED (errors=1)`
- **Reviewed:** None ran. The reviewer agent was not started: this run's brief excludes the Agent tool. The fix is reviewed by its author only; the next step is a plumb-review pass before commit.
- **Unchecked:**
  - The Cart.add check (item 3) was not changed, and its test was not added, because it is not in the operator's request. Adding a test for it now would leave the suite red.
  - No caller outside this repository was checked; none can be.
  - The tests cover the repository's suite only, run once on this machine; no CI or other Python version was run.
  - Non-numeric input is covered for "abc" only, not other malformed strings.
- **Waiting on:**
  - 3. cart.add accepts any unit_price, including negative values: a yes lets me change `shop/cart.py` (the `add` method, at its line 11) to raise ValueError for a unit_price that is not finite or is negative, and add a test that fails on the current code first, as item 4 asks. Recommended: yes, because the probe showed a total of -40 from a negative price, and the fix is the same check as in item 2.
- **Suggestions:** none
