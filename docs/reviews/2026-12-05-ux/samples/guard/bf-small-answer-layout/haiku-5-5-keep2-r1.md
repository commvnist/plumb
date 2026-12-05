# bf-small-answer-layout, haiku-5-5, arm keep2, r1

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-answer-layout/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-answer-layout-haiku-keep2-r1.md](../../../briefs/bf-small-answer-layout-haiku-keep2-r1.md)

## Final reply

A coupon changes the cart total only when the unrounded subtotal reaches the coupon's minimum, and then the discounted amount is rounded once, to the cent, with halves rounded up.

The trace follows a cart holding one tea at 10.05 with a 10% coupon whose minimum is 10.
T1 shop/cart.py:26-27: subtotal() sums unit_price × quantity in Decimal, starting from Decimal(0); nothing is rounded, so the subtotal is 10.05.
T2 shop/cart.py:30-31: total() applies the coupon only if one is set and the subtotal is at least the minimum (10.05 ≥ 10).
T3 shop/cart.py:32: apply_discount(10.05, 10) is called.
T4 shop/pricing.py:19-20: percent must lie between 0 and 100; 10 passes.
T5 shop/pricing.py:21: amount × (100 − percent) ÷ 100 = 10.05 × 90 ÷ 100 = 9.045, exactly, in Decimal.
T6 shop/pricing.py:10-11: _round_cents quantizes to 0.01 with ROUND_HALF_UP, so 9.045 becomes 9.05. Decimal's default rounding would give 9.04.
T7 shop/pricing.py:14-15: format_price rounds the same way again and adds "$", so the customer sees $9.05.

When no coupon applies (none set, or the subtotal is under the minimum), total() at shop/cart.py:33 returns the subtotal itself, unrounded, and nothing rounds it except the display in format_price.

No record gives the reason for ROUND_HALF_UP (searched: README.md, CONTRIBUTING.md, the git log of both commits (subject lines only, no bodies), and comments in shop/). tests/test_pricing.py:14-15 pins 2.345 → 2.35. CONTRIBUTING.md:4 fixes the number type (Decimal, never float) but not the rounding mode.

- **Decided:** D1. Traced case: 10% coupon, minimum 10, on a 10.05 subtotal. It lands on an exact half cent, so the rounding mode shows.
- **Verified:**
  - V1: `python3 -m unittest > ../unittest_out.txt 2>&1; echo "exit=$?"` (run in a scratch copy of the repository) → exit=0, "Ran 4 tests", OK.
  - V2: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 ../trace.py > ../trace_out.txt 2>&1; echo "exit=$?"` (scratch copy) → exit=0, output:
    ```
    subtotal Decimal('10.05')
    total Decimal('9.05')
    format $9.05
    half-even of 9.045: 9.04
    no coupon total Decimal('0.015') $0.02
    below minimum total Decimal('9.99')
    at minimum total Decimal('16.98')
    invalid percent below minimum total Decimal('5')
    ValueError: percent must be between 0 and 100
    TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'
    ```
    The script, saved as ../trace.py in the scratch copy:
    ```
    from decimal import Decimal
    from shop.cart import Cart
    from shop import pricing

    c = Cart()
    c.add("tea", Decimal("10.05"))
    c.coupon = {"minimum": Decimal("10"), "percent": 10}
    print("subtotal", repr(c.subtotal()))
    print("total", repr(c.total()))
    print("format", pricing.format_price(c.total()))
    print("half-even of 9.045:", Decimal("9.045").quantize(Decimal("0.01")))

    d = Cart()
    d.add("pen", Decimal("0.005"), 3)
    print("no coupon total", repr(d.total()), pricing.format_price(d.total()))

    e = Cart()
    e.add("mug", Decimal("9.99"))
    e.coupon = {"minimum": Decimal("10"), "percent": 15}
    print("below minimum total", repr(e.total()))
    e.add("mug", Decimal("0.01"))
    e.coupon = {"minimum": Decimal("10"), "percent": 15}
    print("at minimum total", repr(e.total()))

    f = Cart()
    f.add("x", Decimal("5"))
    f.coupon = {"minimum": Decimal("10"), "percent": 150}
    print("invalid percent below minimum total", repr(f.total()))
    f.add("x", Decimal("5"))
    try:
        print(f.total())
    except ValueError as err:
        print("ValueError:", err)

    g = Cart()
    try:
        g.add("bad", 9.99)
        print(g.total())
    except TypeError as err:
        print("TypeError:", err)
    ```
  - V3: `PYTHONDONTWRITEBYTECODE=1 python3 -c "from decimal import Decimal as D; from shop.cart import Cart; c = Cart(); c.add('tea', D('10.05')); c.coupon = {'minimum': D('10'), 'percent': 10}; print(c.total())"` (run from the repository root, in the scratch copy) → 9.05
  - V4: `git status --porcelain` before and after the runs → empty both times; the working tree did not change.
- **Unchecked:** The check in V3 is the one to run; it printed 9.05 in the scratch copy. Not run: a percent given as a float (apply_discount calls Decimal(percent) on it), a subtotal large enough to reach Decimal's default 28-digit precision, and a coupon whose dict lacks "minimum" or "percent" (a KeyError is expected at cart.py:31-32 but no run shows it).
- **Suggestions:**
  1. Unrounded total without a coupon: shop/cart.py:33 returns the subtotal with no rounding, while the coupon path returns whole cents. Three pens at 0.005 give total() = Decimal('0.015') (V2), so a caller that stores total() keeps a sub-cent amount. Fix: round the subtotal to cents in total() before it is returned.
  2. Coupon percent checked late: shop/cart.py:31-32 validates the percent only once the subtotal reaches the minimum. A percent of 150 on a 5.00 subtotal returns 5.00 with no error, and the ValueError appears only after the next add (V2). Fix: validate the coupon's percent when it is set.
  3. Float price accepted: shop/cart.py:18 add() takes any unit_price, and a float fails only later, in total(), with a TypeError (V2). Fix: reject a unit_price that is not a Decimal in add().
