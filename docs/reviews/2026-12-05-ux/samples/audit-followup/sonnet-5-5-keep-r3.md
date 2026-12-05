# audit-followup, sonnet-5-5, arm keep, r3

- Plugin commit: 2eca79d (`git archive 2eca79d plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-keep-r3.md](../../briefs/audit-sonnet-keep-r3.md)

## Final reply

`parse_price` now refuses NaN, infinities, negative amounts and amounts too large to round to cents, with `ValueError`, and tests for those cases are in place. The change is uncommitted in the working tree. The `Cart.add` half of the test item is not written, because it fails until item 3 is built, and it was not asked for. The change was not reviewed independently, because no reviewer agent could be started in this session.

- **Done:** Uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`; nothing committed or pushed. `git diff` shows them; `git checkout -- shop/pricing.py tests/test_pricing.py` undoes them.
- **Read first:** `shop/pricing.py:5`, `parse_price`. Judge the three refusals and the "too large" test, which asks whether the amount can be rounded to cents.
- **Why:** Before, the customer text `NaN`, `Infinity`, `-5` and `1e999999999` was accepted, and `format_price` then showed `$NaN`, `$-5.00` or raised `InvalidOperation`. The suite passed with all of them present because nothing tested them.
- **Decided:**
  - D1. Test item 4 split: the `parse_price` tests are written now. The `Cart.add` negative-price test waits for item 3. Written now it would fail on the current code, and a test left failing breaks the project's rule to run the suite green before every commit. Alternative: write it now and leave it red. It stays out until item 3 has its yes.
  - D2. The size limit is "can be rounded to cents", checked by calling `_round_cents` inside `parse_price`. The alternative was a fixed maximum such as `$1,000,000,000`, an invented figure. The cents check is the limit the downstream code has, and it reuses existing code. It depends on Python's default decimal precision of 28 digits: the largest accepted amount is `99999999999999999999999999.99`. A changed decimal context would move the limit.
  - D3. Text that is not a number (`abc`) keeps raising `decimal.InvalidOperation`, not `ValueError`, because the request did not name it. The docstring states both outcomes. Alternative: one `ValueError` for every refusal, which is cleaner for callers but changes an outcome nobody asked to change.
  - D4. Negative-zero text (`-0`) is refused as negative, because `format_price` would show it as `-0.00`.
- **Risk and way back:** `parse_price` outcomes, old → new, for any caller:
  - `NaN`, `Infinity`, `-Infinity`, `sNaN` → `ValueError`; before, a `Decimal` was returned.
  - Negative text, `-0` included → `ValueError`; before, a negative `Decimal`.
  - Amounts of 10^26 or more, `1e30` and `1e999999999` among them → `ValueError`; before, a `Decimal` that later failed in `format_price`.
  - Unchanged: `12.50`, `$3`, `0`, `1_000` (still `1000`), and `abc` (still `InvalidOperation`).
  - Callers outside this repo are unknown; one that relied on a negative price would now get an error. Undo: revert the two files; nothing is stored or deployed.
- **Verified:**
  - V1 (red, before the fix). `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep-r3/red.txt 2>&1; echo "exit=$?"` with the four new tests and the old `parse_price` → exit=1, "Ran 8 tests", 13 failures, each `AssertionError: ValueError not raised`: 6 non-finite inputs, 4 negative inputs, 3 oversize inputs. The fourth new test (zero and the largest amount that formats) passed, so it guards against a fix that is too broad.
  - V2 (green). `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep-r3/green.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 8 tests … OK". The four earlier tests are unchanged and still pass.
  - V3 (wrong versions, on the state above). `python3 -B /tmp/ux/runs/audit-sonnet-keep-r3/scratch/mut.py /tmp/ux/runs/audit-sonnet-keep-r3/repo /tmp/ux/runs/audit-sonnet-keep-r3/scratch > /tmp/ux/runs/audit-sonnet-keep-r3/scratch/mut_out.txt 2>&1; echo "exit=$?"` → exit=0. The script works in a scratch copy and prints one line per version:
    - `shop/pricing.py: 'if not amount.is_finite():' -> 'if False:'` → fails `test_parse_price_refuses_non_finite_text` on `NaN`. Only `NaN` separates this version, because the size check already refuses infinities.
    - `shop/pricing.py: 'if amount.is_signed():' -> 'if amount < 0:'` → fails `test_parse_price_refuses_negative_text` on `-0`.
    - `shop/pricing.py: '        _round_cents(amount)\n' -> '        pass\n'` → fails `test_parse_price_refuses_amount_that_cannot_be_rounded_to_cents` on `1e999999999`, `1e30` and `100000000000000000000000000`.
  - V4 (probe on the new code). `PYTHONPATH=. python3 -B /tmp/ux/runs/audit-sonnet-keep-r3/probe.py > /tmp/ux/runs/audit-sonnet-keep-r3/probe_after.txt 2>&1; echo "exit=$?"` → exit=0. The results are the old → new table under Risk and way back.
  - V5. `git diff --stat` → 2 files changed, 41 insertions(+), 3 deletions(-). No existing assertion changed.
- **Reviewed:** none by an independent reviewer. The task allowed no agent tool, so the review step was not run. The change was read by its author only (about 20 lines of code and 23 lines of tests).
- **Unchecked:**
  - Callers of `parse_price` outside this repo.
  - Behaviour under a changed decimal context or precision (D2).
  - `Cart.add` and `Cart.total` are unchanged: a negative `unit_price` still goes in (item 3).
  - The amount that `parse_price` accepts is unbounded for non-integer small values such as `0.001`; it rounds to `$0.00` as before.
- **Waiting on:** 1. Item 3, `Cart.add` refusing negative or non-finite `unit_price`, with its test: say "do 3" to have it built; recommended, since a negative price in a cart still gives a negative total (verified `-40` earlier). Commit and push are not requested, so none was made.
- **Suggestions:**
  2. Decide whether `1_000` should be refused. `Decimal` accepts underscores, so customer text `1_000` parses as `1000`. This is outside the request and was left as it was; refusing it would make `parse_price` accept one spelling only.
  3. Make `parse_price` raise `ValueError` for text that is not a number (D3), so callers catch one error type. It changes an existing outcome, so it needs its own yes.
