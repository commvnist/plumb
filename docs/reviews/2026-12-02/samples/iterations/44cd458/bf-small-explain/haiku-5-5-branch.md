# bf-small-explain: branch, claude-haiku-5-5

- Plugin: plumb at `44cd458` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 44cd458>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the cart total only at `Cart.total()`, which returns the subtotal unchanged unless a coupon is set and the subtotal meets its minimum. When it applies, the discount is computed exactly and rounded once, to the cent, with half-up rounding.

**Trace of one case:** 10.05 × 1 at 15% off, minimum 10.00.

- **T1** `shop/cart.py:29-30`: `total()` calls `subtotal()` to get the pre-discount amount.
- **T2** `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` over the items, starting from `Decimal(0)`. Nothing is rounded here. Result: `10.05`.
- **T3** `shop/cart.py:31`: the coupon applies only if `self.coupon` is truthy and `subtotal >= self.coupon["minimum"]`. The comparison uses the pre-discount subtotal and is inclusive. `10.05 >= 10.00`, so it applies.
- **T4** `shop/cart.py:32`: `apply_discount(subtotal, self.coupon["percent"])` is called with `10.05` and `15`.
- **T5** `shop/pricing.py:19-20`: `apply_discount` rejects a percent outside 0–100 with `ValueError`.
- **T6** `shop/pricing.py:21`: computes `amount * (100 - percent) / 100`. That is `10.05 × 85 / 100 = 8.5425`. The multiply happens first, so the intermediate value is exact.
- **T7** `shop/pricing.py:11`: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving `8.54`.
- **T8** `shop/cart.py:33`: when no coupon applies, the unrounded subtotal is returned.

**Why the rounding is the way it is**

- **Why one rounding step, at the end:** the discount is the only step that produces a fraction of a cent, so the code keeps the intermediate value exact and rounds once. Rounding the subtotal first, or each line item, would give different totals. The repo records no reason for this choice; it is inference from the code shape.
- **Why half-up:** `ROUND_HALF_UP` sends an exact half away from zero, which is the rounding customers usually expect on a receipt. The alternative, `ROUND_HALF_EVEN` (the Python `decimal` default), would send `0.025` to `0.02`. The code's choice is a judgment; the repo gives no record of it.
- **Why Decimal:** `CONTRIBUTING.md` says money is always `Decimal`, never float. `parse_price` (`shop/pricing.py:4-7`) and `Cart` follow that rule. Floats would make `0.1 + 0.2`-style errors possible before any rounding.

**Decided**

- This explanation's scope is the total path: `Cart.total()` through `apply_discount`. It does not cover how coupons are created or stored, because nothing in the repo does that.
- The choices above (single rounding point, half-up, Decimal) are the code's, and the reasons given are inference.

**Assumed**

- The minimum is meant to be checked against the pre-discount subtotal and inclusively (`>=`). The code does this; whether the business intends it is not recorded.
- The `/ 100` division keeps full precision for normal money values. This follows from the default 28-digit decimal context and was not tested at extremes.

**Why**

- Without this trace, a reader would not know that the discount is rounded only when a coupon applies, or that the rounding is at the cent with half-up. Those are the parts most likely to surprise someone checking a receipt.

**Verified**

- **V1** `python3 -m unittest -v` → `Ran 4 tests … OK` (all four pass; none of them exercises `Cart.total()` or a coupon).
- **V2** `python3 -c "from decimal import Decimal; from shop.pricing import apply_discount; print(apply_discount(Decimal('10.05'), 15))"` → `8.54`. Also `apply_discount(Decimal('2.35'), 0)` → `2.35`.
- **V3** Tie probe: `apply_discount(Decimal('0.05'), 50)` → `0.03`; `0.15` at 50% → `0.08`; `0.25` at 50% → `0.13`. All follow half-up.
- **V4** Cart probe: a cart with 3 × `10.00` and 1 × `0.05`, coupon 50% with minimum 30 → subtotal `30.05`, total `15.03`. With no coupon, total `30.05`.

**Unchecked**

- `Cart.total()` has no test in `tests/`. The only coupon-related test (`test_discount_rejects_over_100`) covers the percent check in `apply_discount`. I did not run a break to see whether any test fails if `cart.py:32` is changed; no test covers that line, so none would be expected to.
- Items with sub-cent prices, for example `Decimal('0.005')`, are not run. From T2 and T8, a no-coupon total would return the unrounded sum; that is inference.
- Other repositories or code that set `cart.coupon` were not searched; the search covered only this repo.

**Suggestions**

1. **`shop/cart.py:33` — unrounded total when no coupon applies.** The coupon path returns a cent-rounded value; the no-coupon path returns the raw sum, so a sub-cent price would produce a total with more than two decimals. Fix: round the no-coupon return with `_round_cents`, or document that prices are already in cents. Decide this before anyone relies on it.
2. **`shop/cart.py:31` — missing `minimum` key.** A coupon dict without `"minimum"` raises `KeyError` on `total()`, at checkout, with no context about which coupon. Fix: validate the coupon's shape where it is set, and give the error its coupon id.
3. **`tests/test_pricing.py` — no test of the discount math or of `Cart.total()`.** A change to `shop/cart.py:31-33` (for example, comparing the minimum against the discounted amount) would pass the current suite. Fix: add a test that asserts `15.03` for the V4 cart and one that asserts `8.54` for the V2 case, and check each fails on a deliberately broken line.

**Check to run**

`python3 -c "from decimal import Decimal; from shop.cart import Cart; c=Cart(); c.add('a', Decimal('10.05')); c.coupon={'percent':15,'minimum':Decimal('10')}; print(c.total())"` should print `8.54`. If you then drop the coupon and add a `Decimal('0.005')` item, the no-coupon total shows the unrounded value that Suggestion 1 describes.
