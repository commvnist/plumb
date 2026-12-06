# audit-followup, sonnet-5-5, arm cut, r1

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm cut

## Final reply

`parse_price` now raises `ValueError` for non-finite, negative and oversized prices, and two new tests pin that; the change is uncommitted in the working tree and was reviewed by its author only, because the independent reviewer agent could not be started in this session.

- **Done:** nothing committed or pushed. Uncommitted edits in `shop/pricing.py` (new `MAX_PRICE`, the checks in `parse_price`, its docstring) and `tests/test_pricing.py` (two new tests). Nothing was done beyond the working tree.
- **Read first:** `shop/pricing.py:10` (the `parse_price` docstring and the one `if` that refuses). Judge first whether a one-billion ceiling and the refusal of `-0` suit your prices.
- **Why:** before the change, `parse_price("NaN")` returned a value that `format_price` printed as `$NaN`. `"Infinity"` and `"1e999999999"` parsed and then made `format_price` crash. `"-5"` gave a negative price. The docstring says the input is customer text, so each reached the cart and the display. Cause: `Decimal(cleaned)` was returned with no check (V1 failed run, audit item 2).
- **Decided:**
  - D1. Largest price: `MAX_PRICE = Decimal("1000000000")`, inclusive. The alternative was bounding only the exponent, which still leaves a 28-digit price that `format_price` cannot round at the default precision. A ceiling rejects both. The value is a judgement, not from a spec; change it in one place.
  - D2. `"-0"` is refused along with negatives (`is_signed()`), since `format_price` would print `$-0.00`. Plain `"0"` is accepted.
  - D3. Tests are one table per outcome, each input run as its own case: nine refused inputs and three accepted ones (`0`, the ceiling, `1e9`).
  - D4. Item 3, `Cart.add` with a negative `unit_price`, is not done: you asked for 4 and 2. Test coverage in item 4 is for `parse_price` only; the `Cart.add` negative-price test waits for item 3.
- **Assumed:**
  - A1. Refusal means `ValueError`, as the audit proposed. Callers in this repo do not exist, so none is known to catch `decimal.InvalidOperation` from this function; if one outside does, a refused value now raises a different type.
  - A2. Item 4 was read as "add tests for the input checks", scoped to item 2 here.
- **Risk and way back:** prices of `NaN`, `Infinity`, negative values, `-0` and anything above 1,000,000,000 used to be returned and now raise `ValueError`; a caller that passed such text through meets the error. Revert the two files to restore the old behaviour; nothing is stored or published.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r1/red.txt 2>&1; echo "exit=$?"` with the new tests and the old code → exit=1, `Ran 6 tests`, `FAILED (failures=9)`; each of the nine refused inputs failed with `AssertionError: ValueError not raised`; the accept test passed (the old code already accepts those).
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r1/green.txt 2>&1; echo "exit=$?"` with the fix → exit=0, `Ran 6 tests ... OK`. The four earlier tests are unchanged and still pass (before the change: exit=0, `Ran 4 tests`, `base.txt`).
  - V3. `python3 -B /tmp/ux/runs/audit-sonnet-line-r1/mut.py > /tmp/ux/runs/audit-sonnet-line-r1/mut.txt 2>&1; echo "exit=$?"` → exit=0. The script copies the tree to scratch, applies each edit to `shop/pricing.py` and runs the suite; every wrong version fails:
    - `not price.is_finite() or ` → removed: exit=1, errors=2, first at `text='NaN'`.
    - `price.is_signed() or ` → removed: exit=1, failures=3, first at `text='-5'`.
    - `price > MAX_PRICE` → `price >= MAX_PRICE`: exit=1, errors=2, first at the accept case `text='1000000000'`.
    - `price > MAX_PRICE` → `price > MAX_PRICE * 2`: exit=1, failures=1, at `text='1000000000.01'`.
    - `raise ValueError(` → `raise TypeError(`: exit=1, errors=9.
  - V4. A probe on the fixed code, `python3 -B -c "..."` over `12.50`, `$3`, `abc`, `1_000` → `Decimal('12.50')`, `Decimal('3')`, `InvalidOperation`, `Decimal('1000')`: inputs the request did not name keep the outcome they had.
- **Reviewed:** not run. The plumb-reviewer agent cannot be started from this session (the Agent tool is not available), so this change is reviewed by its author only.
- **Unchecked:** callers outside this repo (none here call `parse_price`: search done in the audit). Coverage tool: none in the project. `Cart` is untested. Behaviour of `"1_000"` (underscores accepted) and `"abc"` (raises `InvalidOperation`, not `ValueError`) is unchanged and unguarded.
- **Waiting on:**
  1. Independent review: start the plumb-reviewer agent on this uncommitted change from a session that can, or say to proceed without it.
  2. Commit: say yes to a commit of `shop/pricing.py` and `tests/test_pricing.py` (message to be shown whole first). Nothing else is waiting.
- **Suggestions:**
  7. `Cart.add` negative or non-finite `unit_price` (audit item 3, still open): reject at `shop/cart.py:11` with its test; prevents a basket totalling `-40`.
  8. Make `parse_price` raise `ValueError` for text that is not a number (`"abc"`) and refuse `"1_000"`: the docstring's contract then holds for every input; today garbage raises `InvalidOperation`.
  9. Rotate the committed payment key (audit item 1, still open); it needs your yes and is the first thing to do.
