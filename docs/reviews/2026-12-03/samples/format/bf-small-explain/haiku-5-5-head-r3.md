# bf-small-explain: head, claude-haiku-5-5, run 3

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.009, 10 turns, 7 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the cart total in `Cart.total()`: it checks the coupon's minimum against the unrounded subtotal, then applies the percentage and rounds the result once to cents, half-up. The rounding happens only on the discounted path, so a cart with no applicable coupon returns an unrounded subtotal.

The path for one case, a 3 × $10.00 cart with a 15% coupon that has a $20 minimum:

T1. `shop/cart.py:26-27` sums `unit_price * quantity` across items as `Decimal`, starting from `Decimal(0)`. No rounding happens here. The result is `30.00`.

T2. `shop/cart.py:29-30` `total()` takes that subtotal.

T3. `shop/cart.py:31` applies the coupon only if `self.coupon` is set and `subtotal >= coupon["minimum"]`. The comparison is inclusive and uses the pre-discount subtotal. `30.00 >= 20` is true.

T4. `shop/cart.py:32` calls `apply_discount(30.00, 15)`.

T5. `shop/pricing.py:19-20` rejects a percent outside 0–100. This check runs only when the coupon is applied, which matters for the findings below.

T6. `shop/pricing.py:21` computes `30.00 * (100 - 15) / 100`, which is exactly `25.5000` in `Decimal`. `_round_cents` then quantizes to 0.01 with `ROUND_HALF_UP`, giving `25.50`.

T7. If there is no coupon, or the subtotal is below the minimum, `shop/cart.py:33` returns the subtotal as it is, with no rounding.

Why the rounding looks this way: the discount is multiplied out exactly in `Decimal` and rounded once at the end, so intermediate rounding error can't accumulate. `ROUND_HALF_UP` is passed explicitly, which makes it differ from `quantize`'s default `ROUND_HALF_EVEN`: 0.025 becomes 0.03 rather than 0.02. The test at `tests/test_pricing.py:14-15` pins 2.345 → 2.35 for this reason.

- **Why:** The explanation covers how `total()` produces a discounted total and why its rounding happens where it does. The findings below are places where the code behaves inconsistently.
- **Decided:**
  1. Scope: the explanation covers only the single-coupon path in `total()`, `apply_discount` and `_round_cents`. Judgement, no record.
  2. Half-up rounding: inferred as a deliberate choice, since the code passes `ROUND_HALF_UP` explicitly. No record exists to confirm the reasoning. The alternative, half-even, would give 0.02 for case B below.
- **Assumed:**
  1. Coupon shape: `{"minimum": Decimal, "percent": int}`, taken from `shop/cart.py:31-32`. Nothing in the repository constructs a coupon; `shop/cart.py:9` only sets it to `None`. If the real shape or source differs, the minimum and percent handling may too.
- **Verified:**
  - V1: `python3 -m unittest tests.test_pricing -v` → `Ran 4 tests … OK`, exit 0.
  - V2: from the repository root, run `python3 -c 'from decimal import Decimal as D; from shop.cart import Cart; ...'` with these cases:
    - A, 3 × 10.00 at 15%, minimum 20 → subtotal `30.00`, total `25.50`.
    - B, 0.05 at 50%, minimum 0 → total `0.03`.
    - C, 1.005, no coupon → total `1.005`.
    - D, 1.005, coupon at 0% → total `1.01`.
    - E, subtotal equal to minimum 10, 10% → total `9.00`, so the minimum is inclusive.
    - F, subtotal 10.00, minimum 50, percent 120 → total `10.00`, no error.
    - G, subtotal 10.00, minimum 10, percent 120 → `ValueError: percent must be between 0 and 100`.
- **Unchecked:** Nothing outside `shop/cart.py` and `shop/pricing.py` was traced. I did not check how coupons get created, whether callers of `total()` or `format_price` depend on the unrounded return value, or amounts large enough to hit `quantize`'s 28-digit precision limit. I have not confirmed how the repository's history treats the no-coupon path.
- **Suggestions:**
  1. Round the no-coupon total: `shop/cart.py:33`: returns the raw subtotal, so a cart with a $1.005 item shows `1.005` with no coupon but `1.01` with a 0% coupon (V2 C, D). Fix: quantize the return value of `total()` on every path.
  2. Validate the percent when the coupon is set: `shop/cart.py:31`: a percent of 120 is accepted silently whenever the subtotal is below the minimum, and fails only once the minimum is met (V2 F, G). Fix: validate `coupon["percent"]` before the minimum check, or when the coupon is assigned.
