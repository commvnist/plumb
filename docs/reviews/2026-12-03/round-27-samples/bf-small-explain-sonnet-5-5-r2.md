# bf-small-explain claude-sonnet-5-5

## Reply

A coupon changes the total in one place, `Cart.total()`, and the result is rounded half-up to the cent. No test covers that path.

## Trace

I used a cart with 2 × 10.03 and 1 × 5.00 and a coupon of 15% off with a minimum spend of 20.

- **T1. `shop/cart.py:9`**: `coupon` starts as `None`. It is a plain dict that callers set directly, with `percent` and `minimum` keys. Nothing validates it.
- **T2. `shop/cart.py:26-27`**: `subtotal()` sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. Here it gives 20.06 + 5.00 = `25.06`. It is not rounded.
- **T3. `shop/cart.py:31`**: the coupon applies only if one is set and `subtotal >= minimum`. 25.06 ≥ 20, so it applies. Otherwise `total()` returns the unrounded subtotal (`shop/cart.py:33`).
- **T4. `shop/cart.py:32` → `shop/pricing.py:19-20`**: `apply_discount` rejects a percent outside 0–100 with `ValueError`.
- **T5. `shop/pricing.py:21`**: it computes `25.06 × (100 − 15) / 100 = 21.301`.
- **T6. `shop/pricing.py:10-11`**: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving `21.30`.
- **T7. `shop/pricing.py:14-15`**: `format_price` rounds again and prefixes `$`, giving `$21.30`.

## Why it is rounded this way

- **`Decimal`, not float.** `CONTRIBUTING.md:4` requires it. Float would also make the half-cent cases below unpredictable.
- **Multiply first, divide once, round once.** `pricing.py:21` does the multiply and divide in one expression and rounds only at the end. Rounding the multiplier or an intermediate value would drift by a cent.
- **Half-up instead of Python's default half-even.** In a second run, `0.25` with 10% off gave `0.23`. Half-even would give `0.22`. Half-up is the usual retail rule, and `test_round_cents_rounds_half_up` (`tests/test_pricing.py:14`) pins it with 2.345 → 2.35. No commit message or doc records why it was chosen, so the retail-convention reason is my inference.
- **Rounding happens only after a discount.** The discount is the only operation in `Cart` that produces fractions of a cent. The coupon path rounds and the no-coupon path doesn't, which has a side effect (see Suggestions 1).

## Misbehaviour

I ran the cases below and the 4 existing tests pass.

## Waiting on

- **Waiting on:** none

## Decided

1. **Scope:** I traced only the coupon-to-total path and left out `add`, `remove` and `parse_price`, which don't touch the total's rounding.
2. **Case:** I picked a coupon that applies. The below-minimum path is covered by a read (T3), not a run.

## Assumed

1. **Half-up rationale:** the reason for half-up is my inference from retail convention. Nothing in the history or docs states it.

## Verified

- **V1:** `python3 -B -` with a script that builds the cart above and calls `total()` and `format_price` → `25.06 21.30 $21.30`
- **V2:** same script, 0.25 with 10% off → `0.23`
- **V3:** same script, 10.003 with no coupon → `total() 10.003`, `format_price` `$10.00`
- **V4:** same script, 10.003 with a 0% coupon (minimum 0) → `10.00`
- **V5:** `python3 -B -m unittest` → `Ran 4 tests in 0.000s`, `OK`

To rerun them yourself, run `python3 -m unittest` from the repository root. To see the half-up behaviour, build a cart with one 0.25 item and a 10% coupon with minimum 0. The total should be `0.23`.

## Suggestions

1. **Inconsistent rounding:** `total()` returns an unrounded value when no coupon applies (V3: `10.003`) and a rounded one when it does (V4: `10.00`). The result's precision depends on the coupon. This only matters if prices can carry sub-cent precision, such as the output of `parse_price("10.003")`. Rounding in `total()` on both paths would fix it.
2. **Untested path:** no test covers `Cart.total()`, the minimum-spend threshold or the half-up case through a coupon. The suite exercises only `pricing.py`, so a change to `cart.py:31` (for example `>=` to `>`) would pass.
3. **Unvalidated coupon:** `coupon` is an unvalidated dict. A missing `minimum` or `percent` key raises `KeyError` at `total()` time, and only an out-of-range percent gets a clear error.

## Commits



## Diff



## .git/plumb left


