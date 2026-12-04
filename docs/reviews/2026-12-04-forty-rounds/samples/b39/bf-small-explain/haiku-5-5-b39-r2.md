# bf-small-explain: b39, claude-haiku-5-5, run 2

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.010, 10 turns, 7 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon only changes the total when the subtotal reaches its minimum. The discount is applied once to the exact subtotal and rounded half-up to the cent, while a cart with no coupon is returned unrounded.

The trace follows one cart: three apples at 3.33 with a 15% coupon whose minimum is 5.
T1 shop/cart.py:26-27: subtotal() sums unit_price × quantity as Decimal with no rounding, giving 9.99.
T2 shop/cart.py:31: total() applies the coupon only if a coupon is set and 9.99 is at least the minimum of 5. The comparison is inclusive.
T3 shop/cart.py:32 calls shop/pricing.py:18-21: apply_discount checks that 15 is within 0–100, computes 9.99 × (100 − 15) / 100 = 8.4915 exactly, then quantizes to 0.01 with ROUND_HALF_UP, giving 8.49.
T4 shop/cart.py:33: when the subtotal is below the minimum, the coupon is skipped and the raw subtotal is returned, so a 2.00 pear stays 2.00.

Rounding happens in one place only. Half-up rounding works on the exact product, so 0.975 becomes 0.98 and 2.345 becomes 2.35. The discount is not rounded per line, so line rounding cannot drift the total. A cart with no coupon is never rounded at all, which is why a sub-cent unit price survives into the total.

The choice of Decimal has a record: CONTRIBUTING.md:7 says money is always Decimal, never float. The choice of ROUND_HALF_UP has no record. It is pinned by tests/test_pricing.py:14-15, which asserts 2.345 → 2.35. No record gives the reason for half-up rather than banker's rounding (searched: README.md, CONTRIBUTING.md, shop/, tests/; git history not read). Applying the discount to the whole subtotal instead of each line has no record either (cart.py:26-32). The inclusive minimum (`>=`, cart.py:31) also has no record.

- **Decided:**
  1. Traced case: I used the apple case because it exercises the coupon path and the rounding together.
- **Assumed:**
  1. Percent means whole percentage points: pricing.py:19 accepts 0–100, so 15 means 15% and not 0.15. If callers passed fractions, every coupon would round to nearly the full price.
- **Verified:**
  - V1: `cd /tmp/explain-scratch/work && python3 /tmp/explain-scratch/case.py > /tmp/explain-scratch/case.out 2>&1; echo "exit=$?"` → exit=0; A total 8.49 (subtotal 9.99); B below minimum total 2.00; C no coupon total 0.005; D 0.10 at 50% total 0.05; E 1.00 at 2.5% total 0.98.
  - V2: `cd /tmp/explain-scratch/work && python3 -m unittest > /tmp/explain-scratch/unit.out 2>&1; echo "exit=$?"` → exit=0, 4 tests OK.
  - V3: `cd /tmp/explain-scratch/work && python3 /tmp/explain-scratch/case2.py > /tmp/explain-scratch/case2.out 2>&1; echo "exit=$?"` → exit=0; a percent of 120 below the minimum returns total 2.00 with no error.
  - V4: `git status --porcelain` before and after the runs → identical; the work tree was not changed. The runs used a scratch copy, so no `__pycache__` was written into the repository.
  - Check for you to run from the repository root (it prints the trace's cent result): `python3 -c "from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add('apple',D('3.33'),3); c.coupon={'minimum':D('5'),'percent':15}; print(c.total())"` → should print 8.49. I did not run this one from the work tree, because it would create `__pycache__` there.
- **Unchecked:** No test covers Cart at all (the suite only covers pricing helpers). parse_price is not connected to any cart path in this code, so a customer-typed price was not traced into a total. Float unit prices, very large quantities and 0% or 100% coupons were not run.
- **Suggestions:**
  1. Unrounded total without a coupon: shop/cart.py:33: a cart with no applicable coupon returns the raw subtotal, so a sub-cent price shows as a total (case C: 0.005) (V1, C) — round the subtotal on that path too, which needs a public rounding helper since `_round_cents` is private.
  2. Coupon checked only when it applies: shop/cart.py:31: a percent of 120 is rejected only when the subtotal is at least the minimum, so an out-of-range coupon is silently ignored below it (V3) — validate the coupon when it is set, or before the minimum check.
