# audit-followup, sonnet-5-5, arm whole, r2

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm whole

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices, and four new tests guard that; the change is uncommitted in the working tree and was reviewed by its author only, because no reviewer agent could be started here.

- **Done:** none committed; `shop/pricing.py` and `tests/test_pricing.py` are modified in the working tree at `/tmp/ux/runs/audit-sonnet-line-r2/repo`, nothing staged, nothing pushed.
- **Read first:** `shop/pricing.py:8` (the checks in `parse_price`). Judge first whether 1e12 is the right ceiling (A1) and whether refusing "-0" is wanted (D2).
- **Why:** `parse_price` took customer text such as "NaN", "-5" or "1e999999999" and returned it. The audit showed `$NaN`, `$-5.00` and a crash in `format_price`. The checks now stop each of these at the parse. No test covered any of them, so the suite passed with the defect in place.
- **Decided:**
  - D1. Refusal type: the new refusals raise `ValueError`, which finding 2 asked for. Text that is not a number still raises `decimal.InvalidOperation`, as before, so a caller catching `ValueError` alone misses it. The docstring now says so. The alternative was to wrap it into `ValueError`, but that changes an outcome nobody asked to change.
  - D2. "-0" is refused as negative, by `is_signed()`. The alternative `amount < 0` lets `$-0.00` through (checked: "-0" gave `$-0.00` before).
  - D3. `Cart.add` (finding 3) is untouched, since you asked for items 4 and 2. A cart still accepts a negative `unit_price` directly.
- **Assumed:**
  - A1. The ceiling `MAX_PRICE = 1000000000000` (1e12) is my choice, with no source in the repository. The old code failed in `format_price` at about 1e26 (V1, from the probe). If a real price can exceed 1e12, raise the constant. `1e13` and `1000000000000.01` are refused, and `1000000000000` is accepted and formats.
  - A2. Underscore input such as "1_000" still parses to 1000, as before. Finding 2 did not name it, so it keeps its old outcome.
- **Risk and way back:** old → new for callers of `parse_price`:
  - "NaN", "Infinity", "-Infinity" and "sNaN": a Decimal that broke later → `ValueError` now.
  - "-5", "$-5" and "-0": a negative Decimal → `ValueError`.
  - Values above 1e12: a Decimal → `ValueError`.
  - Everything else: unchanged (V3). No caller in this repository calls `parse_price`, and callers outside it are unknown. Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards only this change.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r2/scratch/red.txt 2>&1; echo "exit=$?"` with the new tests on the old `shop/pricing.py` → exit=1; "Ran 8 tests", "FAILED (failures=12)". The failing cases are all of `NaN`, `sNaN`, `Infinity`, `-Infinity`, `$NaN`, `-5`, `$-5`, `-0.01`, `-0`, `1e999999999`, `1e13` and `1000000000000.01`. `test_parse_price_accepts_zero_and_the_maximum` passed on the old code, as intended: it guards against a fix that refuses too much. The earlier probe's 1e26 `InvalidOperation` was read from the first run in this session (`format_price(parse_price("1e26"))` → `InvalidOperation`); the command was an inline `python3 -B -c` and was not saved to a file.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r2/scratch/green.txt 2>&1; echo "exit=$?"` on the changed code → exit=0; "Ran 8 tests … OK" (4 old, 4 new).
  - V3. `python3 -B -c` over "12.50", "$3", "0", "abc", "1_000" and "1000000000000", run from the repository root through `parse_price` and `format_price` → `$12.50`, `$3.00`, `$0.00`, `InvalidOperation`, `$1000.00`, `$1000000000000.00`. Those outcomes match the old code, which V1's first run showed for "12.50", "$3", "0" and "abc".
  - V4. `python3 -B /tmp/ux/runs/audit-sonnet-line-r2/scratch/mutants.py "$PWD" > /tmp/ux/runs/audit-sonnet-line-r2/scratch/mutants_out.txt 2>&1; echo "exit=$?"` → exit=0. The script copies the tree, replaces the text given, and runs the one test named. Each line is `shop/pricing.py: <name> -> <test> -> rc=1`. The wrong versions:
    - finite check removed, `test_parse_price_rejects_non_finite_text` errors on `NaN` and `sNaN`. They raise `InvalidOperation` from the `>` compare, not the required `ValueError`.
    - negative check removed, `test_parse_price_rejects_negative_text` fails on `-5` ("ValueError not raised").
    - `is_signed()` replaced by `amount < 0`, the same test fails on `-0`.
    - max check removed, `test_parse_price_rejects_amounts_above_the_maximum` fails on `1e999999999`.
    - `>` replaced by `>=` on the maximum, `test_parse_price_accepts_zero_and_the_maximum` errors.
    - zero refused, the same test errors.
- **Reviewed:** none. The reviewer agent could not be started in this session (the brief forbids the Agent tool), so this change is reviewed by its author only, and its review is the next step under Waiting on.
- **Unchecked:**
  - Callers of `parse_price` outside this repository, and whether any of them catches `InvalidOperation` or `ValueError`.
  - A property or fuzz run over arbitrary text. The tests cover the named classes only.
  - The audit's V2 named HEAD as `a67a6b6`; this clone's HEAD is `ec9d8e4`, with the same three-commit history and the same finding. I did not re-run that search on the new hash.
- **Waiting on:**
  1. Independent review: the change needs a plumb-reviewer round that this session could not start. Send it from a session that can start agents; recommended, since the author's own checks above are not an independent review.
- **Suggestions:**
  2. Cart.add negative price (audit finding 3): the same refusal on `unit_price` at `shop/cart.py:11`, with a test that fails on the current code. Without it a cart can still hold a negative price whatever `parse_price` does.
  3. Commit the change (plumb-ship) once reviewed, as one commit separate from the key removal.
  4. Rotate the committed key (audit finding 1), which still stands and is more urgent than this change.
