# bf-small-explain: branch, claude-haiku-5-5

- Plugin: plumb at `34793b1` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 34793b1>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only in `Cart.total()`: it checks the pre-discount subtotal against the coupon's minimum, then `apply_discount` multiplies by `(100 - percent) / 100` and rounds the result once to cents with ROUND_HALF_UP. I ran the path in a scratch copy, and the existing tests pass.

**Trace of one case** (10% off, minimum 5, one line of 3 × 3.33)

- **T1** `shop/cart.py:29-30`: `total()` gets the subtotal from `subtotal()`.
- **T2** `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. Here 3.33 × 3 = 9.99.
- **T3** `shop/cart.py:31`: the coupon is set and 9.99 ≥ 5, so the discount applies. Below the minimum, the subtotal is returned unchanged.
- **T4** `shop/cart.py:32` → `shop/pricing.py:18`: `apply_discount(9.99, 10)`.
- **T5** `shop/pricing.py:19-20`: the percent must be in 0–100, or `ValueError`.
- **T6** `shop/pricing.py:21`: `9.99 * 90 / 100 = 8.991`. Decimal arithmetic here is exact at this precision.
- **T7** `shop/pricing.py:10-11`: `quantize(Decimal("0.01"), ROUND_HALF_UP)` gives `8.99`.

The tie case works the same way. A $0.15 item at 50% off gives 0.075 exactly, which ROUND_HALF_UP sends to 0.08. Note that `total()` does not round when no coupon applies (T3's other branch), so an unrounded subtotal such as 1.005 comes back as-is.

**Why it's rounded this way**

- **Why `Decimal`:** `CONTRIBUTING.md:7` requires it. Binary floats can't store 0.01 exactly, so sums and percentages drift.
- **Why ROUND_HALF_UP:** `tests/test_pricing.py:14-15` pins 2.345 → 2.35. Python's default is ROUND_HALF_EVEN, which would give 2.34. Half-up is the common retail convention. The alternative was the default, and the reason is my judgment; no record states it.
- **Why round once, at the end:** the discount applies to the subtotal and rounds once. Rounding each line first can change the total. By hand (not run): 3.33 × 0.9 = 2.997 → 3.00 per line, × 3 = 9.00, versus 8.99 here.

**Verified**

- **V1:** `python3 -m unittest` (in the repository root) → `Ran 4 tests in 0.000s` / `OK`.
- **V2:** the cases below, run with `PYTHONPATH` set to a scratch copy of `shop/` and the script kept outside it:
  ```python
  from decimal import Decimal as D
  from shop.cart import Cart
  c = Cart(); c.add("widget", D("3.33"), 3); c.coupon = {"percent": 10, "minimum": D("5")}
  print("case1 subtotal", c.subtotal(), "total", c.total())
  c2 = Cart(); c2.add("pen", D("0.15"), 1); c2.coupon = {"percent": 50, "minimum": D("0")}
  print("case2 subtotal", c2.subtotal(), "total", c2.total())
  c3 = Cart(); c3.add("x", D("10.00"), 1); c3.coupon = {"percent": 10, "minimum": D("20")}
  print("case3 below min total", c3.total())
  c4 = Cart(); c4.add("y", D("1.005"), 1)
  print("case4 no coupon total", c4.total())
  c5 = Cart(); c5.add("z", D("10"), 1); c5.coupon = {"percent": 10.5, "minimum": D("0")}
  print("case5 float pct", c5.total())
  c6 = Cart(); c6.add("q", D("10"), 1); c6.coupon = {"percent": 120, "minimum": D("0")}
  print("case6", c6.total())
  ```
  → `case1 subtotal 9.99 total 8.99`; `case2 subtotal 0.15 total 0.08`; `case3 below min total 10.00`; `case4 no coupon total 1.005`; `case5 float pct 8.95`; `case6` raises `ValueError: percent must be between 0 and 100`.

**Decided**

1. **Rounding only on the discounted path:** `total()` rounds only when a coupon applies (`shop/cart.py:31-32`). The alternative was quantizing in both branches; the no-coupon path was left as it was, and I didn't find a record of why.

**Assumed**

2. **The coupon is a plain dict set directly:** nothing in the repository sets `cart.coupon` except `shop/cart.py:9`, and no method applies one (grep for `coupon`). If the shop's real checkout builds coupons elsewhere, the validation picture changes. Inferred from the repository alone; other repositories weren't searched.

**Why**

Without the rounding in `apply_discount`, the cart total could carry fractions of a cent into payment and display. Anything reading `total()` directly, without `format_price`, gets the raw value.

**Suggestions**

3. **`shop/cart.py:29-33`: `total()` returns different precision with and without a coupon.** A no-coupon cart with a $1.005 line returns `1.005` (case4), while a discounted one is rounded to cents. Failure: a caller that compares or charges `total()` may see a three-decimal amount with no coupon. Smallest fix: quantize in the no-coupon branch too, or document that `total()` isn't rounded. (Shown by case4.)
4. **`shop/pricing.py:19` and `shop/cart.py:31`: an invalid percent is accepted until it is applied, and skipped if the minimum isn't met.** A coupon with `percent: 120` and `minimum: 20` on a $10 cart gives a total of $10.00 with no error, so a bad coupon is silently ignored. Smallest fix: validate the coupon when it's set. (Inferred from the code; this exact case was not run.)
5. **`shop/pricing.py:21`: a float percent becomes an inexact `Decimal`.** `Decimal(10.1)` is not exactly 10.1, which breaks the rule in `CONTRIBUTING.md:7`. Smallest fix: require a `Decimal` or `int` percent. (Not run; case5 with 10.5 is exact and gave the right answer.)

**Unchecked**

- Real checkout code outside this repository, and whether it passes `Decimal` amounts.
- Rounding with other currencies or sub-cent pricing rules.
- Whether any consumer of `total()` relies on the unrounded no-coupon value.
