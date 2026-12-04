# bf-small-explain: final, claude-haiku-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.011, 10 turns, 7 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

Coupons don't change the cart's stored items at all. `Cart.total()` recomputes the total from the subtotal on each call, and it rounds to cents only when a coupon applies.

The trace follows a cart with a tea at 1.175 and a mug at 1.20, plus a 50% coupon with a 2.00 minimum.
T1 shop/cart.py:11-18: `add()` stores each unit price as given, with no rounding.
T2 shop/cart.py:26-27: `subtotal()` sums `unit_price × quantity` exactly, giving 2.375.
T3 shop/cart.py:31: the coupon applies only if the subtotal is at least `minimum`. The check is inclusive and runs before the discount, so 2.375 ≥ 2 passes.
T4 shop/cart.py:32 → shop/pricing.py:18-21: `apply_discount` checks that the percent is 0–100, computes 2.375 × 50 ÷ 100 = 1.1875 in `Decimal`, and passes it to `_round_cents` (shop/pricing.py:10-11). That quantizes to 0.01 with `ROUND_HALF_UP`, giving 1.19.
T5 shop/cart.py:33: with no coupon, or below the minimum, `total()` returns the subtotal unrounded.

The coupon is never validated when it is set. `Cart.coupon` is a plain attribute (shop/cart.py:9), and it is a dict with `minimum` and `percent` keys. A bad percent such as 120 is accepted, and the error surfaces only when `total()` runs (shop/pricing.py:19-20).

Why rounding happens once, at the end, with half-up: no record gives the reason (searched: README.md, CONTRIBUTING.md, the two commit subjects from `git log --oneline`). `tests/test_pricing.py:14-15` pins `ROUND_HALF_UP` (2.345 → 2.35). CONTRIBUTING.md:4 requires `Decimal` for money, which is why the discount is exact before the single cent rounding. The discount rounds the whole subtotal once rather than each line, and no record gives a reason for that either.

- **Verified:**
  - V1: run in a scratch copy, `cd <scratch copy> && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest > /tmp/explain-unit.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests, OK.
  - V2: from the repository root, `PYTHONDONTWRITEBYTECODE=1 python3 -c "from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add('tea',D('1.175')); c.add('mug',D('1.20')); c.coupon={'minimum':D('2'),'percent':50}; print(c.subtotal(), c.total())"` → `2.375 1.19`. The working tree stays clean (`git status --porcelain` is empty before and after).
  - V3: a scratch script at /tmp/explain-QOWE/trace.py, run with `PYTHONDONTWRITEBYTECODE=1 python3 trace.py > /tmp/explain-trace.txt 2>&1; echo "exit=$?"` → exit=0. Output:
    - subtotal 2.375; total with coupon 1.19
    - below the minimum (min 5): total 2.375, so the coupon is silently skipped
    - a single 2.35 item at 50% → 1.18, format `$1.18`
    - a single 1.005 item with no coupon → `Decimal('1.005')`, which `format_price` shows as `$1.01`
- **Unchecked:** Nothing ran a negative or zero unit price, a quantity-changing coupon path, or a percent passed as a float or string. Coupon usage limits or expiry don't exist in this code, so none were traced. Whether a later caller converts the total before charging is outside this repository.
- **Suggestions:**
  1. shop/cart.py:33: the two paths disagree. The discounted total is rounded to cents, but the undiscounted total is not, so a 1.005 total displays as $1.01 while the stored value is 1.005 (V3). A caller that charges `total()` directly would charge a sub-cent amount. Smallest fix: round in `total()` on both paths, e.g. `return _round_cents(subtotal)`, or document the difference.
  2. shop/cart.py:31: a coupon with `percent` 120 is accepted and fails only inside `total()` (shop/pricing.py:19-20), so a bad coupon can pass setup and break checkout later. Smallest fix: validate the coupon when it is assigned, with a property setter.
