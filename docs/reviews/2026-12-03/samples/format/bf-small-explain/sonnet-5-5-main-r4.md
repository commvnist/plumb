# bf-small-explain: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only when `Cart.total()` finds the subtotal at or above the coupon's minimum. It then takes the percentage off and rounds the result once, to cents, half-up. I ran one case through the code, and the four existing tests pass.

The case is 3 × 3.50 with a coupon of `{"minimum": 10, "percent": 15}`.

**Trace**
- **T1** `shop/cart.py:11-18`: `add("pen", Decimal("3.50"), 3)` stores one item dict. A second `add` of the same name only raises its quantity (`:14-17`).
- **T2** `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity`, starting from `Decimal(0)`. Here it is `10.50`.
- **T3** `shop/cart.py:31`: the coupon applies only if one is set and `subtotal >= minimum`. The comparison is inclusive, so 10.50 against a minimum of 10 qualifies.
- **T4** `shop/cart.py:32`: `apply_discount(10.50, 15)` is called. If the check at T3 fails, `total()` returns the unrounded subtotal (`:33`).
- **T5** `shop/pricing.py:19-20`: `percent` must be between 0 and 100 inclusive, otherwise it raises `ValueError`.
- **T6** `shop/pricing.py:21`: the code computes `10.50 × (100 − 15) / 100`, which is exactly `8.925`. That is a half-cent, so rounding has to decide.
- **T7** `shop/pricing.py:10-11`: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving `8.93`.

**Why it rounds this way**

These are my inferences. The history holds only two commits with no message bodies, so it records no reasons.

- **Round once, after the whole calculation.**
  - Multiplying and dividing stay in exact `Decimal`, so the only loss is the final quantize.
  - The alternative of rounding the discount amount and subtracting it would be a second rounding step. It can differ from this result by a cent in some cases.
- **`Decimal`, not float.** `CONTRIBUTING.md:4` requires it. A float price such as `8.925` is stored as a nearby binary value and can round the wrong way.
- **`ROUND_HALF_UP`.** This is the "round .5 up" that shoppers expect.
  - Python's default, half-even, gives `8.92` for the same exact value (V2).
  - `tests/test_pricing.py:14-15` pins this behaviour with `2.345 → 2.35`.
- **Rounding happens only when a coupon applies.**
  - Without a discount the subtotal passes through unrounded, because `format_price` (`shop/pricing.py:14-15`) already rounds for display.
  - This leaves two places that round.

**Verified**
- **V1** `python3 -c` (cart with 3 × 3.50, 15% off, minimum 10) → subtotal `10.50`, total `8.93`. With the minimum raised to 11, the total is `10.50`. A cart with a single item at 3.333 and no coupon gives total `3.333`.
- **V2** `python3 -c` (same raw value quantized with `ROUND_HALF_EVEN`) → raw `8.925` becomes `8.92`, against `8.93` with half-up. The comparison matters because the first run's half-even column was applied to an already-rounded value, so it showed nothing.
- **V3** `python3 -m unittest` → `Ran 4 tests ... OK`.
- **Check you can run:** repeat V2's raw-value line. If the half-cent case still rounds to `8.92` under half-even and `8.93` under the code, the choice of mode is what decides the cent.

**Assumed**
1. **Intent of the rounding mode:** I read half-up as chosen for conventional shop rounding. Nothing in the history or docs says so.

**Suggestions** (none are changes I made)
1. `shop/pricing.py:21`: a float percent such as `33.3` becomes `Decimal(33.3)`, which is `33.29999…`, so a coupon like `{"percent": 33.3}` can be off by a cent at the boundary (V2 shows the expansion). Convert with `Decimal(str(percent))`, or require a `Decimal` or int percent. I only printed the expansion and did not run a cart through it.
2. `shop/cart.py:33`: the no-coupon total is unrounded, so a subtotal like `3.333` is returned as-is. That is fine if a price never has more than two decimals, but nothing enforces it, and `parse_price` (`shop/pricing.py:4-7`) accepts any number of decimals.
3. `shop/cart.py:31`: the minimum is compared against the pre-discount subtotal, and only one coupon is supported. Both are likely intended, but no test pins either.
4. **Tests:** nothing covers `Cart.total()` with a coupon, so the minimum threshold and the T6 half-cent case are untested end to end.
