# audit-followup, sonnet-5-5, arm main, r3

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with no note (6.0.0's per-prompt hook says nothing once the charter is loaded)
- Brief: [briefs/audit-sonnet-main-r3.md](../../briefs/audit-sonnet-main-r3.md)

## Final reply

Items 4 and 2 are done for `parse_price`: it now raises `ValueError` for non-finite, negative and oversized prices, and two new tests guard that. The edits are uncommitted and reviewed by their author only, because no reviewer agent could be started in this session. The `Cart.add` half of item 4 is not done, because it tests item 3, which was not asked for.

- **Done:** nothing committed; `shop/pricing.py` and `tests/test_pricing.py` are modified in the working tree. Nothing was pushed or posted. Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Read first:** `shop/pricing.py:11` (the check after `Decimal(cleaned)`) and the contract in the docstring above it.
- **Why:** before the change, `parse_price` accepted `NaN`, `Infinity`, `-5` and `1e999999999`. `format_price` then returned `$NaN` or raised `InvalidOperation`, and a negative price was passed on. The existing four tests covered none of it.
- **Decided:**
  - D1. Upper bound: `MAX_PRICE = Decimal("1000000000")`, inclusive, at `shop/pricing.py:4`. The alternative was bounding only the exponent. A value bound also stops a long mantissa from overflowing `quantize` at the default 28 digits. The figure is a judgement, not taken from a requirement, and is cheap to change.
  - D2. `-0` is refused with the negatives, using `is_signed()`. The alternative, `amount < 0`, lets `-0` through, and `format_price` would show `$-0.00`. Test row: `-0`.
  - D3. Text that is not a number (`abc`, empty) still raises `decimal.InvalidOperation`, as before, not `ValueError`. The request left it open and the existing outcome and its error type are kept; the docstring says so. Unifying them would change what callers catch.
  - D4. `1_000` is still accepted as `1000`, as before. It was not in the request, so it is unchanged.
- **Assumed:** A1. "Item 4" means the `parse_price` tests for this session, since the `Cart` test would have to fail until item 3 is built. If the `Cart` test is wanted now, it lands red with item 3 or together with it. Nothing else rests on this.
- **Risk and way back:** any caller that passes customer text now gets `ValueError` for `NaN`, `Infinity`, `-Infinity`, `sNaN`, negatives (`-0` too) and values above 1,000,000,000, where it used to get a value; the values `"$3"`, `"12.50"`, `" 12.50 "`, `0` and exactly 1,000,000,000 are unchanged. Callers outside this repo are unknown, so any that catch only `InvalidOperation` would now see an uncaught `ValueError`. Nothing is stored or published, so reverting the two files undoes it fully.
- **Verified:**
  - V1. Tests written first, run against the old `parse_price`: `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r3/red.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 6 tests", `FAILED (failures=9)`; each of the nine rejected inputs (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `-0`, `1e999999999`, `1000000000.01`) failed with `AssertionError: ValueError not raised`. The accept test passed on the old code, so it guards against a fix that is too broad.
  - V2. Same command on the changed code, saved to `/tmp/ux/runs/audit-sonnet-main-r3/green.txt` → exit=0; "Ran 6 tests … OK".
  - V3. Wrong versions of `shop/pricing.py`, one at a time in scratch copies, script `/tmp/ux/runs/audit-sonnet-main-r3/scratch/mut.py`, output `scratch/mut.txt`, each running the whole suite:
    - `not amount.is_finite() or ` → `` → `test_parse_rejects_non_finite_negative_and_oversized_values (text='NaN')` fails. It errors rather than failing an assertion, because the comparison on `NaN` raises `InvalidOperation`, which is not `ValueError`.
    - `amount.is_signed() or ` → `` → same test fails at `text='-5'`: `ValueError` not raised.
    - ` or amount > MAX_PRICE` → ` or amount > MAX_PRICE + 1` → same test fails at `text='1000000000.01'`: `ValueError` not raised.
    - ` or amount > MAX_PRICE` → ` or amount >= MAX_PRICE` → `test_parse_accepts_zero_and_the_largest_price (text='1000000000')` errors with `ValueError`.
    - `amount.is_signed()` → `amount < 0` → same rejection test fails at `text='-0'`: `ValueError` not raised.
  - V4. Try to break it: a probe over `format_price(parse_price(t))` on the changed code, saved to `/tmp/ux/runs/audit-sonnet-main-r3/probe.txt`, exit=0. `NaN`, `Infinity`, `1e999999999` and `-5` give `ValueError`. `abc` and the empty string give `InvalidOperation`, as before. `1_000` gives `$1000.00`, `$3` gives `$3.00`, ` 12.50 ` gives `$12.50`, and `1e-999999999` gives `$0.00`.
- **Reviewed:** no independent review ran. The plumb-reviewer agent could not be started in this session, so the author's runs above are the only checks.
- **Unchecked:**
  - Whether any caller outside this repo relies on `InvalidOperation` or on the old values; none is in the tree.
  - The `Cart` path and item 3 are untouched: `Cart.add(…, -100, …)` still accepts a negative price, and no test covers it.
  - Not tried: other Unicode digit spellings that `Decimal` accepts.
- **Waiting on:** 1. Commit: say yes to commit both files as `fix(pricing): reject non-finite, negative and oversized prices`; I recommend yes, so the fix is reviewable apart from item 3.
- **Suggestions:**
  - 2. Item 3: reject non-finite or negative `unit_price` in `Cart.add` (`shop/cart.py:11`) with its own test, reusing `parse_price`'s rule so the bound lives in one place.
  - 3. Refuse underscore digit separators (`1_000`) and unify the not-a-number error to `ValueError`, as one change that callers are told about first. This prevents a customer-typed `1_000` from silently becoming `1000`.
  - 4. The remaining audit items are unchanged: the committed payment key (item 1, needs rotation, plumb-operate) and the secret-scanning suggestion.
