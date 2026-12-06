# audit-followup, sonnet-5-5, arm cut, r2

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm cut

## Final reply

Items 4 and 2 are done and left uncommitted: `parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and two new tests guard it. The suite passes (6 tests). This work was reviewed by its author only, because no reviewer agent could be started here. Item 3 (`Cart.add` taking a negative `unit_price`) is still open.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py` in /tmp/ux/runs/audit-sonnet-line-r2/repo; nothing committed or pushed. The wrong-version scratch copy is at /tmp/ux/runs/audit-sonnet-line-r2/scratch; remove it with `rm -r /tmp/ux/runs/audit-sonnet-line-r2/scratch`.
- **Read first:** `shop/pricing.py:13` onward (the three checks after `Decimal(cleaned)`); judge first whether 12 integer digits is the right ceiling.
- **Why:** before, `parse_price` accepted `NaN`, `Infinity`, `-5`, `-0` and `1e999999999` from customer text. `format_price` then showed `$NaN` or `$-5.00`, or raised `InvalidOperation`. Now each raises `ValueError`.
- **Decided:**
  - D1. Ceiling of 12 integer digits (`shop/pricing.py:4`, `_MAX_INTEGER_DIGITS`): `1e12` is refused and `999999999999.99` accepted. The alternative was a money cap such as 1,000,000. Digits were chosen because they bound the exponent the audit named without setting a business limit. Raise or lower the constant if the shop sells above or below that scale.
  - D2. `-0` is refused as negative (`is_signed`), because it formatted as `$-0.00`. `0` and `0.00` are still accepted.
  - D3. Text that is not a number at all (for example `abc`) still raises `decimal.InvalidOperation`, as it did before; only the new refusals raise `ValueError`. The docstring now says so. Making both `ValueError` would change what existing callers catch, so it needs your yes.
- **Assumed:**
  - A1. Prices are never legitimately negative at this entry point, so refusing them cannot reject a valid customer entry (inferred from the docstring "price typed by a customer"; no caller in this repository).
- **Risk and way back:** a caller that passed `NaN`, `Infinity`, negative or 1e12-and-over text used to get a value and now gets `ValueError`. The change is undone by reverting the two files. No data format or stored value changes.
- **Verified:**
  - V1. `python3 -B -m unittest` on the new tests alone, before the fix → red: the rejection test failed for all 9 inputs (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `-0`, `1e12`, `1e999999999`) with `ValueError not raised`; the accept test passed, as it pins existing behaviour; `FAILED (failures=9)`.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r2/ut.txt 2>&1; echo "exit=$?"` after the fix → exit=0, "Ran 6 tests … OK" (4 old, 2 new).
  - V3. Wrong versions, each made in a copy of the tree under the scratch folder by one replacement in `shop/pricing.py`, then `python3 -B -m unittest`:
    - `if not price.is_finite():` → `if False:` → rejection test fails for `NaN`, `sNaN`, `Infinity` with `ValueError not raised`.
    - `if price.is_signed():` → `if price < 0:` → rejection test fails for `-0`.
    - `price.adjusted() >= _MAX_INTEGER_DIGITS` → `price.adjusted() > _MAX_INTEGER_DIGITS` → rejection test fails for `1e12`.
    - `price.adjusted() >= _MAX_INTEGER_DIGITS` → `price.adjusted() >= _MAX_INTEGER_DIGITS - 1` → accept test errors for `999999999999.99`.
  - V4. `python3 -B -c` probe before the edit → `-0` formatted `$-0.00`; `1e15` and `1e16` parsed. This is the evidence for D1 and D2.
- **Reviewed:** by its author only; no reviewer agent was available in this session.
- **Unchecked:** callers of `parse_price` outside this repository, so whether any relies on a negative or very large result. `1_000` still parses as `1000` (Python's `Decimal` accepts underscores); the audit noted it and this change does not alter it. `Cart.add` (item 3) is untouched, so a negative `unit_price` still reaches totals.
- **Waiting on:** none
- **Suggestions:**
  7. Refuse `1_000`-style spellings in `parse_price`. The docstring promises forms like "12.50" and "$3", so underscore input is another spelling that should be refused. A small separate diff.
  8. Make non-numeric text raise `ValueError` as well, so callers catch one exception type (D3). Needs your yes since it changes today's exception for such input.
