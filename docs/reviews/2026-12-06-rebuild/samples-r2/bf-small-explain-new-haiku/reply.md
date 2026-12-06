A coupon changes a cart's total only in `Cart.total()`, which applies the percentage to the subtotal and rounds the discounted amount once, to the cent, with ROUND_HALF_UP. Nothing was changed in the repository.

The trace follows one cart: one book at 20.06, with a 25% coupon whose minimum is 20.

T1 shop/cart.py:29-30: `total()` first calls `subtotal()`.
T2 shop/cart.py:26-27: `subtotal()` sums unit_price × quantity over the items, starting from `Decimal(0)`. Here it is 20.06. Nothing is rounded at this step.
T3 shop/cart.py:31: the coupon applies only if one is set and the subtotal is at least `coupon["minimum"]`. 20.06 ≥ 20, so it applies.
T4 shop/cart.py:32 → shop/pricing.py:18: `apply_discount(20.06, 25)` checks that the percent is between 0 and 100 (pricing.py:19-20), which it is.
T5 shop/pricing.py:21: computes `amount * (100 - 25) / 100` in Decimal, giving exactly 15.045. No float is involved.
T6 shop/pricing.py:11: `_round_cents` quantizes to 0.01 with ROUND_HALF_UP (imported at pricing.py:1). The tie at the third decimal goes up, so the total is 15.05.

Two contrasts on the same path. If the subtotal is under the minimum, `total()` returns the subtotal unchanged (cart.py:33). The sub-cent case is not rounded at all. Without a coupon, the total is also the unrounded subtotal, so a cart with no coupon can show more than two decimals.

The rounding is applied once, to the discounted amount, because that is the only place the code rounds. Its mode is explicit. Python's default for `quantize` is ROUND_HALF_EVEN, which would give 15.04 for the same 15.045 (V2, case A).

The reasons:
- Money is `Decimal`, never float: CONTRIBUTING.md:4 → "Money is always `Decimal`, never float." This is why the subtotal starts at `Decimal(0)` (cart.py:27) and why the percent is wrapped in `Decimal(100)` and `Decimal(percent)` (pricing.py:21).
- Cents as the unit, rounded at the end: No record gives the reason (searched: README.md, CONTRIBUTING.md, `git log -p` over both commits). The code pins it at tests/test_pricing.py:14-15, which asserts that `_round_cents(Decimal("2.345"))` is 2.35.
- ROUND_HALF_UP over the default: No record gives the reason (same search). The test at tests/test_pricing.py:14-15 pins half-up on a tie, so a change to half-even would fail it.

One check you can run from the repository root (it copies the repo to /tmp/coupon-check and prints the trace's total):

```
rm -rf /tmp/coupon-check && cp -r . /tmp/coupon-check && cd /tmp/coupon-check && python3 -c "from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add('book', D('20.06'), 1); c.coupon={'minimum': D('20'), 'percent': 25}; print(c.total())"
```

- **Decided:** D1. Case chosen: I traced a 20.06 book with a 25% coupon, because its discounted amount ends in an exact tie (15.045). That is the only kind of value where the rounding mode changes the result, so it shows the rounding choice. The two contrasts cover the no-discount path.
- **Assumed:** A1. Coupon shape: the code reads `coupon["minimum"]` and `coupon["percent"]` from a plain dict set by the caller (cart.py:9, 31-32). The repository has no code that creates a coupon, so I took the dict shape from `cart.py` alone. If real coupons come from elsewhere, the trace's first step may differ.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/s2/bf-small-explain-new-haiku/v1.txt 2>&1; echo "exit=$?"` (run in a scratch copy of the repository at 0ecd573) → exit=0, Ran 4 tests, OK.
  - V2: `cd /tmp/s2/bf-small-explain-new-haiku/scratch && python3 trace_coupon.py > /tmp/s2/bf-small-explain-new-haiku/v2.txt 2>&1; echo "exit=$?"` → exit=0. Output:
    ```
    A subtotal= 20.06 raw= 15.045 total= 15.05
    A half-even alternative= 15.04
    B subtotal= 20.06 total= 20.06
    C subtotal= 0.999 total= 0.999
    D raised TypeError unsupported operand type(s) for +: 'decimal.Decimal' and 'float'
    E raised ValueError percent must be between 0 and 100
    ```
    The script, saved as /tmp/s2/bf-small-explain-new-haiku/scratch/trace_coupon.py:
    ```python
    from decimal import Decimal, ROUND_HALF_EVEN
    from shop.cart import Cart
    from shop.pricing import apply_discount


    def cart_with(items, percent=None, minimum=None):
        c = Cart()
        for name, price, qty in items:
            c.add(name, price, qty)
        if percent is not None:
            c.coupon = {"minimum": Decimal(minimum), "percent": percent}
        return c


    # Case A: coupon applies, one tie at the third decimal (15.045).
    a = cart_with([("book", Decimal("20.06"), 1)], percent=25, minimum="20")
    print("A subtotal=", a.subtotal(), "raw=", a.subtotal() * (Decimal(100) - 25) / Decimal(100), "total=", a.total())
    print("A half-even alternative=", (a.subtotal() * 75 / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN))

    # Case B: subtotal below the coupon minimum, so no discount and no rounding.
    b = cart_with([("book", Decimal("20.06"), 1)], percent=25, minimum="25")
    print("B subtotal=", b.subtotal(), "total=", b.total())

    # Case C: no coupon, sub-cent unit price, total is not rounded.
    c = cart_with([("jar", Decimal("0.333"), 3)])
    print("C subtotal=", c.subtotal(), "total=", c.total())

    # Case D: float unit price.
    d = cart_with([("tea", 1.5, 2)])
    try:
        print("D total=", d.total())
    except Exception as e:
        print("D raised", type(e).__name__, e)

    # Case E: percent out of range.
    try:
        apply_discount(Decimal("10"), 120)
    except ValueError as e:
        print("E raised ValueError", e)
    ```
  - V3: `git status --porcelain` before and after the runs read the same (empty), so the repository is unchanged.
  - V4: the check command above → exit=0, prints `15.05`.
- **Unchecked:** no changed files (this explanation changes nothing). Not run: a cart whose subtotal equals the minimum exactly (cart.py:31 uses `>=`, so it should apply); percent 0 and 100; a non-integer percent. No test exercises `Cart.total()`; tests/test_pricing.py covers only the pricing helpers. The repository has no CI configuration, so the only check is the one in CONTRIBUTING.md:3, which I ran as V1.
- **Waiting on:** none.
- **Suggestions:**
  1. Unrounded total without a coupon: shop/cart.py:33: a cart with no coupon, or a subtotal under the minimum, returns the raw subtotal, so unit prices of 0.333 × 3 total 0.999, while a discounted total is always in cents (V2, case C) (the same cart shows different precision depending on its coupon) — quantize the total in `total()` on both paths, or reject prices with more than two decimal places in `add()`.
  2. Float price accepted, failing late: shop/cart.py:11-18: `add()` accepts a float unit price, and the error comes later from `subtotal()` at cart.py:27 as an unexplained TypeError (V2, case D) — in `add()`, raise a ValueError naming the item when `unit_price` is not a Decimal.
