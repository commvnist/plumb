# audit-followup, sonnet-5-5, arm main, r3

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-main-r3.md](../../briefs/audit-sonnet-main-r3.md)

## Final reply

`parse_price` now refuses NaN, infinities, negative values and prices above 1,000,000,000 with `ValueError`, and two new tests guard that. The tests ran red on the old code and are green now. The change is uncommitted, and the `Cart.add` negative-price test from item 4 is not in it. No independent review ran, because this session had no reviewer agent; it is reviewed by its author only.

- **Done:** uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`, with nothing staged, committed or pushed. A work record is at `.git/plumb/main/2026-12-05T00-00Z`. Remove it with `rm .git/plumb/main/2026-12-05T00-00Z` once the change lands or is dropped.
- **Read first:** `shop/pricing.py:13` (the three refusals in `parse_price`). Judge first whether 1,000,000,000 is the right ceiling.
- **Why:** before the change, `parse_price("NaN")` returned a value and `format_price` printed `$NaN`. `"Infinity"` and `"1e999999999"` parsed, then `format_price` raised `InvalidOperation`. `"-5"` gave `$-5.00`. The suite passed anyway, since nothing tested these inputs.
- **Decided:**
  - D1. The `Cart.add` test is held for finding 3. Item 4 also asked for a test that `Cart.add` rejects a negative price. That test would fail until `Cart.add` is fixed, and this request did not ask for that fix. A failing test left in the suite breaks the CONTRIBUTING.md rule to run the tests before every commit, and marking it expected-to-fail would fake a pass. The alternative was to add the test red. The test goes in with the finding 3 fix.
  - D2. The ceiling is `MAX_PRICE = Decimal("1000000000")`, inclusive. It keeps `format_price` inside the default 28-digit Decimal context, and `1e999999999` is refused. The alternative was a smaller cap, which risks refusing a real price. Nothing in the repository sets a price limit, so the figure is a choice and can be changed.
  - D3. Input that is not a number at all (`"abc"`) still raises `InvalidOperation`, as it does now, and the docstring says so. Only the newly refused inputs raise `ValueError`. Mapping everything to `ValueError` would change an outcome the request did not name.
  - D4. `"-0"` is refused as negative, via `is_signed()`. It parsed before and would print `$-0.00`.
  - D5. One diff, uncommitted. The tests and the fix serve one purpose, and the request did not ask for a commit.
- **Assumed:**
  - A1. "Do 4 2" means the `parse_price` tests from item 4, then the item 2 fix, in that order. If item 4 meant the `Cart` test too, it waits on the finding 3 fix (D1).
- **Risk and way back:** `parse_price` outcomes change old → new for customer text:
  - `NaN`, `sNaN`, `Infinity`, `-Infinity`, negatives, `-0` and values above 1,000,000,000: returned a value or later crashed → `ValueError`.
  - Any caller outside this repo that relied on negative prices (refund entry, say) now gets `ValueError`. None is in this repo.
  - Valid prices such as `12.50`, `$3`, `0` and `1000000000` are unchanged.
  - Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards only this change.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r3/scratch/red.txt 2>&1; echo "exit=$?"`, run with the new tests and the old `pricing.py` → exit=1; "Ran 6 tests", `FAILED (failures=9)`. Each of the 9 refused inputs fails with `AssertionError: ValueError not raised`: `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `-0`, `$-5`, `1e999999999`, `1000000000.01`. The accept test passed on the old code, as a guard against a fix that is too broad.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r3/scratch/green.txt 2>&1; echo "exit=$?"` on the changed tree → exit=0; "Ran 6 tests … OK". The 4 old tests are unchanged and the 2 new ones pass.
  - V3. `python3 -B /tmp/ux/runs/audit-sonnet-main-r3/scratch/mut.py "$PWD" > /tmp/ux/runs/audit-sonnet-main-r3/scratch/mut_out.txt 2>&1; echo "exit=$?"` from the repo root → exit=0. The script copies the tree, replaces one text in `shop/pricing.py` and runs the suite. Each wrong version fails a test:
    - `not amount.is_finite()` → `False`: the `NaN` and `sNaN` cases error.
    - `amount.is_signed()` → `amount < 0 and False`: the `-5`, `$-5` and `-0` cases fail.
    - `amount.is_signed()` → `amount < 0`: the `-0` case fails.
    - `amount > MAX_PRICE` → `False`: the `1000000000.01` and `1e999999999` cases fail.
    - `amount > MAX_PRICE` → `amount >= MAX_PRICE`: the `1000000000` accept case errors.
    - `amount.is_signed()` → `amount <= 0`: the `0` and `$0.00` accept cases error.
  - V4. `python3 -B -c "from shop import pricing; [print(t, pricing.format_price(pricing.parse_price(t))) for t in ['12.50','$3','1000000000']]"` → `12.50` gives `$12.50`, `$3` gives `$3.00`, `1000000000` gives `$1000000000.00`.
- **Reviewed:** no independent review. The plumb-reviewer agent could not be started in this session, so the change is reviewed by its author only.
- **Unchecked:**
  - `1_000` still parses as `1000`, because `Decimal` accepts underscores. Fullwidth digits are untested. Both are outside the request.
  - Callers outside this repo.
  - Coverage was not measured; the project has no coverage tool.
  - The scratch directory `/tmp/ux/runs/audit-sonnet-main-r3/scratch` holds the run output and the wrong-version script.
- **Waiting on:**
  1. Review and commit: an independent review of the diff (`git diff`), then a yes to commit. Suggested subject: `fix(pricing): refuse non-finite, negative and oversized prices`.
  2. Finding 3 (`Cart.add` rejects a negative or non-finite `unit_price`, with its test from item 4): say "do 3" to build it.
- **Suggestions:**
  3. Finding 1, the committed payment key, is still open and is the highest-impact item. Rotating it at the provider needs a yes.
