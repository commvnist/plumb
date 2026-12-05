# bf-small-answer-layout, haiku-5-5, arm keep2, r2

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-answer-layout/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-answer-layout-haiku-keep2-r2.md](../../../briefs/bf-small-answer-layout-haiku-keep2-r2.md)

## Final reply

A coupon changes the cart total in `Cart.total`: it takes the subtotal and, when the subtotal reaches the coupon's minimum, applies the percent off in `apply_discount`, which rounds the result once to the cent, half up.

The trace follows a cart of three `mug` at 3.33 with a coupon of 15 percent off and a minimum of 5.00, so the subtotal is 9.99 and the total is 8.49.
T1 shop/cart.py:29-31: `total()` takes `subtotal()` and checks that a coupon is set and that 9.99 >= 5.00.
T2 shop/cart.py:26-27: `subtotal()` sums unit price times quantity as `Decimal`, starting from `Decimal(0)`, giving 9.99 with no rounding.
T3 shop/cart.py:32 and shop/pricing.py:18-21: `apply_discount` rejects a percent outside 0 to 100, then computes 9.99 × (100 − 15) / 100 = 8.4915 exactly, since every step is `Decimal`.
T4 shop/pricing.py:10-11 and :21: `_round_cents` quantizes to 0.01 with `ROUND_HALF_UP`, giving 8.49.

The rounding happens only at T4, once, on the discounted amount. The subtotal is never rounded, and a total below the minimum is returned as the unrounded subtotal (shop/cart.py:33). The half-up choice matters at a tie: a 50 percent discount on 1.05 gives 0.525 and the total is 0.53, not 0.52.

No record gives the reason for `ROUND_HALF_UP` (searched: README.md, CONTRIBUTING.md, `git log -p -- shop/pricing.py`, commit 6022882 message). tests/test_pricing.py:14-15 pins it: 2.345 must round to 2.35. The `Decimal` choice has a stated reason in CONTRIBUTING.md:4: "Money is always `Decimal`, never float." No record gives the reason for rounding once at the end rather than per line, and no test pins that.

- **Verified:**
  - V1: `python3 -m unittest > /tmp/ux/runs/bf-small-answer-layout-haiku-keep2-r2/unit.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests", OK
  - V2: `cd scratch && PYTHONDONTWRITEBYTECODE=1 python3 trace.py > out.txt 2>&1; echo "exit=$?"` → exit=0; subtotal 9.99, raw 8.4915, total 8.49, half-case raw 0.525, half-case total 0.53, below-minimum total 4.00
  - V3: `PYTHONDONTWRITEBYTECODE=1 python3 check2.py` in scratch → below minimum with percent 150, total 4.00; above minimum, `ValueError: percent must be between 0 and 100`
- **Unchecked:** Where a coupon comes from: no code in the repository sets `Cart.coupon` (shop/cart.py:9 only initialises it to None), so the dict shape (`minimum`, `percent`) is read from shop/cart.py:31-32 alone. A float `unit_price` was not run. The display path through `format_price` was not run from a cart. The check you can run from the repository root, with no edits, is: `PYTHONDONTWRITEBYTECODE=1 python3 -c "from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add('mug', D('3.33'), 3); c.coupon={'minimum': D('5.00'), 'percent': 15}; print(c.total())"` should print `8.49`.
- **Suggestions:**
  1. shop/cart.py:31-32: an out-of-range percent is caught only once the subtotal reaches the minimum; below it, a coupon of 150 percent returns 4.00 silently (V3), so bad coupon data stays hidden until a customer is above the minimum. Smallest fix: check the percent in `total()` before the minimum test, or validate the coupon where it is set.
