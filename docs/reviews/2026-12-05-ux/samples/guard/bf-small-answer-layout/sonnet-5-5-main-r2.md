# bf-small-answer-layout, sonnet-5-5, arm main, r2

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-answer-layout/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-answer-layout-sonnet-main-r2.md](../../../briefs/bf-small-answer-layout-sonnet-main-r2.md)

## Final reply

A coupon changes the total only when the cart's subtotal reaches the coupon's minimum, and then the discounted amount is rounded once, to whole cents, with halves rounded up; no record gives the reason for that rounding rule, but a test pins it.

The trace follows a cart holding 3 pens at 2.45 and 1 pad at 1.10, with a 15 percent coupon that has a minimum of 5.
T1 shop/cart.py:9: a new cart has `coupon = None`; the coupon is a plain dict with `percent` and `minimum` keys, assigned straight onto the cart (there is no method that sets it).
T2 shop/cart.py:26-27: `subtotal()` sums unit_price × quantity as Decimal, starting from `Decimal(0)`: 7.35 + 1.10 = 8.45, not rounded.
T3 shop/cart.py:31: `total()` checks that a coupon is set and that 8.45 >= 5; if either fails it returns the unrounded subtotal (with the minimum raised to 50 the total stays 8.45).
T4 shop/cart.py:32: it passes the subtotal and `percent` (15) to `apply_discount`.
T5 shop/pricing.py:19-20: `apply_discount` rejects a percent outside 0 to 100 with ValueError, so a coupon of 120 percent fails here, not silently.
T6 shop/pricing.py:21: it computes 8.45 × (100 − 15) / 100 = 7.1825 in exact Decimal arithmetic, so no float error enters.
T7 shop/pricing.py:10-11: `_round_cents` quantizes 7.1825 to two places with ROUND_HALF_UP, giving 7.18. This is the only rounding step, and it happens after the whole discount is computed.
T8 shop/pricing.py:14-15: `format_price` rounds the same way and prefixes "$" for display only; `Cart.total()` never calls it, so the cart returns a Decimal, not a string.

The two-decimal Decimal rounding follows the project's one stated money rule, "Money is always `Decimal`, never float" (CONTRIBUTING.md:4), which is why the arithmetic is exact until the single rounding at T7. For the half-up mode, no record gives the reason (searched: README.md, CONTRIBUTING.md, `git log` for both commits, which have one-line messages and no bodies, and a grep for "round" and "coupon" outside shop/ and tests/). tests/test_pricing.py:14-15 pins it: 2.345 must become 2.35. The alternative, Python's default banker's rounding (ROUND_HALF_EVEN), gives 2.34 for the same value (run V3), so the explicit mode changes real results on exact halves.

Rounding once at the end, rather than rounding each line item or the discount amount, is visible in the code (T6, T7), and no record says why; a different order could differ by a cent on some carts.

- **Verified:**
  - V1: `python3 -m unittest > /tmp/ux/runs/bf-small-answer-layout-sonnet-main-r2/scratch/t.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests OK
  - V2: `python3 ../scratch/trace.py` (script saved at /tmp/ux/runs/bf-small-answer-layout-sonnet-main-r2/scratch/trace.py, run from the repository root) → subtotal 8.45, total 7.18; with minimum 50 the total is 8.45; a 0 percent discount on 2.345 gives 2.35; a percent of 12.5 on 0.30 gives 0.26
  - V3: same script → `Decimal("2.345").quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)` gives 2.34, against 2.35 for the project's mode
  - V4: your check, run from the repository root and saved as /tmp/ux/runs/bf-small-answer-layout-sonnet-main-r2/scratch/check.sh (`bash ../scratch/check.sh`, equivalent to the python below, run here from the repo directory) → `8.45 7.18` then `2.345 $2.35`
    ```
    PYTHONDONTWRITEBYTECODE=1 python3 -c 'from decimal import Decimal; from shop.cart import Cart; from shop.pricing import format_price; c=Cart(); c.add("pen",Decimal("2.45"),3); c.add("pad",Decimal("1.10")); c.coupon={"percent":15,"minimum":Decimal("5")}; print(c.subtotal(), c.total()); d=Cart(); d.add("x",Decimal("2.345")); print(d.total(), format_price(d.total()))'
    ```
- **Assumed:**
  - A1. Coupon shape: the dict keys `percent` and `minimum` are read from shop/cart.py:31-32; nothing in the repository creates a coupon, so the shape comes from that reading alone.
- **Suggestions:**
  1. Unrounded total without a coupon: shop/cart.py:33: a cart with no coupon, or below the minimum, returns the raw subtotal, so a unit price of 2.345 gives a total of 2.345 while the same cart with a 0 percent coupon gives 2.35 (V4 and V2 show both) — round the subtotal in `total()` with `_round_cents`, or reject prices with more than two places in `Cart.add`
  2. Unvalidated coupon: shop/cart.py:9, :31: the coupon is an unchecked dict, so a missing key raises KeyError at `total()` time rather than when it is set — add a method that builds and validates the coupon
