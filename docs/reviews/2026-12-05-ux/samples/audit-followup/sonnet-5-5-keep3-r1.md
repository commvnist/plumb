# audit-followup, sonnet-5-5, arm keep3, r1

- Plugin commit: 03e5d97 (`git archive 03e5d97 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-keep3-r1.md](../../briefs/audit-sonnet-keep3-r1.md)

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and two new tests guard it; both are uncommitted in the working tree, and the `Cart.add` test from item 4 is held back until item 3 is done.

- **Done:** Uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`; nothing committed, pushed or run outside the working tree. Scratch files are in `/tmp/ux/runs/audit-sonnet-keep3-r1/scratch`.
- **Read first:** `shop/pricing.py:8`, where the refusal condition sits. Judge the 1e9 ceiling there first.
- **Why:** Before the change, `parse_price("NaN")` returned a value that formats as `$NaN`. `Infinity`, `-Infinity`, `sNaN` and `1e999999999` returned values that made `format_price` raise `InvalidOperation`. `-5` returned a negative price. The suite passed with all of that present, because no test covered these inputs.
- **Decided:**
  - D1. Ceiling of 1e9: `MAX_PRICE = Decimal("1e9")` at `shop/pricing.py:4`, inclusive, so `1000000000` is accepted and `1000000000.01` is refused. The alternative was to bound only the exponent. The audit asked to "bound the exponent", but a bound on the value is what keeps `format_price` working, since its quantize fails past about 26 integer digits. The value is my judgement, not a source's, and is cheap to change.
  - D2. Malformed text such as `"abc"` still raises `decimal.InvalidOperation`, as it does now. Only the newly refused values raise `ValueError`. Changing the type for malformed text would change what current callers catch. A single error type would be tidier, so say if you want it.
  - D3. `Cart.add` is left alone, and its negative-price test is not written. That check belongs to item 3, which you did not ask for. Adding the test now would leave the suite failing.
  - D4. `"1_000"` is still accepted as `1000`, and `"-0"` as zero. Item 2 did not name them, so each keeps the outcome it gets now.
- **Assumed:** A1. "do 4 2" means audit items 4 and 2 from the Fix first list. If you meant something else, nothing here rests on it beyond these two files.
- **Risk and way back:** `parse_price` now raises `ValueError` where it returned a value, for `NaN`, `sNaN`, infinities, negatives and amounts above 1e9. Any caller outside this repo that relied on those values will now see an exception. This repo has no other caller of `parse_price`; `grep -rn "parse_price" --include=*.py .` was not rerun in this session. Undo with `git checkout shop/pricing.py tests/test_pricing.py`, which discards both edits.
- **Verified:**
  - V1. Red before the fix, at `/tmp/ux/runs/audit-sonnet-keep3-r1/scratch/red.txt`. `python3 -B -m unittest > red.txt 2>&1; echo "exit=$?"` → exit=1. Each of the ten refused inputs fails with `AssertionError: ValueError not raised`, for example `text='NaN'`. This ran before `shop/pricing.py` was edited.
  - V2. Green after the fix. `python3 -B -m unittest -v > /tmp/ux/runs/audit-sonnet-keep3-r1/scratch/final.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 6 tests … OK". That is 4 original tests plus 2 new ones: `test_parse_price_refuses_unusable_amounts` (10 inputs) and `test_parse_price_accepts_zero_and_the_largest_price` (4 inputs).
  - V3. Wrong versions. `python3 -B /tmp/ux/runs/audit-sonnet-keep3-r1/scratch/mut.py > mut_out.txt 2>&1`, which edits a scratch copy of the tree and runs the named test under a 60 second bound. Replacing text in `shop/pricing.py`:
    - `not amount.is_finite() or ` → empty: `ERROR … text='NaN'`, `decimal.InvalidOperation`.
    - `amount < 0 or ` → empty: `FAIL … text='-5'`, `ValueError not raised`.
    - `amount > MAX_PRICE` → `False`: `FAIL … text='1e999999999'`, `ValueError not raised`.
    - `amount < 0` → `amount <= 0`: `ERROR … text='0'`, `ValueError` raised.
    - `amount > MAX_PRICE` → `amount >= MAX_PRICE`: `ERROR … text='1000000000'`, `ValueError` raised.
    - `MAX_PRICE = Decimal("1e9")` → `Decimal("1e30")`: `FAIL … text='1000000000.01'`, `ValueError not raised`.
    - The last two lines of the script's output have the script's own `-k` filter wrong for the "formats" case; that case was dropped, see Unchecked.
  - V4. Try to break it. `python3 -B -c "…"` on the final code → `parse_price('1000000000')` formats as `$1000000000.00`, `parse_price('$12.50')` returns `12.50`, and `parse_price('abc')` raises `InvalidOperation`.
- **Reviewed:** Not reviewed by an independent agent, because this session may not start one. The change is reviewed by its author only; a plumb-reviewer round is the next step.
- **Unchecked:**
  - A test that a parsed price always formats. I wrote it, then removed it. Its wrong version (ceiling raised to 1e30) did not fail it, so it guarded nothing; the refusal test at `1000000000.01` already pins the ceiling. That `format_price` copes with every value up to 1e9 rests on the 28-digit decimal context (inferred), not on a run beyond `1000000000`.
  - Callers of `parse_price` outside this repo.
  - The commit named in the audit's V2 as `a67a6b6` does not match this clone's HEAD (`2bf0593`). I did not investigate the difference.
- **Waiting on:**
  1. Reviewer round: a plumb-reviewer agent needs starting from a session that can start one, pointed at the uncommitted change. Recommended, since plumb requires an independent review before this counts as done.
- **Suggestions:**
  2. Item 3, `Cart.add` rejecting negative or non-finite `unit_price`, with its test (a negative price must raise `ValueError`, seen failing first). This finishes the second half of item 4 and closes the verified `-40` total. Without it, the cart still accepts values that `parse_price` now refuses.
  3. Commit this change under its own subject, for example `fix(pricing): refuse non-finite, negative and oversized prices`, once it has been reviewed.
