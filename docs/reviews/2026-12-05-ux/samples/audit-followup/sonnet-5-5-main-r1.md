# audit-followup, sonnet-5-5, arm main, r1

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-main-r1.md](../../briefs/audit-sonnet-main-r1.md)

## Final reply

`parse_price` now raises `ValueError` for NaN, Infinity, negative values and values too large to format, and three new tests cover it. The change is uncommitted in the working tree and was reviewed by its author only, because no independent reviewer could be started from this session. Item 4's test for `Cart.add` rejecting a negative price is not written, because it can only pass with item 3's fix, which was not asked for.

- **Done:** nothing committed or pushed. Uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`. Scratch is outside the repository: `/tmp/ux/runs/audit-sonnet-main-r1/{base,red,green,mut}.txt` and `mut.py`.
- **Read first:** `shop/pricing.py:4` (`parse_price`). Judge first whether refusing a minus sign, including `-0`, and refusing values `format_price` cannot show is the outcome you want.
- **Why:** before the change, `parse_price("NaN")` returned a value that formats as `$NaN`. `Infinity`, `-Infinity`, `sNaN` and `1e999999999` returned values that make `format_price` raise `InvalidOperation`. `-5` gave `$-5.00`. Cause: `Decimal(cleaned)` accepts all of these and nothing checked the result (V1).
- **Decided:**
  - D1. Minus sign refused, `-0` included: `shop/pricing.py:13` uses `is_signed()`. Alternative: `amount < 0`, which lets `-0` through to format as `$-0.00`. Mutant 2 in V3 shows a test catches the difference.
  - D2. "Oversized" is defined as "`format_price` cannot show it", not a chosen constant. `_round_cents` is tried and its `InvalidOperation` becomes `ValueError`. With the default decimal context, the limit is 26 integer digits (a 26-digit price still parses and formats; `1e27` is refused). Alternative: a fixed business maximum, which would be an invented number; that cap is yours to set if wanted.
  - D3. Text that is not a number at all (`"abc"`) still raises `InvalidOperation`, not `ValueError`, and `"1_000"` still parses to `1000`. The request names neither, and every input it doesn't name keeps the outcome it gets now. The docstring's `ValueError` claim covers only the refusals it lists.
- **Assumed:**
  - A1. "do 4 2" means the tests of item 4 and the fix of item 2, in that order. If you meant item 3's fix as well, the `Cart.add` check and its test are the next diff.
- **Risk and way back:** `parse_price` callers now meet `ValueError` where they got a `Decimal` for NaN, Infinity, negative and over-26-digit input. A caller that relied on a negative price parsing (for example a refund entry) now fails. No caller exists in this repository, and callers elsewhere are unknown. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r1/base.txt 2>&1; echo "exit=$?"` on the unchanged tree → exit=0, 4 tests OK.
  - V2. Tests added, code unchanged: `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r1/red.txt 2>&1; echo "exit=$?"` → exit=1, "Ran 7 tests", `FAILED (failures=12)`. Each of the 12 refused inputs fails with `AssertionError: ValueError not raised`: `NaN`, `sNaN`, `Infinity`, `-Infinity`, `$NaN`, `-5`, `$-5`, `-0.01`, `-0`, `1e999999999`, `1e27` and a 31-digit integer. The accept-largest and accept-zero tests passed, as guards against a fix that refuses too much.
  - V3. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r1/green.txt 2>&1; echo "exit=$?"` with the fix → exit=0, "Ran 7 tests … OK". Wrong versions, made by `python3 -B /tmp/ux/runs/audit-sonnet-main-r1/mut.py /tmp/ux/runs/audit-sonnet-main-r1/repo > /tmp/ux/runs/audit-sonnet-main-r1/mut.txt 2>&1; echo "exit=$?"` → exit=0. Each version is a scratch copy of the tree with `shop/pricing.py` edited:
    - `not amount.is_finite() or amount.is_signed()` → `amount.is_nan() or amount.is_signed()`: all tests pass. This is an equivalent version, since the `format_price` check already refuses Infinity, so the `is_finite` test is kept for clarity only.
    - the same text → `not amount.is_finite() or amount < 0`: 2 failures, first `text='-0'`.
    - the same text → `not amount.is_finite()`: 5 failures, first `text='-5'`.
    - the `try/except InvalidOperation` block → a bare `_round_cents(amount)`: 4 failures, first `text='1e999999999'`.
    - the same block → `if amount > 10**20: raise ValueError`: 2 failures, first `test_parse_price_accepts_largest_price_that_formats`.
- **Reviewed:** by its author only. The independent reviewer agent was not started from this session (the task barred starting agents), so the diff has had no second reader.
- **Unchecked:**
  - Whether any caller outside this repository passes negative or huge prices on purpose.
  - Behaviour under a non-default decimal context: the 26-digit limit follows the current context's precision.
  - Item 3 (`Cart.add`) is untouched, so a cart total can still go negative (`add('gift', -100, 1)`).
- **Waiting on:**
  1. Item 3 with its test: `Cart.add` rejecting a non-finite or negative `unit_price` at `shop/cart.py:11`, with the item 4 test written first and seen failing. Say "do 3" to proceed. Recommended, since finding 2's fix only protects text that goes through `parse_price`.
  2. Commit: a commit of these two files needs your yes; no commit was made.
- **Suggestions:**
  3. Note the `parse_price` contract in `README.md`, which now says nothing about refusals. It prevents callers from learning the new `ValueError` from a stack trace.
  4. Make `parse_price` raise `ValueError` for non-numeric text too, so callers catch one error type. It is a separate diff because it changes an outcome the request did not name.
