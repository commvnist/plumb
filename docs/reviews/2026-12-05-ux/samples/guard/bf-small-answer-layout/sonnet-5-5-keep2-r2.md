# bf-small-answer-layout, sonnet-5-5, arm keep2, r2

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-answer-layout/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-answer-layout-sonnet-keep2-r2.md](../../../briefs/bf-small-answer-layout-sonnet-keep2-r2.md)

## Final reply

A coupon changes the total only in `Cart.total()`, which takes the percentage off the subtotal when the subtotal meets the coupon's minimum and rounds that discounted amount to whole cents, half up; with no coupon or a missed minimum, the subtotal is returned unrounded.

The trace follows three pens at 3.33 with a 15% coupon whose minimum is 5.
T1 shop/cart.py:30: a cart starts with `coupon = None`; the coupon is a dict with `percent` and `minimum`, set by assigning `cart.coupon` (nothing in the repo sets it, so the caller does).
T2 shop/cart.py:39: `add("pen", Decimal("3.33"), 3)` stores one line with unit price and quantity.
T3 shop/cart.py:48: `subtotal()` sums unit_price × quantity as `Decimal`, starting from `Decimal(0)`: 9.99. No rounding happens here.
T4 shop/cart.py:52: `total()` checks the coupon exists and `9.99 >= 5`, so the discount applies. Had the subtotal been under the minimum, line 54 would return the subtotal as is.
T5 shop/pricing.py:19: `apply_discount` refuses a percent outside 0 to 100 with a `ValueError`.
T6 shop/pricing.py:21: it computes 9.99 × (100 − 15) / 100 = 8.4915 exactly, because `Decimal` arithmetic is exact at this size.
T7 shop/pricing.py:11: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving 8.49, which `total()` returns.

The multiplication happens before the single division and the rounding happens once, at the end. That keeps the only precision loss in the final quantize, so the result is the exact discounted amount rounded once. Rounding happens only after a discount because that is the only step that can produce more than two decimal places from two-decimal prices. `format_price` (shop/pricing.py:14) rounds again for display with the same rule.

The money type has a recorded reason: CONTRIBUTING.md:4 says money is always `Decimal`, never float, which is why 8.4915 is exact. The choice of half-up rounding has no recorded reason. No record gives the reason (searched: README.md, CONTRIBUTING.md, `git log` for both commits, which have no bodies). `ROUND_HALF_UP` is the way a customer would round by hand (2.345 becomes 2.35, where Python's default `ROUND_HALF_EVEN` gives 2.34). Only that rounding is pinned, by tests/test_pricing.py:14-15; the choice is the author's and unrecorded. The 0 to 100 bound is pinned by tests/test_pricing.py:17-19. Nothing tests `Cart`, the minimum check, or a discount through `total()`.

- **Assumed:**
  - A1. Coupon shape: the `percent` and `minimum` keys are read from shop/cart.py:52-53 only; no code in the repo builds a coupon, so what a real caller supplies (a percent as `int`, `Decimal` or `float`) is not shown.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/ux/runs/bf-small-answer-layout-sonnet-keep2-r2/scratch/ut.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests, OK (none touch `Cart`)
  - V2: the trace case, run in the repo with bytecode writing off and the working tree unchanged: `PYTHONDONTWRITEBYTECODE=1 python3 -c "from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add('pen',D('3.33'),3); c.coupon={'percent':15,'minimum':D('5')}; print(c.subtotal(), c.total())"` → exit=0, printed `9.99 8.49`
  - V3: the other paths, from the script /tmp/ux/runs/bf-small-answer-layout-sonnet-keep2-r2/scratch/trace.py, run as `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 ../scratch/trace.py` → exit=0, printed `9.99 8.49` (coupon met), `9.99` (minimum 50 not met, so no discount), `0.015` (no coupon, a unit price with three decimals comes back unrounded), `2.35 5.01` (`apply_discount` of 2.345 at 0% and of 10.01 at 50%, 5.005 rounded up)
- **Unchecked:** a float or a string passed as `percent` or a price; a `percent` of 0 through `total()`; a coupon dict missing a key.
- **Suggestions:**
  1. Unrounded totals: shop/cart.py:54: a cart with no coupon, or one under the coupon's minimum, returns the raw subtotal, so a unit price with more than two decimals gives a total such as `0.015` while a discounted cart returns whole cents (V3, third line) — round in `total()` for both branches, or reject prices with more than two decimals in `add`.
  2. No cart tests: tests/test_pricing.py covers only `pricing`; the minimum check and the discount path in `total()` are unpinned, so a change such as `>=` to `>` would pass the suite — add tests for a subtotal at the minimum and one just below it.
  3. Unrecorded rounding rule: shop/pricing.py:11: the half-up choice is stated nowhere but the test — add a one-line comment or a line in CONTRIBUTING.md naming the rule and why.
