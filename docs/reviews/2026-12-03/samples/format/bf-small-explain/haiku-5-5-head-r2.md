# bf-small-explain: head, claude-haiku-5-5, run 2

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.013, 15 turns, 12 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon only affects `Cart.total()`, which discounts the subtotal once and rounds the result to the cent with half-up rounding; nothing in the repo changed.

The trace, with the values from a 10.05 item and a 15% coupon with a 10.00 minimum:

- T1: `Cart.total()` (`shop/cart.py:29`) calls `subtotal()` (`shop/cart.py:26-27`), which sums `unit_price * quantity` from `Decimal(0)`. The subtotal is exact and not rounded per line. For this cart it is `10.05`.
- T2: `shop/cart.py:31` applies the coupon only if `self.coupon` is set and `subtotal >= minimum`, so equality qualifies. If not, `total()` returns the unrounded subtotal (`shop/cart.py:33`).
- T3: `shop/cart.py:32` passes the subtotal and `percent` to `apply_discount`.
- T4: `shop/pricing.py:19-20` rejects a percent outside 0–100 with `ValueError`. This happens at `total()` time, not when the coupon is assigned.
- T5: `shop/pricing.py:21` computes `amount * (100 - percent) / 100`. It multiplies before dividing, so the intermediate stays exact in `Decimal`. For this cart it is `10.05 * 85 / 100 = 8.5425`.
- T6: `_round_cents` (`shop/pricing.py:10-11`) quantizes to `0.01` with `ROUND_HALF_UP`, giving `8.54`.

Why it rounds this way: money is shown in cents, so the final amount is rounded once, at the end, rather than per line or mid-calculation. `Decimal` avoids binary float error, where `0.225` is not exact. The rounding mode is set explicitly because `Decimal.quantize` defaults to round-half-even (banker's rounding), which would turn `0.225` into `0.22`.

- **Decided:**
  1. Half-up rounding instead of the `Decimal` default: `shop/pricing.py:1,11`. Pinned by `tests/test_pricing.py:14-15` (`2.345` → `2.35`). Alternative: round-half-even, which is unbiased over many transactions. No record of the choice exists in the repo or history, so the reason is inferred: customer-facing prices conventionally round half up. A judgement, not a recorded decision.
  2. Round once, on the discounted total, not per line: `shop/cart.py:32`, `shop/pricing.py:21`. Inferred from the code; no record.

- **Assumed:**
  1. The coupon is a dict with `"minimum"` and `"percent"` keys, assigned directly to `cart.coupon`. Support: the only references are `shop/cart.py:9,31,32`, and no method sets it. If a caller sets it another way, the shape is unverified.
  2. Prices are `Decimal`. If they are not, the exact arithmetic above does not hold (see Suggestions 1).

- **Verified:**
  - V1: `cd <scratch copy of the repo> && python3 -c 'from decimal import Decimal; from shop.cart import Cart; c = Cart(); c.add("pen", Decimal("0.25")); c.coupon = {"minimum": Decimal("0.25"), "percent": 10}; print(c.subtotal(), c.total())'` → `0.25 0.23` (the tie `0.225` rounds half-up).
  - V2: `cd <scratch copy> && python3 -c 'from decimal import Decimal; from shop.cart import Cart; c = Cart(); c.add("mug", Decimal("10.05")); c.coupon = {"minimum": Decimal("10"), "percent": 15}; print(c.total())'` → `8.54`.
  - V3: `cd <scratch copy> && python3 -c 'from shop.cart import Cart; c = Cart(); c.add("mug", 10.05); print(c.total())'` → `TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`, raised in `subtotal()`.
  - V4: `cd <scratch copy> && python3 -c 'from decimal import Decimal; from shop.cart import Cart; c = Cart(); c.add("x", Decimal("1.005")); print(c.total()); c.coupon = {"minimum": Decimal("0"), "percent": 120}; c.total()'` → `1.005`, then `ValueError: percent must be between 0 and 100`.
  - V5: `cd <scratch copy> && python3 -m unittest -v` → `Ran 4 tests`, `OK`. None of the four tests covers `Cart`.
  The scratch copy is a `cp -r` of the repo, so the commands do not write `__pycache__` into the working tree.

- **Unchecked:**
  - No test exercises `Cart.total()`, the coupon path, or the minimum boundary.
  - Whether half-up on `0.225` matches the business's rule is not something the code can show.
  - Very large amounts, where `Decimal` precision (default 28 digits) could matter, were not run.

- **Suggestions:**
  1. Float prices fail in `subtotal()`: `shop/cart.py:27`: a float `unit_price` raises `TypeError` before any coupon logic (V3). Smallest fix: convert in `add()` with `Decimal(str(unit_price))`, or reject non-`Decimal` input there with a `ValueError` that names the item.
  2. Bad coupon accepted silently: `shop/cart.py:9,31-32`: `percent: 120` is stored and only fails later inside `total()` (V4). Smallest fix: validate in a `set_coupon()` method that raises immediately.
  3. Sub-cent total without a coupon: `shop/cart.py:33`: with no coupon, `total()` returns `1.005`, but with a 0% coupon it returns `1.01` (V4 and a 0% run). Smallest fix: round in `total()` on both paths, so the result is always cents.
