A coupon changes a cart's total only in `Cart.total()`: when the pre-discount subtotal reaches the coupon's minimum, the discounted amount is rounded once, to the cent, with half-up rounding.

The trace follows one cart: one "tea" at 1.10, with a coupon of 5 percent and a minimum of 1.00.
T1 shop/cart.py:29-31: `total()` takes `subtotal()` and applies the coupon only if `subtotal >= coupon["minimum"]`, comparing the undiscounted sum. Here 1.10 >= 1.00, so it applies.
T2 shop/cart.py:26-27: `subtotal()` adds `unit_price * quantity` for each line in Decimal, starting at `Decimal(0)`. Nothing is rounded per line. Here it is 1.10.
T3 shop/cart.py:32: `total()` passes the unrounded subtotal and `percent` to `apply_discount`.
T4 shop/pricing.py:19-21: `apply_discount` rejects a percent outside 0 to 100, then computes `amount * (100 - percent) / 100` in Decimal. Here 1.10 * 95 / 100 = 1.045 exactly.
T5 shop/pricing.py:10-11: `_round_cents` quantizes to 0.01 with `ROUND_HALF_UP`, so 1.045 becomes 1.05. Half-even would give 1.04.
T6 shop/cart.py:33: with no coupon, or a subtotal under the minimum, `total()` returns the subtotal as it is. No rounding happens on this path.

The rounding is applied once, at the end of the discount, because money is Decimal end to end (CONTRIBUTING.md:4), so no binary float error enters and the only rounding is the step that makes cents. The rounding is half-up, so a half cent goes up (1.045 to 1.05); half-even would give 1.04. No record gives the reason (searched: README.md, CONTRIBUTING.md, `git log -S"ROUND_HALF_UP"` which finds only 41ba44a, the commit that introduced it, and `git show 41ba44a`). tests/test_pricing.py:14-15 pins it: `_round_cents(Decimal("2.345"))` must equal `Decimal("2.35")`, which half-even would not give.

The rounding is not uniform. With a coupon the total is always in cents; without one it is not rounded at all (V3 shows a total of 1.005). Tests do not reach `Cart.total()` (tests/test_pricing.py:7-19 covers parsing, `_round_cents` and the percent check only), so nothing pins this.

- **Decided:** D1. Case scope: traced one tea at 1.10 under a 5 percent coupon with a 1.00 minimum, plus the no-coupon and below-minimum paths in the scratch run. Other coupon shapes are not traced.
- **Assumed:** A1. Callers pass `unit_price` as Decimal: `Cart.add` does not check it (shop/cart.py:11-18). A float would, by reading (inferred, not run), fail at shop/cart.py:27 where a float product meets the Decimal start value, so the failure would be loud but late.
- **Verified:**
  - V1: `cd /tmp/s2/bf-small-explain-main-haiku/scratch && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest > /tmp/s2/bf-small-explain-main-haiku/unittest.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests", OK. The four tests are in tests/test_pricing.py only.
  - V2: scratch script `trace_case.py` (saved at /tmp/s2/bf-small-explain-main-haiku/scratch/trace_case.py), run as `cd /tmp/s2/bf-small-explain-main-haiku/scratch && PYTHONDONTWRITEBYTECODE=1 python3 trace_case.py` → exit=0:
    ```
    subtotal 1.10
    apply_discount raw 1.045
    total with coupon 1.05
    total no coupon 3.30
    total no coupon, sub-cent unit price 1.005
    total below minimum, invalid percent 1.00
    ```
    The script builds the carts as listed in the trace; it does not change the repository.
  - V3: the one-line check below, run from the repository root against a copy → `1.05`, exit=0.
  - V4: `git status --porcelain` before and after all runs → identical, exit=0.
- **Unchecked:** the check in step 6 below ran only on the tea case. Not run: coupon percent 0 or 100, a subtotal exactly equal to the minimum, a float `unit_price`, and a rounding-by-sum case where many lines each carry sub-cent prices.
- **Waiting on:** none
- **Suggestions:**
  1. Round the no-coupon total too: shop/cart.py:33 returns the unrounded subtotal, so a cart with unit_price 1.005 totals 1.005 (V2) while the same cart with a coupon totals in cents. Fix: round the subtotal to cents in both branches of `total()`.
  2. Reject a bad coupon at creation: shop/cart.py:31 checks `minimum` only, so a coupon with percent 120 gives 1.00 silently on a cart under its minimum (V2, last line), and raises ValueError only once the subtotal reaches the minimum (pricing.py:19-20). Fix: validate `percent` when the coupon is set, not when it is applied.
  3. Pin `Cart.total()` with a test: the cart above at 5 percent must total 1.05, which a half-even rounding would fail (1.04). Fix: add one case to tests/test_pricing.py that builds a `Cart` and checks `total()`.

One-line check, from the repository root (it copies the repository to a temp directory and runs there):
```
d=$(mktemp -d) && cp -r . "$d/c" && cd "$d/c" && PYTHONDONTWRITEBYTECODE=1 python3 -c "from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add('tea', D('1.10')); c.coupon={'minimum': D('1.00'), 'percent': 5}; print(c.total())"; echo "exit=$?"
```
Expected output: `1.05` then `exit=0`.
