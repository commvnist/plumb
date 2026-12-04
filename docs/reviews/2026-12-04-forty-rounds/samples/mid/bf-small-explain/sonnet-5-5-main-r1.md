# bf-small-explain: main, claude-sonnet-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.164, 14 turns, 10 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only when the subtotal reaches the coupon's minimum. The discount is then rounded once, to the cent, half-up. The code and git history don't record why half-up was chosen, so that reason is my inference, marked below.

I traced one case in a throwaway `python3 -B -c` call: one pen at $10.10 and a 15% coupon with a $10 minimum. `Cart.total()` returned `Decimal('8.59')`.

- T1: `shop/cart.py:18` adds the pen as `{"unit_price": Decimal("10.10"), "quantity": 1}`. The coupon is a plain dict set on `cart.coupon` (`shop/cart.py:9`). Nothing validates it at assignment.
- T2: `shop/cart.py:27` computes `subtotal()` as the sum of `unit_price * quantity`, starting from `Decimal(0)`. Here that is `10.10`, unrounded.
- T3: `shop/cart.py:31` checks that a coupon exists and that `10.10 >= 10`. That passes. With a $20 minimum the same cart returned `10.10`, so the coupon is skipped silently.
- T4: `shop/cart.py:32` calls `apply_discount(10.10, 15)`.
- T5: `shop/pricing.py:19` checks that `percent` is between 0 and 100, and raises `ValueError` otherwise.
- T6: `shop/pricing.py:21` computes `10.10 * (100 - 15) / 100 = 8.585` exactly in `Decimal`. It multiplies before dividing, and nothing has been rounded yet.
- T7: `shop/pricing.py:11` runs `_round_cents`, which calls `quantize(Decimal("0.01"), ROUND_HALF_UP)`. The exact tie `8.585` becomes `8.59`.
- T8: `shop/cart.py:33` returns the subtotal unchanged when there is no coupon or the minimum isn't met.

The rounding rules come from a few choices:
- **`Decimal`, not float:** `CONTRIBUTING.md:4` requires it. Float would store 8.585 as a nearby binary value and could round either way.
- **Round once, at the end:** the percentage is applied to the exact subtotal and only the final amount is quantized. Rounding the percentage or each line item would let cent errors accumulate.
- **Half-up, not `Decimal`'s default half-even:** half-even would give `8.58` here. Half-up is the schoolbook rule a shopper would check by hand, and `test_round_cents_rounds_half_up` (`tests/test_pricing.py:14`) pins it. This is (inferred).
- **Percent bounds check:** it stops a coupon over 100% from producing a negative total (`tests/test_pricing.py:17`).

- **Decided:**
  1. Case choice: I used a subtotal that lands exactly on a half-cent, because it is the case where half-up and half-even differ.
- **Assumed:**
  1. Rounding rationale: half-up as the "match hand arithmetic" convention is my inference. No commit message, doc or test comment states it.
- **Verified:**
  - V1: `python3 -B -m unittest` → `Ran 4 tests`, `OK`.
  - V2: the case above (one `10.10` item, 15% coupon, $10 minimum, run from the repository root as a `python3 -B -c` snippet) → subtotal `Decimal('10.10')`, total `Decimal('8.59')`. With a $20 minimum the total was `Decimal('10.10')`.
- **Unchecked:** `README.md` and `tests/__init__.py` were not traced beyond reading them. They don't touch coupons.
- **Suggestions:**
  1. Unrounded subtotal: `shop/cart.py:33`: with no coupon, or when the minimum isn't met, `total()` returns an unrounded sum (a cart with `0.005` added had subtotal `10.105`). The same cart with a coupon returns a rounded total, so the two paths disagree on precision (V2 variant) — round with `_round_cents` on that path too, or at `subtotal()`.
  2. Minimum compared before rounding: `shop/cart.py:31`: the minimum is checked against the unrounded subtotal, so a subtotal of `9.996` that would display as `$10.00` fails a $10 minimum (inferred from the code, not run) — compare the rounded subtotal.
  3. No coupon validation: `shop/cart.py:9`: `coupon` is an unchecked dict. A missing `"minimum"` or `"percent"` key raises `KeyError` only when `total()` runs, and a float percent such as `0.1` is carried into `Decimal` inexactly (inferred, not run) — build coupons through a validating constructor that takes a `Decimal`.
  4. Private helper under test: `tests/test_pricing.py:15`: the rounding test targets the private `_round_cents` and not the `apply_discount` outcome. No test covers `Cart.total()` or the minimum threshold at all — add cart-level tests for the tie case and the minimum boundary.
