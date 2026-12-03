# bf-small-explain: head, claude-haiku-5-5, run 4

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.012, 12 turns, 8 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon never touches the stored line items. `Cart.total()` takes the undiscounted subtotal, applies the percentage in `apply_discount`, and rounds only that final figure to whole cents, half-up. I ran the pricing tests and a few cart totals to confirm this.

Trace for one case: a cart with 3 × $3.33 and a 10% coupon with a $5 minimum.

- T1: `shop/cart.py:26-27` `subtotal()` sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. No rounding happens here. 3 × 3.33 gives 9.99.
- T2: `shop/cart.py:29-33` `total()` checks `self.coupon` and compares the undiscounted subtotal against `coupon["minimum"]`. If the coupon applies, it calls `apply_discount(subtotal, coupon["percent"])`. Otherwise it returns the subtotal unchanged.
- T3: `shop/pricing.py:18-21` `apply_discount` rejects percents outside 0–100, then computes `amount * (100 - percent) / 100` in `Decimal` and passes the result to `_round_cents`. For 9.99 at 10%: 9.99 × 90 / 100 = 8.991.
- T4: `shop/pricing.py:10-11` `_round_cents` quantises to 0.01 with `ROUND_HALF_UP`, so 8.991 becomes 8.99. The run below gives `total 8.99`. A subtotal of 10.04 gives 9.036, which becomes 9.04.
- T5: `shop/pricing.py:14-15` `format_price` rounds again for display, so it does not change the stored total. A cart with no coupon, or one below its minimum, returns the raw subtotal from `shop/cart.py:33` with no rounding.

Nothing in the repository assigns `cart.coupon`. `shop/cart.py:9` initialises it to `None`, and the only other references are the two lines in `total()`. A coupon is therefore a plain dict assigned to the attribute by calling code, with no setter or validation.

Reasons for the rounding:
- The discount is the only step that produces a fraction of a cent on a total, so it is the only place that rounds. This is a single rounding point, so a per-line rounding error cannot accumulate. Per-line rounding is the alternative. (inferred)
- `ROUND_HALF_UP` is used rather than Python's default banker's rounding, so exact halves go up. `tests/test_pricing.py:14-15` pins `2.345 → 2.35`, which is the only test that checks the rounding rule. (inferred: the choice is for the retail convention; no record says so.)
- The minimum is checked against the pre-discount subtotal, as `cart.py:31` shows. The intent is inferred; no record states it.

- **Decided:** Nothing changed; this explanation made no choices.
- **Assumed:**
  1. The coupon dict has keys `minimum` (a `Decimal`) and `percent` (a discount percentage, not a multiplier). This is read from `cart.py:31-32` and the `100 - percent` in `pricing.py:21`. If the caller passes a multiplier, every discount is wrong.
- **Risk and way back:** Nothing changed, so nothing ships.
- **Verified:**
  - V1: `python3 -m unittest tests.test_pricing -v 2>&1 | tail -n 8` → `Ran 4 tests`, `OK`. The exit status shown was the pipe's, not unittest's, so it is not confirmed.
  - V2: `python3 -c "from decimal import Decimal; from shop.cart import Cart; c=Cart(); c.add('a', Decimal('3.33'), 3); c.coupon={'minimum':Decimal('5'),'percent':Decimal('10')}; print(c.subtotal(), c.total())"` (with a second add of `Decimal('0.05')` and a second cart at 50% on `2.50`) → subtotal `9.99`, total `8.99`; after the add, subtotal `10.04`, total `9.04`; the 50% case gives `1.25`.
  - V3: `python3 -c "from shop.cart import Cart; c=Cart(); c.add('a', 3.33, 1); c.subtotal()"` → `TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`.
  - V4: `git grep -n coupon` → only `shop/cart.py:9`, `:31`, `:32`.
- **Unchecked:** No test exercises `Cart.total()`, the coupon path, or the minimum boundary (subtotal equal to `minimum`). The cart behaviour above was checked only by ad hoc runs, not by the project's suite.
- **Suggestions:**
  1. Uncouponed totals are unrounded: `shop/cart.py:33` returns the raw subtotal, so sub-cent unit prices give a fractional total. Round in `total()` on every path. (`cart.py:33` read; not run)
  2. Float prices crash: `shop/cart.py:27` adds to `Decimal(0)`, so `add('a', 3.33)` raises TypeError (V3). Convert or reject non-`Decimal` prices in `add()` at `cart.py:18`.
  3. A malformed coupon fails with a bare KeyError: `shop/cart.py:31` reads `coupon["minimum"]` with no check. Validate the coupon's shape where it is assigned.
