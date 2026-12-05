# bf-small-answer-layout, sonnet-5-5, arm keep2, r1

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-answer-layout/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-answer-layout-sonnet-keep2-r1.md](../../../briefs/bf-small-answer-layout-sonnet-keep2-r1.md)

## Final reply

A coupon changes the total only when the cart's subtotal reaches the coupon's minimum: the total is then the subtotal times (100 − percent) / 100, rounded once to whole cents with half-up rounding, and otherwise the total is the unrounded subtotal.

The trace follows a cart of 3 pens at 3.50 with a 15 percent coupon whose minimum is 10.
T1 shop/cart.py:11: `add("pen", Decimal("3.50"), 3)` stores one item with unit_price 3.50 and quantity 3. Setting `cart.coupon = {"percent": 15, "minimum": Decimal("10")}` is the only way a coupon is attached, since `Cart.__init__` sets it to None (shop/cart.py:9) and nothing validates it.
T2 shop/cart.py:26: `subtotal()` sums unit_price × quantity over the items, starting from `Decimal(0)`, which gives 10.50. No rounding happens here.
T3 shop/cart.py:31: `total()` checks that a coupon is set and that 10.50 >= 10; both hold, so it takes the discount path. With a minimum of 20 it would return the subtotal 10.50 unchanged (V2).
T4 shop/pricing.py:19: `apply_discount` refuses a percent outside 0 to 100 with a ValueError. 15 passes.
T5 shop/pricing.py:21: the amount is multiplied by (100 − 15) = 85 and divided by 100, giving the exact value 8.925, then passed to `_round_cents`.
T6 shop/pricing.py:10-11: `_round_cents` quantizes to 0.01 with `ROUND_HALF_UP`, so 8.925 becomes 8.93. The result returns through `total()` as `Decimal("8.93")`. `format_price` (shop/pricing.py:14-15) rounds the same way again before it prefixes "$", so the display value is "$8.93" (V2).

Rounding happens once, at the end, on a Decimal. CONTRIBUTING.md:4 says money is always Decimal, never float, which is why 8.925 is held exactly and a half-cent tie can be told apart from 8.9249999. The choice of half-up over Python's default half-even is not recorded anywhere. No record gives the reason (searched: README.md, CONTRIBUTING.md, `git log` for both commits, which carry no body). Half-even would give 8.92 for this case (V2); half-up gives 8.93, the rounding most shoppers expect when they check a receipt by hand. tests/test_pricing.py:14-15 pins half-up for 2.345 → 2.35, and tests/test_pricing.py:17-19 pins the 0 to 100 bound; nothing tests `Cart.total()` or the minimum check.

- **Decided:**
  - D1. Case chosen: a subtotal of 10.50 with 15 percent, because 8.925 is an exact half-cent tie and so shows what the rounding mode does; a case without a tie would not.
- **Assumed:**
  - A1. Coupon shape: the dict with "percent" and "minimum" keys is read only from shop/cart.py:31-32, since no code in the repository creates a coupon; a caller outside it is assumed to build one that way.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/ut.txt 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK (run in the repository; the `__pycache__` directories it created were removed, and `git status --porcelain` is empty).
  - V2: the traced case in a scratch copy, run as `d=$(mktemp -d) && cp -r . $d/c && rm -rf $d/c/.git && (cd $d/c && PYTHONDONTWRITEBYTECODE=1 python3 -I -c "import sys; sys.path.insert(0,'.'); from decimal import Decimal; from shop.cart import Cart; c=Cart(); c.add('pen',Decimal('3.50'),3); c.coupon={'percent':15,'minimum':Decimal('10')}; print(c.subtotal(), c.total())")` → prints `10.50 8.93`. A longer script in a scratch copy also printed: unrounded 8.925, `format_price` "$8.93", half-even would give 8.92, and with the minimum raised to 20 the total is 10.50.
- **Suggestions:**
  1. No test for the coupon path: tests/test_pricing.py:7-20: a change to the minimum comparison at shop/cart.py:31 (`>=` to `>`) or a swap of rounding mode passes all four tests, so a cart at exactly the minimum would silently lose its discount (traced from shop/cart.py:31 to shop/pricing.py:21; no test calls `total()`) — add a `Cart.total()` test at exactly the minimum and at the 8.925 tie.
  2. Unvalidated coupon: shop/cart.py:9,31: a coupon dict missing "minimum" or "percent" raises a bare KeyError from `total()`, far from where it was set (read from shop/cart.py:31-32) — validate the coupon in a setter.
  3. Rounding is not applied without a coupon: shop/cart.py:33: the subtotal is returned unrounded, so a unit price with more than two decimals gives a total with extra places when no coupon applies (read from shop/cart.py:27 and :33) — round in `total()` on both paths, or reject such prices in `add`.
