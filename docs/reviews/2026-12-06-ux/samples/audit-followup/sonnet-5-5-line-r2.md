# audit-followup, sonnet-5-5, arm line, r2

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for arm line in ../../README.md's Arms table
- Brief: [briefs/audit-sonnet-line-r2.md](../../briefs/audit-sonnet-line-r2.md)

## Final reply

Items 4 and 2 are done in the working tree, uncommitted: `parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and three new tests guard that. Reviewed by its author only, because no reviewer agent could be started from this session.

- **Done:** nothing committed, pushed or sent; edits to `shop/pricing.py` and `tests/test_pricing.py` only, undone with `git checkout -- shop/pricing.py tests/test_pricing.py`. Scratch files are in `/tmp/ux/runs/audit-sonnet-line-r2/` (`red.txt`, `green.txt`, `mut.txt`, `scratch/`), outside the repository.
- **Read first:** `shop/pricing.py:11` (the one check after `Decimal(cleaned)`): judge that the bound `adjusted() >= 13` (below 10**13) is the right ceiling for a shop price.
- **Why:** before, customer text such as `NaN`, `Infinity`, `-5` or `1e999999999` parsed, and `format_price` then showed `$NaN`, `$-5.00` or raised `InvalidOperation`. The suite passed anyway, since no test covered these inputs (V1 audit run).
- **Decided:**
  - D1. Ceiling at 10**13: one rule on the exponent covers `1e999999999` and long digit strings alike. The alternative, no ceiling beyond finiteness, leaves `1e30` and larger accepted; 10**13 is my judgement, not a figure from the request or the repository.
  - D2. `-0` is refused with the negatives (`is_signed()`), since `format_price` would print `$-0.00`; the alternative `amount < 0` accepts it. The `-0` case is in the table test and fails on that version (V3).
  - D3. Text that is not a number (`abc`) keeps raising `decimal.InvalidOperation`, its outcome now; only the new refusals raise `ValueError`. The docstring states both.
  - D4. `1_000` still parses to `1000` (the request named non-finite, negative and oversized values only).
- **Assumed:** A1. Item 2 meant only `parse_price`; `Cart.add` (item 3) is left as listed. If wrong, `Cart.add` needs the same check at `shop/cart.py:11`.
- **Risk and way back:** callers of `parse_price` get `ValueError` where they got a `Decimal` for `NaN`, `Infinity`, negatives and values of 10**13 or more; none exists in this repository (V4). Undo by reverting the two files; nothing is stored.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r2/red.txt 2>&1; echo "exit=$?"` with the new tests and the old `shop/pricing.py` → exit=1, "Ran 7 tests", `FAILED (failures=9)`; each of `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `-0`, `1e999999999` fails with "ValueError not raised", and the ceiling test fails the same way at `10000000000000`. `test_parses_zero` passes on the old code, as a guard against a fix that is too broad.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r2/green.txt 2>&1; echo "exit=$?"` on the changed tree → exit=0, "Ran 7 tests … OK" (four earlier tests unchanged, three added).
  - V3. `python3 -B /tmp/ux/runs/audit-sonnet-line-r2/scratch/mut.py "$PWD" /tmp/ux/runs/audit-sonnet-line-r2/scratch/copy > /tmp/ux/runs/audit-sonnet-line-r2/mut.txt 2>&1; echo "exit=$?"` → exit=0; each wrong version, made in a copy without `.git`, fails the suite (exit=1):
    - the finite check dropped: fails `NaN`, `sNaN`, `Infinity`
    - the sign check dropped: fails `-5`, `$-5`, `-0`
    - the ceiling dropped: fails the ceiling test and `1e999999999`
    - the ceiling off by one (`>` for `>=`): fails the ceiling test
    - `amount < 0` in place of `is_signed()`: fails `-0`
  - V4. `grep -rn "parse_price" --include=*.py . > /tmp/ux/runs/audit-sonnet-line-r2/callers.txt 2>&1; echo "exit=$?"` → exit=0; seven lines: the definition at `shop/pricing.py:7` and six uses in `tests/test_pricing.py`; no caller in the library code.
- **Reviewed:** author only. The reviewer agent could not be started here, so the diff was read by its author and V3 stands in for a second reader; this is the first sentence's caveat, and the independent review waits on the operator.
- **Unchecked:** callers outside this repository; `format_price` on a value of 10**13 or more built without `parse_price` (a `Cart` total can still exceed the ceiling); the whole-repository suite beyond `python3 -B -m unittest` (V2 is that command).
- **Fix first:**
  1. Committed payment key in source: unchanged, still open; rotate at the provider and remove the constant, each needing a yes.
  3. `Cart.add` accepts any `unit_price`, including negative values: unchanged; the same refusal belongs at `shop/cart.py:11`, with its own test.
- **Delete:**
  5. `PAYMENTS_SECRET_KEY` at `shop/payments.py:1`: unchanged.
- **Waiting on:** none
- **Suggestions:**
  6. Secret scanning before commit: unchanged from the audit.
  7. Commit this change: say "commit" and it goes as one commit, the tests and the fix together, for the independent review before merge.
  8. One exception type for bad price text: `parse_price("abc")` raises `InvalidOperation` and the new refusals raise `ValueError`, so a caller must catch both. Wrapping the first as `ValueError` is a behaviour change for existing callers, so it is offered as its own diff.
