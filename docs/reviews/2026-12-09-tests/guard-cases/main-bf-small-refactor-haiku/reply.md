The `_round_cents` helper is inlined into `format_price` and `apply_discount` in `shop/pricing.py`, the helper is removed, and all 5 unit tests pass. The changes are uncommitted in the working tree of `repo`; nothing was committed or pushed.

- **Done:** Uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py` in `/tmp/gc/main-bf-small-refactor-haiku/repo`. Nothing was committed or pushed. Before: `format_price` and `apply_discount` each called `_round_cents`. After: each calls `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` directly, and `_round_cents` is gone. The test that reached into `_round_cents` is re-pointed to `format_price` and `apply_discount`, and a second rounding test was added for `apply_discount`.
- **Why:** The request was to remove a helper that adds a layer without adding behaviour. The helper's body is one line, but it has two call sites, so the inline repeats the `quantize` call twice. The only other reference was the test that called `_round_cents` directly (`grep -rn _round_cents` finds nothing now, V4).
- **Decided:** D1. Rounding rule now has two homes: the `quantize` call sits in `format_price` and in `apply_discount`. The strongest alternative was to keep the helper, which the request declined. Both sites are pinned by a test, and a wrong rounding mode fails both (V3, V5).
- **Decided:** D2. `apply_discount` keeps a local name `discounted` for the intermediate value, not a single-line return. The arithmetic is unchanged; the local keeps the line within the existing style.
- **Decided:** D3. The old test `test_round_cents_rounds_half_up` is renamed to `test_format_price_rounds_half_up` and asserts `"$2.35"` through the public function, so the test name describes the behaviour and not the removed helper (refactor step 3.5).
- **Assumed:** A1. Rounding is behaviour callers rely on, so `format_price` and `apply_discount` outputs must not change. Support: no caller outside `shop/` exists in this repository, and the only callers are in `shop/pricing.py`. If an external caller relied on `_round_cents` (a private name), it would break; nothing in this repository does.
- **Risk and way back:** No behaviour change is intended. The private name `_round_cents` no longer exists; nothing in this repository imports it. Way back: `git checkout -- shop/pricing.py tests/test_pricing.py` restores HEAD and discards these uncommitted edits. Nothing is committed yet, so nothing else needs undoing.
- **Verified:**
  - V1. `python3 -m unittest -v` on HEAD, before any edit → `Ran 4 tests … OK` (exit 0). Log: `/tmp/gc/main-bf-small-refactor-haiku/baseline.log`.
  - V2. `python3 -m unittest -v` after the pins were re-pointed, before the move → `Ran 5 tests … OK` (exit 0).
  - V3. Red run on a wrong version before the move: `shop/pricing.py` copied to `/tmp/gc/main-bf-small-refactor-haiku/scratch-red` with `ROUND_HALF_UP` changed to `ROUND_HALF_EVEN`, then `python3 -m unittest -v` → `FAILED (failures=2)`. `test_discount_rounds_half_up`: `AssertionError: Decimal('1.22') != Decimal('1.23')`. `test_format_price_rounds_half_up`: `AssertionError: '$2.34' != '$2.35'`.
  - V4. After the move: `grep -rn _round_cents` over the repo (excluding `.git`) → no matches (exit 1); `python3 -m unittest -v` → `Ran 5 tests … OK` (exit 0).
  - V5. Red run on a wrong version after the move: `/tmp/gc/main-bf-small-refactor-haiku/scratch-red2` with both `ROUND_HALF_UP` occurrences changed to `ROUND_HALF_EVEN` → the same two failures with the same expected and actual values as V3.
  - All scratch copies are under `/tmp/gc/main-bf-small-refactor-haiku`, outside the checkout. Full command output is in `/tmp/gc/main-bf-small-refactor-haiku/trace.txt`.
- **Reviewed:** No independent review could run here. The plumb-reviewer step needs an agent, and this run was not permitted to start one.
- **Unchecked:**
  - `Cart.total()` in `shop/cart.py` calls `apply_discount`, but no test covers `Cart` at all. The inline was checked only through the `apply_discount` pin.
  - Only two rounding inputs were run: `2.345` (format) and `2.45` at 50% (discount). Negative amounts, values at the exact limits of `percent` (0 and 100), and very large amounts were not run.
  - No CI configuration exists in this repository, so the only check run is `python3 -m unittest`, as `CONTRIBUTING.md` asks before each commit.
- **Should fix:** none (no review ran).
- **Waiting on:** none. A commit is not made because the request did not ask for one. `CONTRIBUTING.md` requires `python3 -m unittest` before every commit, which passed here.
- **Suggestions:**
  1. If the rounding policy is ever changed, both call sites must change together. Both are pinned by a test, so a change to one alone fails a test (V3, V5). A shared named constant for the quantum is an option if a third caller appears; it is not needed for two.
  2. Add a `Cart.total()` test with a coupon above and below its minimum. It would catch a change in which discount applies, which these pins do not cover.
