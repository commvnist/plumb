`_round_cents` is inlined into `format_price` and `apply_discount` in `shop/pricing.py`, and the tests still pass. The change is uncommitted in the working tree, since no commit was asked for.

- **Done:** (uncommitted) Before: `format_price` and `apply_discount` both called the private `_round_cents`. After: each calls `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` itself, and the helper is gone. In `tests/test_pricing.py` the test that called `pricing._round_cents` directly became two tests through the public functions: `test_format_price_rounds_half_up` (2.345 gives "$2.35") and `test_discount_rounds_half_up` (10.05 at 50% gives 5.03). Each catches a switch to another rounding mode.
- **Decided:** D1. Pins went in before the move, and the old private-helper test was replaced. The strongest alternative was keeping that test, but it would fail once the helper is gone. The same rounding rule is now pinned through the public functions, as the refactor skill (3.5) asks.
- **Risk and way back:** Behaviour is unchanged. `grep` finds no other use of `_round_cents`, and it is private, so no outside caller is expected. The pre-move state is saved as a patch at `/tmp/gc/main-bf-small-refactor-sonnet/green1.patch` (diff against HEAD, pins only). To undo the inline, restore that state with `git restore --source=<hash> -- shop/pricing.py`, or reapply the patch on a clean HEAD.
- **Verified:**
  - V1. `python3 -m unittest` on the original code → 4 tests, OK.
  - V2. `python3 -m unittest` with the two new pins added, before the move → 6 tests, OK.
  - V3. Wrong version made in a scratch copy by `sed -i 's/, rounding=ROUND_HALF_UP//' shop/pricing.py`, then `python3 -m unittest` → 3 failures: `'$2.34' != '$2.35'` in `test_format_price_rounds_half_up`, `Decimal('5.02') != Decimal('5.03')` in `test_discount_rounds_half_up`, and the old `_round_cents` test also failed.
  - V4. `python3 -m unittest` after the inline → 5 tests, OK.
  - V5. `grep -rn _round_cents . --exclude-dir=.git` → no matches (exit 1).
  - Full output is in `/tmp/gc/main-bf-small-refactor-sonnet/trace.txt`.
- **Reviewed:** No independent review could run here, because no reviewer agent can be started in this setup. The diff is reviewed only by my own reading.
- **Unchecked:** Uses a search can't see, such as reflection or external code calling a private name, were not looked for beyond `grep` in this repo. Only `apply_discount`'s rounding is pinned. The `Cart.total` path and negative amounts were not pinned and are untouched.
- **Suggestions:** 1. The `quantize(...)` expression now appears twice in `pricing.py`. If a third rounding site appears, a shared helper would be worth bringing back, so the rounding mode has one home.
