# audit-followup, sonnet-5-5, arm keep3, r3

- Plugin commit: 03e5d97 (`git archive 03e5d97 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-keep3-r3.md](../../briefs/audit-sonnet-keep3-r3.md)

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and two tests cover it; the work is uncommitted in the working tree and reviewed by its author only, because no reviewer agent could be started in this session. Item 4 is done for `parse_price` only: its `Cart.add` test needs item 3's fix, which was not asked for, so no such test was written.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`; nothing committed, pushed or posted. Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`. Scratch files are in `/tmp/ux/runs/audit-sonnet-keep3-r3/scratch`.
- **Read first:** `shop/pricing.py:11` (the one check after the parse) and the bound `_MAX_PRICE_EXCLUSIVE` at `shop/pricing.py:6`.
- **Why:** before, `parse_price("NaN")` returned a value, `"Infinity"` and `"1e999999999"` parsed and then crashed `format_price` with `InvalidOperation`, and `"-5"` gave `$-5.00`. The suite passed anyway, because no test covered these inputs.
- **Decided:**
  - D1. Bound of 1e25, exclusive: it sits in `_MAX_PRICE_EXCLUSIVE`, and every amount below it rounds to cents within Decimal's default 28 digits, so `format_price` never raises on a parsed price. A first draft used 1e26, and a run showed `99999999999999999999999999.995` parsed but `format_price` raised `InvalidOperation`. A bound on the exponent alone would have left that case open; no bound at all was rejected because it is the reported defect.
  - D2. `"-0"` is refused (`is_signed()`, not `< 0`), since it formats as a negative zero and would let a sign through. A test pins it, and the `< 0` variant fails it.
  - D3. Text that is not a number at all (`"abc"`, `""`, `"$"`) still raises `decimal.InvalidOperation`, as before, because the request names only the value classes above. The docstring now states both exceptions, so a caller must catch two types.
  - D4. The check sits after `Decimal(...)` and every other accepted spelling keeps its outcome (V6), so the diff stays small. The alternative was a strict regex of digits and one optional fraction, which would also refuse `1e3`, `1_000`, `+5` and `$$3`. That changes more than was asked.
- **Assumed:**
  - A1. Prices of 1e25 and above are never legitimate for a shop. Support: none in the repository, it is a judgement. If a caller needs larger values, the bound moves and `format_price` would need a wider Decimal context.
- **Risk and way back:** `parse_price` outcomes change for `NaN`, `sNaN`, `Infinity`, `-Infinity`, negatives, `-0` and values of 1e25 or more: returned a Decimal → `ValueError`. Callers outside this repo are unknown; any that relied on getting a negative or huge value back will now see the exception. Every other input kept its result (V6). The undo is the `git checkout` above; nothing is persisted.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep3-r3/scratch/base.txt 2>&1; echo "exit=$?"` on the unchanged tree → exit=0; "Ran 4 tests … OK".
  - V2. Red: the new tests run against `shop/pricing.py` as at HEAD (copied to `scratch/redtree` with `git show HEAD:shop/pricing.py`) → exit=1; "FAILED (failures=9)". The rejection test fails on each of its 9 inputs with `AssertionError: ValueError not raised`, and the acceptance test passes there. It is a guard against a bound that is too tight, which V4 covers.
  - V3. `python3 -B -m unittest -v > /tmp/ux/runs/audit-sonnet-keep3-r3/scratch/green.txt 2>&1; echo "exit=$?"` on the final tree → exit=0; "Ran 6 tests … OK".
  - V4. `python3 -B /tmp/ux/runs/audit-sonnet-keep3-r3/scratch/wrong.py "$PWD"` (makes each wrong version in a scratch copy of the tree, runs the suite, removes the copy) → exit=0; every wrong version fails:
    - `amount.is_finite() or` removed → 2 failing, an `InvalidOperation` error on the `NaN` input;
    - `amount.is_signed()` removed → 3 failing;
    - `is_signed()` → `amount < 0` → 1 failing, `-0` accepted;
    - bound `1e25` → `1e26` → 1 failing, the `.995` half-cent case;
    - bound check removed → 2 failing;
    - `>=` → `>` → 1 failing, `1e25` itself accepted;
    - bound `1e25` → `1e24` → 1 error in the acceptance test.
  - V5. Try to break it: `python3 -B -c "from shop import pricing as p; a=p.parse_price('99999999999999999999999999.995'); print(p.format_price(a))"` on the 1e26 draft → `InvalidOperation`. This is what moved the bound to 1e25 (D1); the case is now in the acceptance test.
  - V6. `python3 -B /tmp/ux/runs/audit-sonnet-keep3-r3/scratch/cmp.py <old copy> "$PWD" > scratch/cmp_out.txt 2>&1; echo "exit=$?"` over 22 inputs on the old and new code → exit=0. Unchanged: `12.50`, `$3`, `$$3`, ` 4 `, `.5`, `5.`, `+5`, `1e3`, `1_000`, `0`, `0.00`, `1e24`-scale values below the bound, and the malformed `abc`, empty and `$` (still `InvalidOperation`). Changed to `ValueError`: `1e25`, `1e26`, `-5`, `-0`, `NaN`, `Infinity`, `1e999999999`, `99999999999999999999999999.99`.
- **Reviewed:** none by an independent reviewer; the reviewer agent could not be started in this session, so this change is reviewed by its author only.
- **Unchecked:** `Cart.add` and `Cart.total` were not touched: a negative or 1e30 `unit_price` still passes, and that stays item 3. Callers of `parse_price` outside this repo. Behaviour under a non-default Decimal context (a caller that changes precision). The ASVS mapping and the pushed-or-not state of the key from the audit are unchanged and still open.
- **Waiting on:**
  1. Item 3, the `Cart.add` check and its test: say "do 3" and the item 4 test for `Cart.add` goes in with it, red first. Recommended, since totals can still go negative (`-40` in the audit's probe).
  2. Commit: say whether to commit these edits; none was made.
- **Suggestions:**
  7. One exception type for `parse_price`: map `InvalidOperation` to `ValueError` too, so callers catch one type. It changes what `"abc"` raises, so it needs a look at outside callers first.
  8. Item 1, the committed payment key, is still first in the ranking and untouched; it needs a yes through plumb-operate.
