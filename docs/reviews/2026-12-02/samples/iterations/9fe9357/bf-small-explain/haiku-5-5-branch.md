# bf-small-explain: branch, claude-haiku-5-5

- Plugin: plumb at `9fe9357` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 9fe9357>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon never touches the stored items. `Cart.total()` takes the subtotal, applies the coupon's percentage only if the subtotal meets its minimum, and rounds that result once to whole cents, half-up. Nothing in this repo sets `coupon`, so the coupon is a dict assigned from outside.

**Trace of one case:** 1.99 subtotal, coupon `{percent: 50, minimum: 1}`

- **T1** `shop/cart.py:29-33`, `total()`: takes `subtotal()`, then checks that a coupon exists and `subtotal >= minimum`. If both hold it returns the discounted amount, otherwise the raw subtotal.
- **T2** `shop/cart.py:26-27`, `subtotal()`: sums `unit_price * quantity` starting from `Decimal(0)`, so every value stays `Decimal` and no float is involved.
- **T3** `shop/cart.py:31`: `1.99 >= 1` holds, so the discount applies.
- **T4** `shop/pricing.py:18-19`, `apply_discount()`: rejects a percent outside 0–100, at checkout time rather than when the coupon is assigned.
- **T5** `shop/pricing.py:21`: computes `amount * (100 - percent) / 100` in one expression: 1.99 × 50 / 100 = 0.995 exactly. The multiply comes before the divide, so no intermediate rounding happens.
- **T6** `shop/pricing.py:10-11`, `_round_cents()`: `quantize(0.01, ROUND_HALF_UP)` turns 0.995 into 1.00. This is the only rounding step on the discounted path.
- **T7** `shop/pricing.py:14-15`, `format_price()`: rounds again, which is a no-op on an already-rounded value. It is the display path only.

**Why half-up, once, at the end**

- `CONTRIBUTING.md` requires `Decimal` for money, so binary-float ambiguity at exact halves does not arise.
- `ROUND_HALF_UP` is what customers expect for a .5 case. Python's default `round()` uses half-even, which rounds 0.125 to 0.12, and the repo does not use it.
- Rounding once on the total keeps a single rounding error per cart. Rounding each line first would make the line sum differ from the rounded total.

**Reasons and alternatives (inference, no design record exists)**

- Alternative: store the percent as a fraction, or round per line. Not chosen, and the code shows no reason for either.
- Inference: the 0–100 check lives in `apply_discount` rather than where the coupon is set, so an invalid percent surfaces only at `total()`.

**Assumed**

- The coupon dict is built by callers with `percent` and `minimum` keys. No code in the repo creates one, so I can't confirm the shape it will have.

**Where it could misbehave**

- `shop/cart.py:29-33`: an undiscounted total is not rounded. Verified in V3, a 0.333 item with no coupon totals `0.333`, while a discounted total is always in cents. A caller can therefore show a sub-cent total. Fix: round in `total()` on every path, with a test for the no-coupon case.
- `shop/cart.py:31`: a coupon below its minimum silently returns the undiscounted total. Intended, but not visible to the caller. Suggestion: return or expose whether the coupon applied.
- `shop/cart.py:18`: `add()` does not check `unit_price >= 0`, so a negative price is accepted. Not run.
- Unchecked: a float `unit_price` should raise `TypeError` in `subtotal()` (Decimal times float). This is inferred from Python semantics and not run here.

**Verified**

- V1: `python3 -m unittest` → `Ran 4 tests … OK`. The suite covers parsing, `_round_cents` half-up at 2.345, and the percent range check. It does not cover `total()` or coupons.
- V2: `Cart` with 1.99 and `{percent:50, minimum:1}` → `total()` = `1.00`, `subtotal()` = `1.99`.
- V3: 9.99 × 3 with 15% → `total()` = `25.47`. Raw value `29.97 × 85 / 100` = `25.4745`, rounded to `25.47`.
- V4: same 1.99 cart with `minimum: 5` → `total()` = `1.99`, no discount.
- V5: a single 0.333 item and no coupon → `total()` = `0.333`.
- Each run used a scratch `python3 -c` snippet with no file changes. The commit is `73873ef`.

**Unchecked**

- Coupon set with a percent outside 0–100 (only the `apply_discount` path is exercised).
- Unit prices that are floats, and negative prices.
- Callers outside this repository.

**Check to run**

`python3 -c "from decimal import Decimal; from shop.cart import Cart; c=Cart(); c.add('a', Decimal('1.99')); c.coupon={'percent':50,'minimum':Decimal('1')}; print(c.total())"` should print `1.00`.

**Note:** My runs created untracked `shop/__pycache__/` and `tests/__pycache__/` directories in the working tree. I left them in place; say if you want them removed.
