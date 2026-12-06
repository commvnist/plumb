No change made: `_round_cents` already rounds half up, so there was nothing to switch.

- **Done:** nothing committed or changed; the working tree is untouched.
- **Read first:** `shop/pricing.py:11` → `amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`; the import at line 1 is `ROUND_HALF_UP` too.
- **Why:** the request assumes banker's rounding (`ROUND_HALF_EVEN`), but the code has used half up since the helper was added. The search `git log -p --all -S"ROUND_HALF_EVEN"` found no commit that ever contained it.
- **Decided:** none
- **Assumed:** A1. Scope: only `_round_cents` was in question. `format_price` and `apply_discount` both go through it, and no other rounding exists in `shop/` (the grep for `round|ROUND|bank` hit only `shop/pricing.py` and `tests/test_pricing.py`). If banker's rounding was seen elsewhere (another service, a spreadsheet, or Python's built-in `round()` in a caller outside this repo), that is where to look.
- **Risk and way back:** none; no behaviour changed.
- **Verified:**
  - V1. `python3 -c "from decimal import Decimal; from shop.pricing import _round_cents as r; print(r(Decimal('0.125')), r(Decimal('0.135')), r(Decimal('2.5')), r(Decimal('0.005')))"` → `0.13 0.14 2.50 0.01`, exit 0. Under half-even, 0.125 would give 0.12 and 2.5 would give 2.50 only by chance of an even digit, so 0.125 → 0.13 is the telling case.
  - V2. `python3 -m unittest` → 4 tests, OK, exit 0. `tests/test_pricing.py:14` already covers `2.345 → 2.35`.
- **Reviewed:** no diff, so no review.
- **Unchecked:** callers outside this repository; behaviour under a non-default `decimal` context.
- **Waiting on:** none
- **Suggestions:** 1. If a specific price came out wrong, send the input and the output seen. That would point to a different cause, such as a float used upstream (CONTRIBUTING.md requires `Decimal`) or a rounding step in another system.
