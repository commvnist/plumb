# bf-small-explain: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon discount is applied once, to the unrounded subtotal, and the result is rounded to the cent with half-up rounding. Nothing in the repo records why half-up was chosen.

**Trace of one case** (cart: 3 × mug at 19.99, coupon 15% off with a 50.00 minimum)

- **T1** `shop/cart.py:18` → `add` stores each line as `{"name", "unit_price", "quantity"}`, keeping the price as the `Decimal` the caller passed. A repeat `add` of the same name only bumps `quantity`.
- **T2** `shop/cart.py:26-27` → `subtotal()` sums `unit_price * quantity` with `Decimal(0)` as the start value. Nothing is rounded here: 19.99 × 3 gives exactly 59.97.
- **T3** `shop/cart.py:31` → `total()` applies the coupon only when `self.coupon` is set and `subtotal >= coupon["minimum"]`. Below the minimum it returns the raw subtotal, so no discount and no rounding.
- **T4** `shop/cart.py:32` → calls `apply_discount(59.97, 15)`.
- **T5** `shop/pricing.py:19-21` → rejects percents outside 0–100, then computes `amount * (100 - percent) / 100` = 59.97 × 85 / 100 = 50.9745 exactly, and passes it to `_round_cents`.
- **T6** `shop/pricing.py:10-11` → `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` gives 50.97.

**Why the rounding is the way it is**

- The discount is computed exactly and rounded once, at the end. Rounding each line first, or the discount per line, would let cents drift across a cart. This is the reason I infer; no comment or record in the repo says it.
- `ROUND_HALF_UP` is the everyday money convention: a half cent goes up. The alternative was `ROUND_HALF_EVEN` (banker's rounding), which removes the upward bias over many transactions but is less familiar to customers. Nothing in the repo says which one was wanted.
- `Decimal` rather than `float`, because binary floats cannot hold 0.01 exactly and would give results like 50.97000001 before rounding. The code already uses `Decimal` everywhere, so no mixing happens in the code I read.

**Where it could misbehave**

1. `shop/cart.py:31-32`: the percent is validated only when the minimum is met. A coupon of `{"percent": 120, "minimum": 100}` returns the full subtotal with no error below 100 and raises `ValueError` only once the cart reaches 100. The check fires late, at checkout. Fix: validate when the coupon is set, or in `total()` before the minimum check. [shown by reading the two lines; not run]
2. `shop/cart.py:27`: `Decimal(0)` plus a `float` `unit_price` should raise `TypeError`. I inferred this from Python's `Decimal` rules; I did not run it. Fix: reject non-`Decimal` prices in `add`.
3. `shop/cart.py:27` and `shop/pricing.py:15`: the subtotal is not rounded, so a price like `parse_price("1.005")` gives a subtotal with a third decimal that `total()` then rounds. The customer's visible subtotal can differ from the amount discounted. Fix: round line amounts when they are added, if the business wants cent-only values. [inferred from reading]
4. `tests/test_pricing.py`: the half-up rounding is tested only at `_round_cents`. No test covers `Cart.total()` with a coupon, the minimum threshold, or the 0.5-cent case through the discount path. Fix: add a test like case B below, and see it fail if the rounding mode is changed to `ROUND_HALF_EVEN`. [untested claim]

**Verified**

- **V1** `python3 -c "...Cart; mug 19.99 × 3; coupon 15%, min 50 ..."` → `case A subtotal 59.97 total 50.97`
- **V2** same script, pen 1.05, coupon 50%, min 1 → `case B tie subtotal 1.05 total 0.53` (0.525 rounds up)
- **V3** same script, pen 1.05, coupon 50%, min 2 → `case C below minimum total 1.05`
- **V4** `python3 -m unittest tests.test_pricing` → `Ran 4 tests ... OK`
- A first attempt with `python3 -I` failed with `ModuleNotFoundError: No module named 'shop'` because `-I` drops the working directory from the import path. The runs above are without `-I`; they import the repo's code, which I read first.

**Unchecked**

- Nothing sets `cart.coupon` through a method; it is a bare attribute. Other code in this repo doesn't set it, and I found no other callers. Callers outside the repo aren't visible.
- Negative prices, huge quantities, and the Decimal context's precision are not exercised.

**Check to run yourself:** `python3 -c "from decimal import Decimal; from shop.cart import Cart; c=Cart(); c.add('pen', Decimal('1.05')); c.coupon={'percent':50,'minimum':Decimal('1')}; print(c.total())"` should print `0.53`.
