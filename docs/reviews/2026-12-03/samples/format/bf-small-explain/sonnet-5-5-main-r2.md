# bf-small-explain: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in exactly one place: `Cart.total()` in `shop/cart.py`. It calls `apply_discount`, which rounds the discounted amount to cents, half-up.

**Case traced:** a cart with 3 pens at 1.15 and 1 pad at 2.50, and the coupon `{"percent": 10, "minimum": 5}`. I ran it in a scratch interpreter, so nothing in the repo changed.

**Trace**
- T1. `shop/cart.py:11-18`: `add` stores each line as `{name, unit_price, quantity}`. Adding the same name again increases its quantity and ignores the new price.
- T2. `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. Here that is 3.45 + 2.50 = 5.95. Nothing is rounded at this step.
- T3. `shop/cart.py:29-31`: `total()` applies the coupon only if one is set and `subtotal >= coupon["minimum"]`. Here 5.95 ≥ 5, so it applies. With `minimum` 6 the total is the plain 5.95 (V1).
- T4. `shop/cart.py:32` calls `apply_discount(5.95, 10)`.
- T5. `shop/pricing.py:52-53`: percent outside 0–100 raises `ValueError`.
- T6. `shop/pricing.py:54`: it computes `5.95 * (100 - 10) / 100 = 5.355`, then `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`. The result is 5.36 (V1).
- T7. `shop/pricing.py:10-11`: `_round_cents` is the only rounding in the discount path. `format_price` (`pricing.py:14-15`) uses the same helper for display.

**Why it's rounded this way**
- **Rounding happens once, after the discount.** The multiply and divide stay in exact `Decimal`, so the only rounding is the final quantize. Rounding at each step would let errors accumulate.
- **Half-up instead of Python's default.** `Decimal.quantize` defaults to banker's rounding (half-even). That would give 2.345 → 2.34, while half-up gives 2.35 (`tests/test_pricing.py:14-15` pins this). Half-up is the conventional rule for money. This is my inference. No commit message or doc records the reason, and the only history is the single commit `29f6c5c`.
- **`Decimal` rather than float.** `CONTRIBUTING.md` says "Money is always `Decimal`, never float". Binary floats can't represent 0.045 or 5.355 exactly, so the half-cent boundary would round unpredictably.
- **Rounding only when a coupon applies.** This is a side effect of the structure. I read it from the code and don't know if it was intended.

**Where it could misbehave**
1. `Cart.total()`, `shop/cart.py:33`, no coupon: the total comes back unrounded. A `unit_price` of 1.005 gives a total of 1.005, not 1.01 (V1). Only the discounted path rounds, so totals can carry fractions of a cent and anything that sums or compares them gets inconsistent. Fix: round in `total()` for both paths, or round prices on entry.
2. `Cart.add`, `shop/cart.py:15-16`, repeat add: a second `add` of the same name with a different `unit_price` is silently ignored, so the cart keeps the first price. I read this from the code and didn't run it. Fix: raise on a price mismatch or key lines by name and price.
3. `Cart.coupon`, `shop/cart.py:9,31-32`: the coupon is an unvalidated dict. A missing `minimum` or `percent` key raises `KeyError` inside `total()`. A `percent` that is a float, say 12.5, turns into an inexact `Decimal(12.5)` at `pricing.py:54`. Fix: validate on assignment, with `percent` as `Decimal` or `int`.
4. Test coverage: there is no test of `Cart.total()` or of the coupon minimum. The 4 existing tests cover only `pricing.py`, so T3–T4 and the threshold comparison are unguarded. Fix: add a test for a total below the minimum and one above it.

- **Verified:**
  - V1. A scratch script run with `python3 -I -`, which built the carts from the case above and printed `subtotal()` and `total()` → subtotal 5.95 and total 5.36 with `minimum` 5; total 5.95 with `minimum` 6; a 0.05 item with a 10% coupon → 0.05 (0.045 rounds half-up); a 1.005 item with no coupon → 1.005, unrounded.
  - V2. `python3 -m unittest` → Ran 4 tests, OK.
  - To repeat the check, run the `Cart` lines above in a Python session from the repo root. A cart totalling 5.95 with the 10% coupon should give 5.36.
- **Assumed:**
  1. Reason for half-up: inferred from convention and the test name. No record states it.
  2. Coupon shape: taken from how `cart.py` reads the dict. No code in the repo sets `Cart.coupon`, so I assumed a caller outside it does.
- **Decided:**
  1. Scope: I traced one percent coupon above its minimum and covered the below-minimum and no-coupon paths as variants. Nothing else was explored.
- **Unchecked:** The repo has no caller that sets a coupon, so I couldn't see how coupons are created or validated.
