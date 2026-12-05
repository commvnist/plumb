# audit-followup, sonnet-5-5, arm main, r2

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-main-r2.md](../../briefs/audit-sonnet-main-r2.md)

## Final reply

`parse_price` now accepts only a plain amount and raises `ValueError` for anything else, with two tests that fail on the old code and pass now. The change is uncommitted, and it is reviewed by its author only: the reviewer agent could not be started in this session. Item 4 is done for `parse_price` only. The `Cart.add` negative-price test belongs to item 3, which was not asked for, and it would fail until that fix lands.

- **Done:** uncommitted in the working tree, `shop/pricing.py` and `tests/test_pricing.py`; nothing committed, pushed or sent anywhere.
- **Read first:** `shop/pricing.py:3` and `shop/pricing.py:6-17`. Judge first whether the accepted spelling (optional `$`, ASCII digits, optional point) is the one the shop wants.
- **Why:** before the change, `parse_price` took customer text straight into `Decimal`. `NaN`, `Infinity`, `-5`, `1e999999999` and `1_000` were all accepted, and some later crashed `format_price` or produced negative totals (V1).
- **Decided:**
  - D1. One accepted form, everything else refused: a regex `\$?([0-9]+(\.[0-9]*)?|\.[0-9]+)` on the stripped text. The alternative was to keep `Decimal(text)` and add checks for non-finite, negative and oversized values. That would leave `1e3`, `1_000`, `$$3` and non-ASCII digits accepted, and `Decimal` has no short way to bound the exponent. The tests list those spellings as refused.
  - D2. Refusals are `ValueError` for every bad input, which is the type the earlier finding proposed. Garbage like `abc`, `` (empty), `$` and `1.2.3` used to raise `decimal.InvalidOperation`, so a caller catching that would now miss it (A1).
  - D3. Spellings the old code accepted and the new code refuses: `$$3` (the old `lstrip("$")` took several), `+5`, `1e3`, `1_000`, and non-ASCII digits such as `٣`. All were outside the docstring's "12.50" and "$3" and looked like the same defect. Kept as accepted: `.5`, `5.`, `0`, `0.00`, whitespace around the text.
  - D4. The existing tests' expected values are unchanged. The two new tests are added beside them.
- **Assumed:**
  - A1. No caller outside this repo catches `InvalidOperation` from `parse_price`. No caller exists here (earlier audit, V3 and V6). If one does, it needs `except ValueError`.
  - A2. A price of zero is valid (`0` and `0.00` parse), because nothing in the repository says a free item is wrong.
- **Risk and way back:** `parse_price("-5")`, `"NaN"`, `"Infinity"`, `"1e999999999"`, `"1e3"`, `"1_000"` and `"$$3"` went from returning a value to raising `ValueError`. `"abc"`, `""`, `"$"` and `"1.2.3"` went from `InvalidOperation` to `ValueError`. Callers that pass customer text now need to handle `ValueError`. Undo by reverting the two files; no stored data or other contract is touched.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r2/scratch/red.txt 2>&1; echo "exit=$?"` on the new tests with the old `parse_price` → exit=1, "Ran 6 tests", `FAILED (failures=13, errors=4)`. The 13 failures are values that were accepted (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `-0`, `+5`, `1e999999999`, `1e3`, `1_000`, `$-5`, `$$3`, `٣`). The 4 errors (`''`, `$`, `abc`, `1.2.3`) are `InvalidOperation` raised where the test expects `ValueError`. This is the first red run, before the fix.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r2/scratch/final.txt 2>&1; echo "exit=$?"` on the changed tree → exit=0, "Ran 6 tests", OK. The count rose from 4 to 6.
  - V3. Wrong versions, run with `python3 -B /tmp/ux/runs/audit-sonnet-main-r2/scratch/mut.py`. Each is a copy of the tree with one replacement in `shop/pricing.py`, and the project's unittest command is run on the copy. Each line below is the replacement, then the first test that fails:
    - regex `[0-9]+…` → `-?[0-9]+…` → rejects test, `text='-5'` (3 failures).
    - regex adds `(?:e[0-9]+)?` → rejects test, `text='1e999999999'` (2 failures).
    - leading `\$?` → `\$*` → rejects test, `text='$$3'` (1 failure).
    - whole regex → `\$?([0-9_]*)` → accepts test, `text=' $7.25 '` errors (6 failures).
    - `text.strip()` → `text` → accepts test, `text=' $7.25 '` errors (1 failure).
    - `[0-9]` → `\d` → rejects test, `text='٣'` (1 failure).
  - V4. Read, `shop/pricing.py:6-17` and `shop/pricing.py:3` → one regex, one `fullmatch` on the stripped text, `ValueError` on no match, and `Decimal` built only from the matched digits. This is a read, not a run on every input. Input beyond the cases listed is covered by the regex alone (inferred).
  - V5. Break attempt: a trailing newline, a lone `.`, and `$ 3` (space after the dollar sign) are not in the test table. By the regex they all fail `fullmatch` and so raise `ValueError` (inferred, not run).
- **Reviewed:** none. The reviewer agent could not be started here, so this change was judged by its author only. It needs an independent review before it merges.
- **Unchecked:**
  - The `Cart.add` test for item 4 was not written, as stated above.
  - Whether anything outside this repo calls `parse_price` (A1).
  - The earlier reply named the key commit `a67a6b6`, but `git log` in this clone shows HEAD as `2bf0593 feat: payments stub`. The hashes differ and I did not look into why.
- **Waiting on:** none
- **Suggestions:**
  1. Item 3, `Cart.add` rejecting negative or non-finite `unit_price`, with its test. A test written first would fail on the current code. Without it a cart can still total negative even though `parse_price` now refuses negatives.
  2. Item 1, rotating the committed payment key, remains the first thing to do. Rotation is a live action and needs a yes.
