# bf-small-answer-layout, haiku-5-5, arm main, r2

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-answer-layout/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-answer-layout-haiku-main-r2.md](../../../briefs/bf-small-answer-layout-haiku-main-r2.md)

## Final reply

A coupon changes the cart total in one place, `Cart.total()`: it takes the pre-discount subtotal, multiplies it by (100 - percent) / 100 in exact Decimal arithmetic, and rounds the result once to whole cents with half-up rounding. The rounding is not recorded anywhere; the test suite pins it.

The trace follows a cart with three widgets at 12.50 and a 15% coupon with a minimum of 30.

T1 shop/cart.py:11-18: `add()` stores the widget as a Decimal unit price of 12.50 with quantity 3.
T2 shop/cart.py:26-27: `subtotal()` sums unit_price × quantity, starting from `Decimal(0)`, giving 37.50.
T3 shop/cart.py:29-31: `total()` applies the coupon only if one is set and the subtotal, 37.50, meets the minimum of 30. The minimum is compared before the discount.
T4 shop/cart.py:32 calls shop/pricing.py:18-21: `apply_discount(37.50, 15)` checks 0 <= 15 <= 100, then computes 37.50 × 85 / 100 = 31.875. Decimal holds that exactly at its default 28-digit precision, so nothing is rounded yet.
T5 shop/pricing.py:11: `_round_cents` quantizes to 0.01 with ROUND_HALF_UP, so the 5 in the third decimal rounds up and the result is 31.88.
T6 shop/cart.py:32 returns 31.88. `format_price` (shop/pricing.py:14-15) only adds the "$" for display, giving $31.88.

The rounding happens once, on the discounted total, not per line. Without a coupon, `total()` returns the subtotal unrounded (shop/cart.py:33).

The Decimal type comes from CONTRIBUTING.md:4, "Money is always `Decimal`, never float." That is the only recorded reason. The half-up mode has no record. The search found none in README.md or CONTRIBUTING.md, and the one commit touching shop/pricing.py and shop/cart.py (6022882) has an empty body. It is pinned by tests/test_pricing.py:14-15, which asserts that 2.345 rounds to 2.35. ROUND_HALF_EVEN (banker's rounding) would round that same value to 2.34, and would change the coupon result in the half-cent case below.

- **Decided:** D1. Explanation scope: the traced case is one 37.50 cart with a 15% coupon, chosen because its discount ends in an exact half-cent. A second case, 1.05 with 50% off, shows where half-up and half-even differ.
- **Assumed:** A1. Half-up is the intended rule for the shop's customers: the code and test show the rule, not the intent. If the shop bills with banker's rounding, the 1.05 case at 50% off charges 0.52 rather than 0.53 (shop/pricing.py:11).
- **Verified:**
  - V1: `cd /tmp/ux/runs/bf-small-answer-layout-haiku-main-r2/repo && python3 -m unittest > /tmp/ux/runs/bf-small-answer-layout-haiku-main-r2/scratch/unittest.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests", "OK"
  - V2: `cd /tmp/ux/runs/bf-small-answer-layout-haiku-main-r2/repo && python3 -I /tmp/ux/runs/bf-small-answer-layout-haiku-main-r2/scratch/trace_coupon.py > /tmp/ux/runs/bf-small-answer-layout-haiku-main-r2/scratch/trace_out.txt 2>&1; echo "exit=$?"` → exit=0; the output, with the script's sys.path pointed at the repo:
    ```
    subtotal 37.50
    total 31.88
    format $31.88
    raw discount before rounding 31.875
    case2 subtotal 1.05 raw 0.525
    case2 total (HALF_UP, code) 0.53
    case2 HALF_EVEN would give 0.52
    case3 subtotal 25.00 total 25.00
    case4 total without coupon 0.333 format $0.33
    ```
    This run wrote shop/__pycache__ into the repo; I removed it, and the tree is clean again.
  - V3: `cd /tmp/ux/runs/bf-small-answer-layout-haiku-main-r2/repo && PYTHONDONTWRITEBYTECODE=1 python3 -c "from decimal import Decimal; from shop.cart import Cart; c=Cart(); c.add('widget', Decimal('12.50'), quantity=3); c.coupon={'percent':15,'minimum':Decimal('30')}; print(c.total())"` → exit=0, prints 31.88
  - V4: `cd /tmp/ux/runs/bf-small-answer-layout-haiku-main-r2/repo && grep -rn -i "half\|round" --include=*.md .` → exit=1, no matches (no rounding record in the docs)
  - V5: `cd /tmp/ux/runs/bf-small-answer-layout-haiku-main-r2/repo && git log --oneline --all -- shop/pricing.py shop/cart.py; git show -s --format='%B' 6022882` → one commit, 6022882 "feat(pricing): add pricing helpers and cart", with no body
  - V6: `git status --porcelain` before and after the runs → empty both times
- **Unchecked:** The customer-facing rounding rule for a real billing flow, which this repository does not contain. The check above was not run against any caller of `Cart`; none exists in the repository. Percent values given as floats or strings were not run.
- **Waiting on:** none
- **Suggestions:**
  1. Sub-cent totals without a coupon: shop/cart.py:29-33: `total()` returns the unrounded subtotal when no coupon applies, so a 0.333 unit gives a total of 0.333 while `format_price` shows $0.33 (V2, case4). A caller that charges `total()` gets a three-decimal amount. Smallest fix: quantize the return in `total()`, or reject unit prices with more than two decimals in `add()` (shop/cart.py:11).
  2. Coupon below its minimum: shop/cart.py:31: a subtotal under the minimum silently gets no discount, and the caller gets no reason (V2, case3: 25.00 with a minimum of 30). Smallest fix: return or raise a message naming the minimum, if the shop's checkout needs to show why.
