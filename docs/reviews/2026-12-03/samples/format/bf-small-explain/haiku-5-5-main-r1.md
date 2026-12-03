# bf-small-explain: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes a cart's total in one place: `Cart.total()` takes the unrounded subtotal, applies the percentage discount, and rounds the result once to the cent with half-up rounding. Nothing in the repository changed.

**Trace of one case** (cart with one item, `tea` at 0.05, coupon `{"minimum": 0.05, "percent": 50}`)

- **T1** `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` over the items, starting from `Decimal(0)`. No rounding happens here, so the subtotal keeps whatever precision the prices had.
- **T2** `shop/cart.py:31`: `total()` applies the coupon only if `self.coupon` is set and the unrounded subtotal is at least `coupon["minimum"]`. The minimum is compared before any rounding.
- **T3** `shop/cart.py:32` calls `apply_discount(subtotal, percent)`.
- **T4** `shop/pricing.py:19-20`: `apply_discount` rejects a percent outside 0–100 with `ValueError`.
- **T5** `shop/pricing.py:21`: computes `amount * (100 - percent) / 100` in `Decimal`, then passes the result to `_round_cents`.
- **T6** `shop/pricing.py:10-11`: `_round_cents` quantizes to `Decimal("0.01")` with `ROUND_HALF_UP`.
- **T7** `shop/cart.py:33`: if the coupon does not apply, `total()` returns the subtotal unchanged, unrounded.

I ran the trace in a scratch script outside the repository (`/tmp/explain-scratch/trace.py`, run with `python3 -I`):

- subtotal `0.05` → total `0.03`. The raw discounted value is `0.025`, which half-up rounds to `0.03`. Banker's rounding would give `0.02`.
- A 15% discount on `10.05` gives `8.54`. The raw value is `8.5425`.
- A `10.05` cart with a coupon whose minimum is `20` returns `10.05`, so the coupon is skipped and nothing is rounded.

**Why rounding is done this way**

- **Half-up, not banker's:** `ROUND_HALF_UP` is what customers expect on a receipt. A tie at half a cent always goes up, so the code never rounds a tie down. The alternative was the default `ROUND_HALF_EVEN`, which is common in finance libraries. The code does not record a reason for choosing half-up, so the reason here is inference.
- **Round once, at the end:** the discount is computed on the full-precision subtotal and rounded once. Rounding each line before summing would give different totals when a cart has several items.
- **Decimal, not float:** `Decimal` keeps exact cents, so `0.1 + 0.2` style drift does not occur.

**Labelled lines**

- **Why:** a coupon's effect on the total depends on the subtotal, the minimum, and the rounding in `_round_cents`. The code gives no reason for the half-up choice, so that reason is inference.
- **Decided:**
  1. Scope and case: the explanation covers `Cart.total()` with one percentage coupon and one item. Multi-item carts, fixed-amount coupons and tax were not traced.
- **Assumed:**
  2. The coupon dict is always built with `minimum` and `percent`, as a `Decimal` or `int`. Nothing in the repository sets `cart.coupon`, so this is inferred from the one read of `total()`.
- **Verified:**
  - V1: `cd /tmp/explain-scratch && python3 -I trace.py` → the three cases above, as printed.
  - V2: `cd /tmp/sample-bf-small-explain-ml85li6s/work && python3 -B -m unittest tests.test_pricing -v` → `Ran 4 tests … OK`. All four tests cover `pricing` only.
- **Unchecked:**
  - `Cart.total()` with a coupon has no test. Grep for `coupon` and `Cart` across `tests/` finds nothing; `test_pricing.py` does not import `cart`.
  - Read but not run, so these come from inference: a coupon with `percent` above 100 and a subtotal below its minimum passes silently, and the error only appears once the minimum is met (`shop/cart.py:31` skips the call); a missing `minimum` or `percent` key raises `KeyError` at checkout.
- **Suggestions:**
  3. `shop/cart.py:31`: a coupon with an out-of-range `percent` is accepted when the subtotal is below `minimum`, then raises `ValueError` at checkout once the minimum is reached. Validate the coupon when it is set, not when it is applied. Fix: check `0 <= percent <= 100` and the required keys in a constructor or setter.
  4. `shop/cart.py:31`: the minimum is compared to the unrounded subtotal. A subtotal of `9.996` fails a `10.00` minimum, but it would display as `10.00`. Decide whether the minimum should compare the rounded subtotal, and add a test that pins whichever is chosen.
  5. Add a `Cart.total()` test with a coupon, including the half-cent tie `0.05` at 50% (expected `0.03`). Without one, a change that alters the coupon path would pass the current suite.

**Done:** explanation only; no files changed.

**Read first:** `shop/cart.py:29-33`, then `shop/pricing.py:18-21`.
