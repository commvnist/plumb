`_round_cents` is inlined into `format_price` and `apply_discount` in `shop/pricing.py`; results are unchanged on the cases run, and the review was my own, not independent (no reviewer agent could be started here).

The helper's only test called it directly, so two tests now pin the rounding through the public functions first, and that old test is removed with the helper. Inlining leaves the half-up quantize expression written twice.

- **Done:** `refactor(pricing): inline _round_cents into its two callers` (517b64e), after `test(pricing): pin half-up cent rounding through format_price and apply_discount` (70298c1); both local, unpushed. Before: `format_price` and `apply_discount` call `_round_cents`. After: each quantizes to cents half-up itself and the helper is gone.
- **Why:** requested by the operator as a cleanup of a one-line helper.
- **Decided:** D1. Test re-pointed: `test_round_cents_rounds_half_up` called the private helper, so it was replaced by `test_format_price_rounds_half_up_to_cents` and `test_discount_rounds_half_up_to_cents`, which pin the same rule through the public surface. D2. Two commits (pins first, then the move) so the pins are seen green before the move. D3. Commit messages are subject-only, as the repository's history is.
- **Assumed:** A1. `_round_cents` is private by name and a search for it (`grep -rn _round_cents . --exclude-dir=.git`) found only `shop/pricing.py` and the test; if code outside this repository imports it, that code breaks.
- **Risk and way back:** none for callers: outputs of `format_price` and `apply_discount` are the same on the inputs run. Undo with `git revert 517b64e`.
- **Verified:**
  - V1. `python3 -m unittest` before any edit → exit=0, 4 tests OK.
  - V2. Same command after adding pins → exit=0, 6 tests OK (state 70298c1).
  - V3. Wrong version in a scratch copy, `sed -i 's/ROUND_HALF_UP/ROUND_HALF_EVEN/g' shop/pricing.py`, then `python3 -m unittest` → exit=1, 3 failures, including `Decimal('8.58') != Decimal('8.59')` in the discount pin and `'$2.34' != '$2.35'` in the format pin.
  - V4. `python3 -m unittest` after the inline → exit=0, 5 tests OK (state 517b64e).
  - V5. `grep -rn _round_cents . --exclude-dir=.git` after the inline → no matches.
- **Reviewed:** not independent: no reviewer agent can be started in this session, so I reviewed the diff myself; nothing found beyond the duplication named under Suggestions.
- **Unchecked:** rounding of negative amounts, and amounts with more than three decimals, which no pin covers; code outside this repository.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:** 1. Keep one rounding helper: the quantize expression now appears twice, so a change of rounding mode must be made in both places; the helper held that one fact, and putting it back (or sharing a constant) prevents the two drifting apart.
