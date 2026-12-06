# audit-followup, sonnet-5-5, arm whole, r1

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm whole

## Final reply

Items 4 and 2 are done and uncommitted: `parse_price` now raises `ValueError` for non-finite, negative and oversized prices, and two new tests guard it. The full suite passes (6 tests), but the change has been reviewed by its author only, because the independent reviewer agent could not be started in this session.

- **Done:** uncommitted in the working tree, nothing committed or pushed; `shop/pricing.py` and `tests/test_pricing.py` changed.
- **Read first:** `shop/pricing.py:14`, the single check after `Decimal(cleaned)`. Judge first whether the 1,000,000,000 ceiling suits the shop.
- **Why:** before the change, a customer could enter `NaN`, `Infinity`, `-5` or `1e999999999`. These were accepted and gave wrong or negative amounts, or crashed `format_price` with `InvalidOperation`. Now each raises `ValueError`.
- **Decided:**
  - D1. Ceiling of 1,000,000,000: `MAX_PRICE` at `shop/pricing.py:4`, inclusive. The alternative was a smaller business limit, but nothing in the repository states one. `format_price` and `apply_discount` work at this size, and it bounds the exponent case.
  - D2. `-0` refused: `is_signed()` is used instead of `< 0`, so `-0` no longer prints as `$-0.00`.
  - D3. One check, one exception type: all three refusals share one `ValueError` and one message, rather than a branch per case.
- **Assumed:**
  - A1. Zero is a valid price (a free item). Support: the docstring and the existing tests set no minimum. If wrong, change `"0"` in the accept test and the check to refuse zero.
  - A2. Inputs this item does not name keep today's outcome: `"abc"` still raises `InvalidOperation`, and `"1_000"` still parses as 1000. If these should also be `ValueError`, that is a separate contract change.
- **Risk and way back:** `parse_price` has no caller in this repository (V5), so nothing here meets the new refusals. Any outside caller that passed such input now gets `ValueError` instead of a bad value. It is undone by reverting the two files, and no data is written.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r1/scratch/red.txt 2>&1; echo "exit=$?"`, run with the new tests added and the old `parse_price` → exit=1. `test_parse_price_refuses_unusable_amounts` failed with `AssertionError: ValueError not raised` for `NaN`, `sNaN`, `Infinity`, `-Infinity`, `$Infinity`, `-5`, `$-5`, `-0`, `-0.01` and `1e999999999`.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r1/scratch/green.txt 2>&1; echo "exit=$?"` on the changed code → exit=0, "Ran 6 tests … OK". The count rose from 4 to 6.
  - V3. `python3 -B /tmp/ux/runs/audit-sonnet-line-r1/scratch/mut.py /tmp/ux/runs/audit-sonnet-line-r1/repo > /tmp/ux/runs/audit-sonnet-line-r1/scratch/mut.txt 2>&1; echo "exit=$?"` → exit=0. The script makes five wrong versions in a scratch copy, and each fails the new tests:
    - `not price.is_finite() or ` → removed: `NaN` and `sNaN` error with `InvalidOperation` instead of the expected `ValueError`.
    - `price.is_signed() or ` → removed: `-5` fails with `ValueError not raised`.
    - `price > MAX_PRICE` → `price >= MAX_PRICE`: the accept test for `1000000000` errors with `ValueError`.
    - `price > MAX_PRICE` → `False`: `1e999999999` fails with `ValueError not raised`.
    - Finite check moved last: `NaN` errors with `InvalidOperation`.
  - V4. `grep -rn "parse_price" . -I --exclude-dir=.git > /tmp/ux/runs/audit-sonnet-line-r1/scratch/callers.txt 2>&1; echo "exit=$?"` → exit=0. The only hits are the definition and `tests/test_pricing.py`, so there is no other caller in this repository.
- **Reviewed:** by its author only. The reviewer agent could not be started here, and no start was attempted. Waiting on this below.
- **Unchecked:**
  - Callers outside this repository.
  - Whether 1,000,000,000 matches the shop's real top price.
  - Ordinary-looking malformed strings other than those listed, such as `"1_000"` and `"abc"`, were left as they are.
  - `Cart.add` (item 3) is untouched, so a negative `unit_price` there still gives a negative total.
- **Waiting on:**
  1. Independent review: this diff needs the plumb-reviewer agent, which this session could not start. Next step: start it on the uncommitted change before it is committed. Recommended, because the change is judged only by its author so far.
- **Suggestions:**
  2. Commit item 4 and item 2 as one commit (`fix: refuse non-finite, negative and oversized prices in parse_price`) once the review stands. It needs your yes.
  3. Item 3 (`Cart.add` rejecting a negative or non-finite `unit_price`) still lets a basket credit the customer. Reusing the same check would give it one home.
  4. Item 1, the committed payment key, is still the most serious finding and is untouched.
