`_round_cents` is now inlined into `format_price` and `apply_discount` in `shop/pricing.py`, and the five tests pass. The change is uncommitted, and no independent review could run here.

- **Done:** (uncommitted) Before, `format_price` and `apply_discount` called the private `_round_cents`. After, each calls `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` directly, and `apply_discount` keeps the product in a `discounted` local. In `tests/test_pricing.py`, `test_round_cents_rounds_half_up` reached into the removed helper, so I replaced it. `test_format_price_rounds_half_up` catches a change of rounding mode in `format_price`. `test_discount_rounds_half_up` catches the same in `apply_discount`.
- **Decided:** D1. Pins on the public functions: the only existing check called the private helper, so I first added a rounding test for each caller. The alternative was to inline and drop the old test, which would have left neither caller's rounding pinned. D2. The rounding expression is written out twice, as the request asks. A shared constant for `Decimal("0.01")` would be a new abstraction (charter rule 6).
- **Risk and way back:** No behaviour changes for `format_price` or `apply_discount` (same expression, same rounding). `shop/cart.py` only calls `apply_discount`. A search found no other use of `_round_cents`. Revert with `git checkout -- shop tests`.
- **Verified:**
  - V1. `python3 -m unittest` before the move, with the two new pins added → Ran 6 tests, OK.
  - V2. Wrong version in a scratch copy: `sed -i 's/ROUND_HALF_UP/ROUND_HALF_EVEN/g' shop/pricing.py`, then `python3 -m unittest` → `AssertionError: Decimal('5.00') != Decimal('5.01')` in test_discount_rounds_half_up, `AssertionError: '$2.34' != '$2.35'` in test_format_price_rounds_half_up, and the old helper test also failed (3 failures). An earlier attempt that changed only the constant and not the import errored with a NameError, which showed nothing, so I redid it.
  - V3. `python3 -m unittest -v` after the move → Ran 5 tests, OK.
  - V4. `grep -rn _round_cents . --exclude-dir=.git` → no matches (exit=1).
- **Reviewed:** No independent review ran, because I can't start the reviewer agent here. The review is the author's own, not independent.
- **Unchecked:** Behaviour that no test covers is unchanged. That includes `format_price` on negative or already-rounded amounts, and `apply_discount` at 0 and 100 percent. I did not run a flake check (the tests are deterministic), and no search could see reflection or string-built calls to `_round_cents` outside the repository.
- **Suggestions:** 1. Each call site now repeats the cent-rounding expression. If a third caller appears, one helper is the better shape.

The command log is in `/tmp/gc/new-bf-small-refactor-sonnet/trace.txt`.
